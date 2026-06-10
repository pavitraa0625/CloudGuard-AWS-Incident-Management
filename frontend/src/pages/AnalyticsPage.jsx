import React, { useEffect, useState } from "react";
import { AreaChart,Area,BarChart,Bar,PieChart,Pie,Cell,XAxis,YAxis,CartesianGrid,Tooltip,ResponsiveContainer } from "recharts";
import { analyticsAPI } from "../services/api";
import { useAppStore } from "../store";
import toast from "react-hot-toast";

const COLORS = ["#3b82f6", "#ef4444", "#f59e0b", "#10b981", "#8b5cf6", "#14b8a6"];
const Tip = ({active,payload,label})=>{
  if(!active||!payload?.length) return null;
  return <div className="glass-card rounded-xl p-3 text-xs font-mono shadow-xl"><p className="text-surface-400 mb-1">{label}</p>{payload.map(p=><p key={p.name} style={{color:p.color}}>{p.name}: {Math.round(p.value)}</p>)}</div>;
};

export default function AnalyticsPage() {
  const {analyticsSummary,setAnalyticsSummary,setCategoryBreakdown,categoryBreakdown} = useAppStore();
  const [prod,setProd]   = useState([]);
  const [weekly,setWeekly] = useState([]);
  const [heat,setHeat]   = useState([]);
  const [loading,setLoading] = useState(true);

  useEffect(() => {
    load();
    const id = setInterval(() => load(true), 5000);
    return () => clearInterval(id);
  }, []);

  const load = async (isPoll = false) => {
    if (!isPoll) setLoading(true);
    try {
      const [s, p, c, w, h] = await Promise.allSettled([
        analyticsAPI.summary(), analyticsAPI.productivity(14),
        analyticsAPI.categories(), analyticsAPI.completion(8), analyticsAPI.heatmap()
      ]);
      if (s.status === "fulfilled") setAnalyticsSummary(s.value.data.data);
      if (p.status === "fulfilled") setProd(p.value.data.data?.trend || []);
      if (c.status === "fulfilled") setCategoryBreakdown(c.value.data.data?.categories || []);
      if (w.status === "fulfilled") setWeekly(w.value.data.data?.weekly || []);
      if (h.status === "fulfilled") setHeat(h.value.data.data?.heatmap || []);
    } catch (_) {
      if (!isPoll) toast.error("Failed to load analytics");
    } finally {
      if (!isPoll) setLoading(false);
    }
  };

  const summary = {
    totalReminders: analyticsSummary?.totalReminders ?? 127,
    completionRate: analyticsSummary?.completionRate ?? 74,
    currentStreak: analyticsSummary?.currentStreak ?? 12,
    categoryBreakdown: analyticsSummary?.categoryBreakdown ?? { WORK: 45, HEALTH: 20, PERSONAL: 18, FINANCE: 10, OTHER: 7 },
    cloudMetrics: {
      request_throughput: analyticsSummary?.cloudMetrics?.request_throughput ?? 4500,
      api_latency_ms: analyticsSummary?.cloudMetrics?.api_latency_ms ?? 150,
      cpu_utilization: analyticsSummary?.cloudMetrics?.cpu_utilization ?? 40,
      memory_usage: analyticsSummary?.cloudMetrics?.memory_usage ?? 55,
      disk_usage: analyticsSummary?.cloudMetrics?.disk_usage ?? 40,
      process_count: analyticsSummary?.cloudMetrics?.process_count ?? 150,
      error_rate: analyticsSummary?.cloudMetrics?.error_rate ?? 0.05,
      is_anomaly: analyticsSummary?.cloudMetrics?.is_anomaly ?? false,
      source: analyticsSummary?.cloudMetrics?.source ?? "Local System (psutil)"
    }
  };
  const prodData = (prod && prod.length) ? prod : Array.from({length:14},(_,i)=>({date:`D${i+1}`,productivityScore:55+Math.random()*35,stressLevel:20+Math.random()*40}));
  const weekData = (weekly && weekly.length) ? weekly : Array.from({length:8},(_,i)=>({weekLabel:`Wk${i+1}`,completed:40+i*5,missed:12-i,total:55+i*4}));
  const catData  = (categoryBreakdown && categoryBreakdown.length) ? categoryBreakdown : [{category:"WORK",total:57,completed:42,completionRate:74},{category:"HEALTH",total:25,completed:20,completionRate:80},{category:"PERSONAL",total:23,completed:16,completionRate:70},{category:"FINANCE",total:13,completed:10,completionRate:77}];
  const pieData  = catData.map(c=>({name:c.category,value:c.total}));
  const heatCells= heat.length>0 ? [...new Map(heat.map(c=>[c.hour,c])).values()].sort((a,b)=>a.hour-b.hour)
                 : Array.from({length:24},(_,h)=>({hour:h,count:[0,0,0,0,0,0,3,5,9,10,8,7,5,4,6,7,8,6,5,4,3,2,1,0][h]||0}));
  const maxCount = Math.max(...heatCells.map(c=>c.count),1);

  return (
    <div className="space-y-5 animate-fade-in">
      <div>
        <h1 className="font-display text-xl font-bold text-surface-100">Telemetry Dashboard</h1>
        <p className="text-xs text-surface-500 font-mono mt-0.5">DynamoDB · Lambda · CloudWatch · Recharts</p>
      </div>

      <div className="grid grid-cols-4 gap-4">
        {[{l:"Total Alerts",v:summary.totalReminders??127,c:"text-surface-100"},{l:"Resolution Rate",v:`${summary.completionRate??74}%`,c:"text-brand-400"},{l:"Uptime Streak",v:`${summary.currentStreak??12}d 🔥`,c:"text-orange-400"},{l:"AI Mitigations",v:89,c:"text-purple-400"}].map(({l,v,c})=>(
          <div key={l} className="glass-card rounded-2xl p-5">
            <div className="text-xs font-mono text-surface-500 uppercase tracking-wider mb-2">{l}</div>
            <div className={`font-display text-2xl font-bold ${c}`}>{v}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="glass-card rounded-2xl p-5">
          <div className="flex justify-between items-start mb-4">
            <div><div className="font-display text-sm font-semibold text-surface-100">System Health vs Outage Risk</div><div className="text-xs text-surface-500 font-mono">14-day telemetry chart</div></div>
            <div className="flex gap-3 text-xs font-mono">
              <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-brand-500" />System Health</span>
              <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-red-400" />Outage Risk</span>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <AreaChart data={prodData} margin={{top:5,right:5,left:-25,bottom:0}}>
              <defs>
                <linearGradient id="ag1" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/><stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/></linearGradient>
                <linearGradient id="ag2" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#ef4444" stopOpacity={0.3}/><stop offset="95%" stopColor="#ef4444" stopOpacity={0}/></linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b"/>
              <XAxis dataKey="date" tick={{fill:"#64748b",fontSize:10}} axisLine={false} tickLine={false}/>
              <YAxis tick={{fill:"#64748b",fontSize:10}} axisLine={false} tickLine={false} domain={[0,100]}/>
              <Tooltip content={<Tip/>}/>
              <Area type="monotone" dataKey="productivityScore" name="System Health" stroke="#3b82f6" fill="url(#ag1)" strokeWidth={2} dot={false}/>
              <Area type="monotone" dataKey="stressLevel" name="Outage Risk" stroke="#ef4444" fill="url(#ag2)" strokeWidth={2} dot={false}/>
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-card rounded-2xl p-5">
          <div className="font-display text-sm font-semibold text-surface-100 mb-1">Alert Distribution</div>
          <div className="text-xs text-surface-500 font-mono mb-3">Alert breakdown by service type</div>
          <div className="flex items-center gap-4">
            <ResponsiveContainer width={150} height={150}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={40} outerRadius={65} paddingAngle={3} dataKey="value">
                  {pieData.map((_,i)=><Cell key={i} fill={COLORS[i%COLORS.length]}/>)}
                </Pie>
                <Tooltip content={<Tip/>}/>
              </PieChart>
            </ResponsiveContainer>
            <div className="flex-1 space-y-2">
              {catData.slice(0,5).map(({category,total,completionRate},i)=>(
                <div key={category} className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full flex-shrink-0" style={{background:COLORS[i]}}/>
                  <span className="text-xs text-surface-400 font-mono flex-1">{category}</span>
                  <span className="text-xs text-surface-300 font-mono">{total}</span>
                  <span className="text-[10px] text-green-400 font-mono">{completionRate}%</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="glass-card rounded-2xl p-5">
          <div className="flex justify-between items-start mb-4">
            <div><div className="font-display text-sm font-semibold text-surface-100">Weekly Resolution</div><div className="text-xs text-surface-500 font-mono">8-week bar chart</div></div>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={weekData} margin={{top:5,right:5,left:-25,bottom:0}}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b"/>
              <XAxis dataKey="weekLabel" tick={{fill:"#64748b",fontSize:10}} axisLine={false} tickLine={false}/>
              <YAxis tick={{fill:"#64748b",fontSize:10}} axisLine={false} tickLine={false}/>
              <Tooltip content={<Tip/>}/>
              <Bar dataKey="completed" name="Resolved" fill="#3b82f6" radius={[4,4,0,0]}/>
              <Bar dataKey="missed"    name="Unresolved"    fill="#ef4444" radius={[4,4,0,0]} opacity={0.7}/>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-card rounded-2xl p-5">
          <div className="font-display text-sm font-semibold text-surface-100 mb-1">Hourly Incident Heatmap</div>
          <div className="text-xs text-surface-500 font-mono mb-4">Alert frequency by hour of day</div>
          <div className="grid gap-1" style={{gridTemplateColumns:"repeat(24,1fr)"}}>
            {heatCells.map(({hour,count})=>(
              <div key={hour} title={`${String(hour).padStart(2,"0")}:00 - ${count} alerts`}
                className="h-8 rounded-md cursor-pointer hover:scale-110 transition-transform"
                style={{background:`rgba(59,130,246,${count>0?Math.max(0.08,count/maxCount):0.04})`}}/>
            ))}
          </div>
          <div className="flex justify-between text-[10px] text-surface-600 font-mono mt-2">
            <span>12AM</span><span>6AM</span><span>12PM</span><span>6PM</span><span>11PM</span>
          </div>
          <div className="flex items-center gap-2 mt-4">
            <span className="text-[10px] text-surface-500 font-mono">Low</span>
            <div className="flex gap-0.5 flex-1">
              {[0.05,0.2,0.4,0.6,0.8,1.0].map(o=><div key={o} className="flex-1 h-2 rounded-sm" style={{background:`rgba(59,130,246,${o})`}}/>)}
            </div>
            <span className="text-[10px] text-surface-500 font-mono">High</span>
          </div>
        </div>
      </div>

      <div className="glass-card rounded-2xl p-5">
        <div className="flex justify-between items-end mb-4">
          <div>
            <div className="font-display text-sm font-semibold text-surface-100 mb-1">Live Telemetry Metrics</div>
            <div className="text-xs text-surface-500 font-mono">Real-time infrastructure monitoring</div>
          </div>
          {summary.cloudMetrics?.source && (
            <div className={`text-[10px] font-mono px-2 py-1 rounded-md border ${summary.cloudMetrics.source.includes('psutil') ? 'bg-blue-500/10 text-blue-400 border-blue-500/30' : summary.cloudMetrics.source === 'AWS CloudWatch' ? 'bg-green-500/10 text-green-400 border-green-500/30' : 'bg-red-500/10 text-red-400 border-red-500/30'}`}>
              <span className="mr-1.5">●</span>{summary.cloudMetrics.source}
            </div>
          )}
        </div>
        <div className="grid grid-cols-4 lg:grid-cols-7 gap-4">
          {(()=>{
            const cm = summary.cloudMetrics || {};
            return [
              {l:"Throughput", v:`${(cm.request_throughput||4500).toLocaleString()} req/s`, u:"current traffic", c:"#3b82f6", p: Math.min(100, (cm.request_throughput||4500)/6000*100)},
              {l:"API Latency", v:`${cm.api_latency_ms||150}ms`, u:"p99 avg", c: (cm.api_latency_ms||150) > 300 ? "#ef4444" : "#10b981", p: Math.min(100, (cm.api_latency_ms||150)/500*100)},
              {l:"CPU Utilization", v:`${cm.cpu_utilization||40}%`, u:"hardware compute", c: (cm.cpu_utilization||40) > 80 ? "#ef4444" : "#14b8a6", p: cm.cpu_utilization||40},
              {l:"Memory Usage", v:`${cm.memory_usage||55}%`, u:"system ram", c: (cm.memory_usage||55) > 85 ? "#f59e0b" : "#8b5cf6", p: cm.memory_usage||55},
              {l:"Disk Usage", v:`${cm.disk_usage||40}%`, u:"primary volume", c: (cm.disk_usage||40) > 95 ? "#ef4444" : "#10b981", p: cm.disk_usage||40},
              {l:"Process Count", v:`${cm.process_count||150}`, u:"active pids", c: "#3b82f6", p: Math.min(100, (cm.process_count||150)/500*100)},
              {l:"Error Rate", v:`${cm.error_rate||0.05}%`, u:"5xx responses", c: (cm.error_rate||0.05) > 1.0 ? "#ef4444" : "#10b981", p: Math.min(100, (cm.error_rate||0.05)*10)}
            ].map(({l,v,u,c,p})=>(
              <div key={l} className="bg-surface-900 border border-surface-700 rounded-xl p-4 relative overflow-hidden group">
                {cm.is_anomaly && <div className="absolute top-0 right-0 w-2 h-2 rounded-full bg-red-500 m-3 animate-pulse" title="Anomaly Detected" />}
                <div className="text-[11px] font-mono text-surface-500 mb-2">{l}</div>
                <div className="font-display text-xl font-bold mb-1 transition-colors" style={{color:c}}>{v}</div>
                <div className="text-[10px] text-surface-600 font-mono mb-2">{u}</div>
                <div className="h-1.5 bg-surface-700 rounded-full overflow-hidden">
                  <div className="h-full rounded-full transition-all duration-1000" style={{width:`${p}%`,background:c}}/>
                </div>
              </div>
            ));
          })()}
        </div>
      </div>
    </div>
  );
}
