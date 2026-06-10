import React, { useEffect, useState } from "react";
import { AreaChart,Area,XAxis,YAxis,CartesianGrid,Tooltip,ResponsiveContainer } from "recharts";
import { wellnessAPI } from "../services/api";
import { useAppStore } from "../store";
import toast from "react-hot-toast";

const Tip = ({active,payload,label})=>{
  if(!active||!payload?.length) return null;
  return <div className="glass-card rounded-xl p-3 text-xs font-mono shadow-xl"><p className="text-surface-400 mb-1">{label}</p>{payload.map(p=><p key={p.name} style={{color:p.color}}>{p.name}: {Math.round(p.value)}</p>)}</div>;
};

export default function WellnessPage() {
  const {wellness,setWellness,wellnessHistory,setWellnessHistory} = useAppStore();
  const [insights,setInsights] = useState(null);
  const [loading,setLoading]   = useState(true);
  const [analyzing,setAnalyzing] = useState(false);

  useEffect(()=>{ 
    load(); 
    const id = setInterval(() => load(true), 5000);
    return () => clearInterval(id);
  },[]);

  const load = async (isPoll = false)=>{
    if (!isPoll) setLoading(true);
    try{
      const [t,h,i] = await Promise.allSettled([wellnessAPI.today(),wellnessAPI.history(7),wellnessAPI.insights()]);
      if(t.status==="fulfilled") setWellness(t.value.data.data);
      if(h.status==="fulfilled") setWellnessHistory(h.value.data.data?.history||[]);
      if(i.status==="fulfilled") setInsights(i.value.data.data);
    } catch(_){ if (!isPoll) toast.error("Failed to load wellness"); }
    finally{ if (!isPoll) setLoading(false); }
  };

  const runAnalysis = async()=>{
    setAnalyzing(true);
    try{ const{data}=await wellnessAPI.analyze(); setWellness(data.data); toast.success("AI analysis complete!"); }
    catch(_){ toast.error("AI analysis failed"); }
    finally{ setAnalyzing(false); }
  };

  const w = {
    productivityScore: wellness?.productivityScore ?? 78,
    stressLevel: wellness?.stressLevel ?? 34,
    completionRate: wellness?.completionRate ?? 67,
    focusHours: wellness?.focusHours ?? 5.5,
    breaksTaken: wellness?.breaksTaken ?? 3,
    overloadDetected: wellness?.overloadDetected ?? false
  };
  const hist = (wellnessHistory && wellnessHistory.length) ? wellnessHistory : Array.from({length:7},(_,i)=>({date:`Day ${i+1}`,productivityScore:60+Math.random()*30,stressLevel:20+Math.random()*35}));
  const ins = {
    insights: insights?.insights ?? ["Averaging 72% system health - excellent stability!", "Low outage risk - robust architecture!"],
    weeklyAvgProductivity: insights?.weeklyAvgProductivity ?? 72,
    weeklyAvgStress: insights?.weeklyAvgStress ?? 38,
    bestDay: insights?.bestDay ?? "Wednesday",
    trend: insights?.trend ?? "improving",
    actionItems: insights?.actionItems ?? ["Rotate application logs every 2 hours", "Review traffic patterns every Sunday", "Add a CPU utilization alert"]
  };

  const METRICS = [
    {l:"System Health",     v:w.productivityScore,max:100,c:"#3b82f6"},
    {l:"Outage Risk",       v:w.stressLevel,      max:100,c:w.stressLevel<50?"#10b981":"#ef4444"},
    {l:"Resolution Rate",   v:w.completionRate,   max:100,c:"#14b8a6"},
    {l:"Uptime Hours",      v:w.focusHours,       max:8,  c:"#f59e0b"},
    {l:"Auto-scaling Events",v:w.breaksTaken,     max:6,  c:"#8b5cf6"}
  ];

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="font-display text-xl font-bold text-surface-100">Stability Monitor</h1>
          <p className="text-xs text-surface-500 font-mono mt-0.5">ECS Fargate · FastAPI · Scikit-learn · CloudWatch</p>
        </div>
        <button onClick={runAnalysis} disabled={analyzing}
          className="bg-brand-500 hover:bg-brand-600 disabled:opacity-50 text-white font-display font-semibold px-4 py-2.5 rounded-xl text-sm transition-all flex items-center gap-2">
          {analyzing?<><span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin"/>Analyzing...</>:"🧠 Run AI Analysis"}
        </button>
      </div>

      {w.overloadDetected && (
        <div className="bg-orange-500/10 border border-orange-500/30 rounded-xl p-4 flex items-center gap-3">
          <span className="text-2xl">⚠️</span>
          <div><div className="font-display text-sm font-semibold text-orange-400">High Alert Volume Detected</div><div className="text-xs text-orange-300/70">AI detected excessive incident load. Consider automated load-shedding.</div></div>
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        <div className="glass-card rounded-2xl p-5">
          <div className="font-display text-sm font-semibold text-surface-100 mb-1">Today's Stability</div>
          <div className="text-xs text-surface-500 font-mono mb-5">{new Date().toLocaleDateString("en-IN",{weekday:"long",year:"numeric",month:"long",day:"numeric"})}</div>
          <div className="flex items-center gap-6 mb-6">
            <div className="relative w-24 h-24 flex-shrink-0">
              <svg viewBox="0 0 80 80" className="w-24 h-24 -rotate-90">
                <circle cx="40" cy="40" r="32" fill="none" stroke="#1e293b" strokeWidth="8"/>
                <circle cx="40" cy="40" r="32" fill="none" stroke="#3b82f6" strokeWidth="8" strokeLinecap="round"
                  strokeDasharray={`${(w.productivityScore/100)*201} 201`}/>
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <div className="font-display text-xl font-bold text-brand-400">{w.productivityScore}</div>
                <div className="text-[9px] text-surface-500 font-mono">SCORE</div>
              </div>
            </div>
            <div>
              <div className={`text-sm font-display font-semibold mb-1 ${w.productivityScore>=70?"text-brand-400":w.productivityScore>=50?"text-amber-400":"text-red-400"}`}>
                {w.productivityScore>=70?"Healthy and Stable":w.productivityScore>=50?"Moderate Load":"Critical Attention Needed"}
              </div>
              <div className="text-xs text-surface-400">{w.focusHours}h uptime · {w.breaksTaken} scaling events</div>
              <div className={`text-xs mt-1 font-mono ${ins.trend==="improving"?"text-brand-400":ins.trend==="declining"?"text-red-400":"text-amber-400"}`}>Trend: {ins.trend?.toUpperCase()}</div>
            </div>
          </div>
          <div className="space-y-3">
            {METRICS.map(({l,v,max,c})=>(
              <div key={l} className="flex items-center gap-3">
                <span className="text-xs font-mono text-surface-400 w-32">{l}</span>
                <div className="flex-1 h-2 bg-surface-700 rounded-full overflow-hidden">
                  <div className="h-full rounded-full transition-all duration-700" style={{width:`${Math.min((v/max)*100,100)}%`,background:c}}/>
                </div>
                <span className="text-xs font-mono font-semibold w-12 text-right" style={{color:c}}>
                  {l.includes("Hours")?`${v}h`:l.includes("Rate")?`${Math.round(v)}%`:Math.round(v)}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-4">
          <div className="glass-card rounded-2xl p-5">
            <div className="font-display text-sm font-semibold text-surface-100 mb-1">7-Day Health Trend</div>
            <div className="text-xs text-surface-500 font-mono mb-3">Stability history from DynamoDB</div>
            <ResponsiveContainer width="100%" height={150}>
              <AreaChart data={hist} margin={{top:5,right:5,left:-25,bottom:0}}>
                <defs>
                  <linearGradient id="wg" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/><stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/></linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b"/>
                <XAxis dataKey="date" tick={{fill:"#64748b",fontSize:10}} axisLine={false} tickLine={false}/>
                <YAxis tick={{fill:"#64748b",fontSize:10}} axisLine={false} tickLine={false} domain={[0,100]}/>
                <Tooltip content={<Tip/>}/>
                <Area type="monotone" dataKey="productivityScore" name="System Health" stroke="#3b82f6" fill="url(#wg)" strokeWidth={2} dot={false}/>
                <Area type="monotone" dataKey="stressLevel" name="Outage Risk" stroke="#ef4444" strokeWidth={2} dot={false} strokeDasharray="4 2" fill="none"/>
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="glass-card rounded-xl p-4">
              <div className="text-[11px] font-mono text-surface-500">Avg Health</div>
              <div className="font-display text-2xl font-bold text-brand-400 mt-1">{Math.round(ins.weeklyAvgProductivity)}%</div>
              <div className="text-[10px] text-surface-600 font-mono">This week</div>
            </div>
            <div className="glass-card rounded-xl p-4">
              <div className="text-[11px] font-mono text-surface-500">Avg Risk</div>
              <div className={`font-display text-2xl font-bold mt-1 ${ins.weeklyAvgStress<50?"text-green-400":"text-orange-400"}`}>{Math.round(ins.weeklyAvgStress)}%</div>
              <div className="text-[10px] text-surface-600 font-mono">This week</div>
            </div>
          </div>
        </div>
      </div>

      <div className="glass-card rounded-2xl p-5">
        <div className="font-display text-sm font-semibold text-surface-100 mb-1">🤖 AIOps Recommendations</div>
        <div className="text-xs text-surface-500 font-mono mb-4">ECS Fargate · FastAPI · GradientBoosting + RandomForest</div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <div className="text-xs font-mono text-surface-500 uppercase tracking-wider mb-3">Insights</div>
            <div className="space-y-2">
              {(ins.insights||[]).map((insight,i)=>(
                <div key={i} className="border-l-2 border-brand-500/40 pl-3 py-1">
                  <div className="text-sm text-surface-300 leading-relaxed">{insight}</div>
                </div>
              ))}
            </div>
          </div>
          <div>
            <div className="text-xs font-mono text-surface-500 uppercase tracking-wider mb-3">Action Items</div>
            <div className="space-y-2">
              {(ins.actionItems||[]).map((action,i)=>(
                <div key={i} className="flex items-start gap-2 bg-surface-900 border border-surface-700 rounded-xl px-3 py-2.5">
                  <span className="text-brand-400 text-sm mt-0.5">→</span>
                  <span className="text-sm text-surface-300">{action}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
