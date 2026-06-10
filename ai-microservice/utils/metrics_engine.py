import random
import datetime
import numpy as np
import boto3
import logging
import os
import psutil
from botocore.exceptions import NoCredentialsError, ClientError
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class CloudMetricsEngine:
    def __init__(self):
        self.base_latency = 210.0 # ms (above 200ms warning)
        self.base_throughput = 4500 # req/s
        self.base_cpu = 42.0 # % (above 30% warning)
        self.base_memory = 62.0 # % (above 60% warning)
        self.base_error_rate = 1.2 # % (above 1% warning)
        self.cw_client = None
        self.simulation_mode = "NORMAL"
        try:
            self.cw_client = boto3.client('cloudwatch', region_name=os.getenv('AWS_REGION', 'us-east-1'))
        except Exception:
            pass

    def set_simulation_mode(self, mode: str):
        self.simulation_mode = mode

    def _fetch_cloudwatch_metrics(self) -> Dict[str, Any]:
        """Attempts to fetch real CloudWatch metrics, raises exception on failure."""
        if not self.cw_client:
            raise Exception("No CloudWatch client initialized")
            
        now = datetime.datetime.utcnow()
        start_time = now - datetime.timedelta(minutes=5)
        
        def get_metric(namespace, metric_name, stat='Average'):
            res = self.cw_client.get_metric_statistics(
                Namespace=namespace,
                MetricName=metric_name,
                StartTime=start_time,
                EndTime=now,
                Period=300,
                Statistics=[stat]
            )
            dp = res.get('Datapoints', [])
            return dp[0][stat] if dp else None

        cpu = get_metric('AWS/ECS', 'CPUUtilization')
        mem = get_metric('AWS/ECS', 'MemoryUtilization')
        lat = get_metric('AWS/ApiGateway', 'Latency', 'p99')
        req = get_metric('AWS/ApiGateway', 'Count', 'Sum')
        err = get_metric('AWS/ApiGateway', '5XXError', 'Sum')
        lam = get_metric('AWS/Lambda', 'Invocations', 'Sum')
        
        if cpu is None and lat is None:
            raise Exception("No datapoints returned from CloudWatch")
            
        throughput = (req / 300) if req else self.base_throughput
        err_rate = (err / req * 100) if req and err else 0.0

        return {
            "timestamp": now.isoformat() + "Z",
            "cpu_utilization": round(cpu or self.base_cpu, 1),
            "memory_usage": round(mem or self.base_memory, 1),
            "api_latency_ms": round(lat or self.base_latency, 1),
            "request_throughput": int(throughput),
            "error_rate": round(err_rate, 3),
            "lambda_invocations": int(lam or 1500),
            "dynamodb_rcus": 8500, # Simplified
            "is_anomaly": (cpu and cpu > 85) or (err_rate > 1.0) or (lat and lat > 400),
            "source": "AWS CloudWatch"
        }

    def _generate_simulated_metrics(self) -> Dict[str, Any]:
        """Generates realistic instantaneous metrics with minor noise and potential anomalies."""
        anomaly_chance = random.random()
        is_anomaly = anomaly_chance > 0.80 # 20% chance for easier demo triggering
        
        cpu = min(100.0, max(0.0, np.random.normal(self.base_cpu, 5.0) + (45 if is_anomaly else 0)))
        memory = min(100.0, max(0.0, np.random.normal(self.base_memory, 2.0) + (25 if is_anomaly else 0)))
        latency = max(10.0, np.random.normal(self.base_latency, 15.0) + (400 if is_anomaly else 0))
        throughput = max(0, int(np.random.normal(self.base_throughput, 300) - (2000 if is_anomaly else 0)))
        error_rate = max(0.0, min(100.0, np.random.normal(self.base_error_rate, 0.02) + (4.0 if is_anomaly else 0)))
        
        # Additional metrics
        lambda_invocations = int(np.random.normal(1500, 100))
        dynamo_rcus = int(np.random.normal(8500, 500))
        
        return {
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "cpu_utilization": round(cpu, 1),
            "memory_usage": round(memory, 1),
            "api_latency_ms": round(latency, 1),
            "request_throughput": throughput,
            "error_rate": round(error_rate, 3),
            "lambda_invocations": lambda_invocations,
            "dynamodb_rcus": dynamo_rcus,
            "is_anomaly": is_anomaly,
            "source": "Simulated Fallback"
        }

    def _fetch_local_metrics(self) -> Dict[str, Any]:
        """
        ========================================================================
        HOW REAL MEMORY MONITORING WORKS:
        - This backend function utilizes the `psutil` library to read actual hardware
          telemetry directly from the host operating system (e.g., RAM percentage, CPU, and Disk).
        - If psutil encounters permission issues or fails on the environment, we 
          gracefully catch the exception and fall back to simulated telemetry values 
          to keep the system operational and robust.
        ========================================================================
        """
        # Fetch actual system metrics using psutil, with resilient fallbacks:
        try:
            cpu = psutil.cpu_percent(interval=0.1)
        except Exception as e:
            logger.warning(f"psutil failed to read CPU percentage, using fallback: {e}")
            cpu = np.random.normal(self.base_cpu, 5.0)

        try:
            mem = psutil.virtual_memory().percent
        except Exception as e:
            logger.warning(f"psutil failed to read Virtual Memory percentage, using fallback: {e}")
            mem = np.random.normal(self.base_memory, 2.0)

        try:
            disk = psutil.disk_usage('/').percent
        except Exception as e:
            logger.warning(f"psutil failed to read disk percentage, using fallback: {e}")
            disk = 45.0

        try:
            net = psutil.net_io_counters()
            bytes_sent = net.bytes_sent
        except Exception as e:
            logger.warning(f"psutil failed to read network IO counters, using fallback: {e}")
            bytes_sent = 1024 * 1024 * 12

        try:
            procs = len(psutil.pids())
        except Exception as e:
            logger.warning(f"psutil failed to read running process count, using fallback: {e}")
            procs = 120

        # Generate mock API performance indicators correlating with actual system load
        throughput = int((cpu / 100.0) * 8000 + random.randint(100, 500))
        latency = (cpu / 100.0) * 1500 + random.uniform(20.0, 50.0)
        err_rate = (cpu / 100.0) * 5.0 + random.uniform(0.01, 0.1)

        # Detect anomaly trigger flags based on CPU/RAM thresholds
        is_anomaly = cpu > 50 or mem > 75 or disk > 85 or latency > 500 or err_rate > 3.0

        return {
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "cpu_utilization": round(cpu, 1),
            "memory_usage": round(mem, 1),  # <-- Displays real RAM percentage on dashboard
            "disk_usage": round(disk, 1),
            "process_count": procs,
            "network_bytes_sent": bytes_sent,
            "api_latency_ms": round(latency, 1),
            "request_throughput": throughput,
            "error_rate": round(err_rate, 3),
            "lambda_invocations": int(throughput / 3),
            "dynamodb_rcus": int(throughput * 1.5),
            "is_anomaly": is_anomaly,
            "source": "Local System (psutil)"
        }

    def generate_current_metrics(self) -> Dict[str, Any]:
        now = datetime.datetime.utcnow().isoformat() + "Z"
        if self.simulation_mode == "CRITICAL":
            return {
                "timestamp": now,
                "cpu_utilization": 97.4,
                "memory_usage": 92.1,
                "disk_usage": 96.5,
                "process_count": 450,
                "api_latency_ms": 2504.5,
                "request_throughput": 8500,
                "error_rate": 42.6,
                "lambda_invocations": 3200,
                "dynamodb_rcus": 12500,
                "is_anomaly": True,
                "source": "SIMULATED CRITICAL OUTAGE"
            }
        elif self.simulation_mode == "WARNING":
            return {
                "timestamp": now,
                "cpu_utilization": 35.5,
                "memory_usage": 65.2,
                "disk_usage": 75.0,
                "process_count": 310,
                "api_latency_ms": 250.0,
                "request_throughput": 5200,
                "error_rate": 1.2,
                "lambda_invocations": 1800,
                "dynamodb_rcus": 9500,
                "is_anomaly": True,
                "source": "SIMULATED WARNING STATE"
            }

        try:
            return self._fetch_local_metrics()
        except Exception as e:
            logger.error(f"Failed to fetch local metrics: {e}")
            try:
                return self._fetch_cloudwatch_metrics()
            except (NoCredentialsError, ClientError, Exception):
                return self._generate_simulated_metrics()

    def calculate_health_score(self, metrics: Dict[str, Any]) -> float:
        """Calculates system health (0-100) based on current metrics."""
        score = 100.0
        
        # CPU demo: warning > 30, critical > 50
        if metrics["cpu_utilization"] > 30:
            score -= (metrics["cpu_utilization"] - 30) * 1.5
        
        # Memory demo: warning > 60, critical > 75
        if metrics.get("memory_usage", 0) > 60:
            score -= (metrics["memory_usage"] - 60) * 1.0

        # API Latency demo: warning > 200, critical > 500
        if metrics["api_latency_ms"] > 200:
            score -= (metrics["api_latency_ms"] - 200) * 0.1
            
        # Error Rate demo: warning > 1, critical > 3
        if metrics["error_rate"] > 1.0:
            score -= (metrics["error_rate"] - 1.0) * 15
            
        return max(0.0, min(100.0, score))

    def calculate_outage_probability(self, metrics: Dict[str, Any]) -> float:
        """Calculates outage risk (0-100%) based on current metrics."""
        risk = 2.0
        if metrics["is_anomaly"]:
            risk += 20.0
        if metrics["error_rate"] > 1.0:
            risk += 15.0
        if metrics["error_rate"] > 3.0:
            risk += 25.0
        if metrics["cpu_utilization"] > 30:
            risk += 10.0
        if metrics["cpu_utilization"] > 50:
            risk += 20.0
        if metrics["api_latency_ms"] > 200:
            risk += 10.0
        if metrics["api_latency_ms"] > 500:
            risk += 20.0
            
        return min(100.0, risk)
        
    def assess_incident_severity(self, outage_prob: float) -> str:
        if outage_prob > 75:
            return "CRITICAL"
        elif outage_prob > 40:
            return "HIGH"
        elif outage_prob > 15:
            return "MEDIUM"
        else:
            return "LOW"
            
    def get_recommendations(self, metrics: Dict[str, Any]) -> List[str]:
        recs = []
        if metrics["cpu_utilization"] > 30:
            recs.append("Elevated CPU utilization detected. Auto-scaling rules triggered to provision additional ECS tasks.")
        if metrics["api_latency_ms"] > 200:
            recs.append(f"API Gateway latency spike ({metrics['api_latency_ms']}ms). Consider enabling aggressive caching or tracing via X-Ray.")
        if metrics["error_rate"] > 1.0:
            recs.append(f"Elevated 5xx error rate ({metrics['error_rate']}%). Investigating latest deployment for potential rollback.")
        if metrics["memory_usage"] > 60:
            recs.append("Memory usage elevated. Analyzing container heap dumps for memory leaks.")
            
        if not recs:
            recs.append("All systems operational. Telemetry within normal baseline parameters.")
        return recs
        
    def detect_incidents(self, m: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        if m is None:
            m = self.generate_current_metrics()
        incidents = []
        now = datetime.datetime.utcnow().isoformat() + "Z"
        
        if m["cpu_utilization"] > 30:
            incidents.append({
                "reminderId": "inc-cpu",
                "title": f"CPU Elevated ({m['cpu_utilization']}%)",
                "category": "WORK",
                "priority": "CRITICAL" if m["cpu_utilization"] > 50 else "HIGH",
                "status": "PENDING",
                "scheduledTime": now,
                "aiOptimizedTime": now,
                "tags": ["compute", "scale-out-pending"]
            })
            
        # ====================================================================
        # MEMORY THRESHOLD CHECKING:
        # - Here we evaluate the live Virtual Memory percentage returned by psutil.
        # - If actual memory exceeds 60%, we automatically generate a PENDING 
        #   incident categorized as 'HEALTH' with HIGH priority.
        # - If actual memory usage exceeds 75% or 80%, we automatically upgrade
        #   the priority to 'CRITICAL'.
        # 
        # HOW EMAILJS ALERTS ARE TRIGGERED:
        # - When the React frontend queries this endpoint on mount and during
        #   every 5-second polling tick, it retrieves this generated incident.
        # - If the frontend detects a PENDING memory incident exceeding 80% RAM,
        #   it triggers `sendAlertEmail` inside `DashboardPage.jsx`, packaging
        #   the actual system RAM percentage directly into the EmailJS template.
        # ====================================================================
        if m.get("memory_usage", 0) > 60:
            mem_pct = m.get("memory_usage", 0)
            incidents.append({
                "reminderId": "inc-mem",
                "title": f"Memory Pressure ({mem_pct}%)",
                "category": "HEALTH",
                "priority": "CRITICAL" if mem_pct > 75 else "HIGH",
                "status": "PENDING",
                "scheduledTime": now,
                "aiOptimizedTime": now,
                "tags": ["memory", "oom-risk"]
            })
            
        if m.get("disk_usage", 0) > 70:
            incidents.append({
                "reminderId": "inc-disk",
                "title": f"Disk Usage Warning ({m.get('disk_usage')}%)",
                "category": "WORK",
                "priority": "CRITICAL" if m.get("disk_usage") > 85 else "HIGH",
                "status": "PENDING",
                "scheduledTime": now,
                "aiOptimizedTime": now,
                "tags": ["storage", "cleanup"]
            })
 
        if m["api_latency_ms"] > 200:
            incidents.append({
                "reminderId": "inc-lat",
                "title": f"Latent Response ({m['api_latency_ms']}ms)",
                "category": "HEALTH",
                "priority": "CRITICAL" if m["api_latency_ms"] > 500 else "HIGH",
                "status": "PENDING",
                "scheduledTime": now,
                "aiOptimizedTime": now,
                "tags": ["network", "investigate"]
            })
            
        if m["error_rate"] > 1.0:
            incidents.append({
                "reminderId": "inc-err",
                "title": f"Error Rate Spike ({m['error_rate']}%)",
                "category": "FINANCE",
                "priority": "CRITICAL" if m["error_rate"] > 3.0 else "HIGH",
                "status": "PENDING",
                "scheduledTime": now,
                "aiOptimizedTime": now,
                "tags": ["sev-1", "escalated"]
            })
            
        if m["is_anomaly"] or any(i["priority"] == "CRITICAL" for i in incidents):
            incidents.append({
                "reminderId": "inc-ano",
                "title": "System Integrity Compromised",
                "category": "SOCIAL",
                "priority": "HIGH",
                "status": "PENDING",
                "scheduledTime": now,
                "aiOptimizedTime": now,
                "tags": ["ai-anomaly", "security"]
            })
            
        # Add High Outage Risk incident
        risk = self.calculate_outage_probability(m)
        if risk > 40:
            incidents.append({
                "reminderId": "inc-risk",
                "title": f"High Outage Risk ({round(risk, 1)}%)",
                "category": "WORK",
                "priority": self.assess_incident_severity(risk),
                "status": "PENDING",
                "scheduledTime": now,
                "aiOptimizedTime": now,
                "tags": ["risk-engine", "stability"]
            })
            
        return incidents
        
    def generate_time_series(self, days: int) -> List[Dict[str, Any]]:
        trend = []
        for i in range(days):
            m = self.generate_current_metrics()
            trend.append({
                "date": f"Day {i}",
                "productivityScore": round(self.calculate_health_score(m), 1),
                "stressLevel": round(self.calculate_outage_probability(m), 1),
                "metrics": m
            })
        return trend

metrics_engine = CloudMetricsEngine()
