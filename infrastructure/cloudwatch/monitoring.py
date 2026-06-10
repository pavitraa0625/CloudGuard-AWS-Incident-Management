"""
SmartNotify AI - CloudWatch Monitoring Configuration
Run this script to create dashboard and alarms via boto3
"""
import boto3
import json

REGION  = "ap-south-1"
cw      = boto3.client("cloudwatch", region_name=REGION)


def create_dashboard():
    widgets = [
        {
            "type": "metric", "x": 0, "y": 0, "width": 12, "height": 6,
            "properties": {
                "title": "Lambda Invocations",
                "metrics": [
                    ["AWS/Lambda", "Invocations", "FunctionName", "smartnotify-reminders"],
                    ["AWS/Lambda", "Invocations", "FunctionName", "smartnotify-notifications"],
                    ["AWS/Lambda", "Invocations", "FunctionName", "smartnotify-wellness"],
                    ["AWS/Lambda", "Invocations", "FunctionName", "smartnotify-analytics"]
                ],
                "stat": "Sum", "period": 300
            }
        },
        {
            "type": "metric", "x": 12, "y": 0, "width": 12, "height": 6,
            "properties": {
                "title": "Lambda Errors",
                "metrics": [
                    ["AWS/Lambda", "Errors", "FunctionName", "smartnotify-reminders"],
                    ["AWS/Lambda", "Errors", "FunctionName", "smartnotify-notifications"]
                ],
                "stat": "Sum", "period": 300
            }
        },
        {
            "type": "metric", "x": 0, "y": 6, "width": 12, "height": 6,
            "properties": {
                "title": "Custom: Notifications Sent",
                "metrics": [
                    ["SmartNotifyAI", "EmailsSent"],
                    ["SmartNotifyAI", "SMSSent"],
                    ["SmartNotifyAI", "NotificationsSent"]
                ],
                "stat": "Sum", "period": 3600
            }
        },
        {
            "type": "metric", "x": 12, "y": 6, "width": 12, "height": 6,
            "properties": {
                "title": "Custom: Productivity and Stress",
                "metrics": [
                    ["SmartNotifyAI", "ProductivityScore"],
                    ["SmartNotifyAI", "StressLevel"]
                ],
                "stat": "Average", "period": 3600
            }
        },
        {
            "type": "metric", "x": 0, "y": 12, "width": 12, "height": 6,
            "properties": {
                "title": "ECS CPU and Memory",
                "metrics": [
                    ["AWS/ECS", "CPUUtilization",    "ClusterName", "smartnotify-cluster", "ServiceName", "smartnotify-ai-service"],
                    ["AWS/ECS", "MemoryUtilization", "ClusterName", "smartnotify-cluster", "ServiceName", "smartnotify-ai-service"]
                ],
                "stat": "Average", "period": 60
            }
        },
        {
            "type": "metric", "x": 12, "y": 12, "width": 12, "height": 6,
            "properties": {
                "title": "API Gateway Latency",
                "metrics": [["AWS/ApiGateway", "Latency", "ApiName", "SmartNotifyAPI"]],
                "stat": "p99", "period": 300
            }
        }
    ]
    cw.put_dashboard(
        DashboardName="SmartNotifyAI",
        DashboardBody=json.dumps({"widgets": widgets})
    )
    print("Dashboard created: SmartNotifyAI")


def create_alarms():
    alarms = [
        {
            "AlarmName":            "SmartNotify-Lambda-HighErrors",
            "AlarmDescription":     "Lambda error rate > 5 in 5 minutes",
            "MetricName":           "Errors",
            "Namespace":            "AWS/Lambda",
            "Statistic":            "Sum",
            "Period":               300,
            "EvaluationPeriods":    1,
            "Threshold":            5,
            "ComparisonOperator":   "GreaterThanThreshold",
            "Dimensions":           [{"Name": "FunctionName", "Value": "smartnotify-reminders"}]
        },
        {
            "AlarmName":            "SmartNotify-API-HighLatency",
            "AlarmDescription":     "API latency p99 > 2 seconds",
            "MetricName":           "Latency",
            "Namespace":            "AWS/ApiGateway",
            "ExtendedStatistic":    "p99",
            "Period":               300,
            "EvaluationPeriods":    1,
            "Threshold":            2000,
            "ComparisonOperator":   "GreaterThanThreshold",
            "Dimensions":           [{"Name": "ApiName", "Value": "SmartNotifyAPI"}]
        },
        {
            "AlarmName":            "SmartNotify-ECS-HighCPU",
            "AlarmDescription":     "ECS task CPU > 80%",
            "MetricName":           "CPUUtilization",
            "Namespace":            "AWS/ECS",
            "Statistic":            "Average",
            "Period":               300,
            "EvaluationPeriods":    1,
            "Threshold":            80,
            "ComparisonOperator":   "GreaterThanThreshold",
            "Dimensions":           [{"Name": "ClusterName", "Value": "smartnotify-cluster"}, {"Name": "ServiceName", "Value": "smartnotify-ai-service"}]
        }
    ]
    for alarm in alarms:
        cw.put_metric_alarm(**alarm)
        print(f"Alarm created: {alarm['AlarmName']}")


if __name__ == "__main__":
    create_dashboard()
    create_alarms()
    print("CloudWatch monitoring configured.")
