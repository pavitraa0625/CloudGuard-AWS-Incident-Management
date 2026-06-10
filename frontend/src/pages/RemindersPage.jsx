import React, { useEffect, useState } from "react";
import { remindersAPI } from "../services/api";
import { useAppStore } from "../store";
import toast from "react-hot-toast";

const CATS = ["WORK","HEALTH","PERSONAL","FINANCE","EDUCATION","SOCIAL","OTHER"];
const PRIS = ["LOW","MEDIUM","HIGH","CRITICAL"];
const RECS = ["NONE","DAILY","WEEKLY","MONTHLY"];
const CAT_C = { WORK:"bg-brand-500/10 text-brand-400",HEALTH:"bg-green-500/10 text-green-400",PERSONAL:"bg-amber-500/10 text-amber-400",FINANCE:"bg-cyan-500/10 text-cyan-400",EDUCATION:"bg-orange-500/10 text-orange-400",SOCIAL:"bg-purple-500/10 text-purple-400",OTHER:"bg-surface-700 text-surface-400" };
const PRI_C = { LOW:"bg-green-500/10 text-green-400",MEDIUM:"bg-brand-500/10 text-brand-400",HIGH:"bg-orange-500/10 text-orange-400",CRITICAL:"bg-red-500/10 text-red-400" };
const BLANK = { title:"",description:"",category:"WORK",priority:"MEDIUM",scheduledTime:"",recurrence:"NONE",tags:"" };

export default function RemindersPage() {
  const { reminders,setReminders,addReminder,updateReminder,removeReminder } = useAppStore();
  const [loading,setLoading]     = useState(true);
  const [showForm,setShowForm]   = useState(false);
  const [editId,setEditId]       = useState(null);
  const [form,setForm]           = useState(BLANK);
  const [filter,setFilter]       = useState("ALL");
  const [catF,setCatF]           = useState("ALL");
  const [saving,setSaving]       = useState(false);

  useEffect(() => {
    load();
    const id = setInterval(() => load(true), 5000);
    return () => clearInterval(id);
  }, []);

  const load = async (isPoll = false) => {
    if (!isPoll) setLoading(true);
    try {
      const { data } = await remindersAPI.list({ limit: 100 });
      setReminders(data.data?.reminders || []);
    } catch (_) {
      if (!isPoll) toast.error("Failed to load reminders");
    } finally {
      if (!isPoll) setLoading(false);
    }
  };

  const handle = (e)=>setForm({...form,[e.target.name]:e.target.value});

  const openCreate=()=>{ setForm(BLANK); setEditId(null); setShowForm(true); };
  const openEdit=(r)=>{
    setForm({ title:r.title,description:r.description||"",category:r.category,priority:r.priority,
              scheduledTime:r.scheduledTime?.slice(0,16)||"",recurrence:r.recurrence||"NONE",
              tags:(r.tags||[]).join(", ") });
    setEditId(r.reminderId); setShowForm(true);
  };

  const submit = async(e)=>{
    e.preventDefault();
    if(!form.title||!form.scheduledTime) return toast.error("Title and time are required");
    setSaving(true);
    const payload={ ...form, scheduledTime:new Date(form.scheduledTime).toISOString(),
                    tags:form.tags?form.tags.split(",").map(t=>t.trim()).filter(Boolean):[] };
    try{
      if(editId){
        const{data}=await remindersAPI.update(editId,payload);
        updateReminder(editId,data.data);
        toast.success("Incident updated");
      } else {
        const{data}=await remindersAPI.create(payload);
        addReminder(data.data);
        toast.success("Incident created and EventBridge rule scheduled");
      }
      setShowForm(false); setEditId(null);
    } catch(e){ toast.error(e.response?.data?.error||"Failed to save"); }
    finally{ setSaving(false); }
  };

  const complete = async(id)=>{
    try{ await remindersAPI.complete(id); updateReminder(id,{status:"COMPLETED",completedAt:new Date().toISOString()}); toast.success("Completed!"); }
    catch(_){ toast.error("Failed"); }
  };

  const del = async(id)=>{
    if(!window.confirm("Delete this incident? EventBridge rule will also be removed.")) return;
    try{ await remindersAPI.delete(id); removeReminder(id); toast.success("Incident deleted"); }
    catch(_){ toast.error("Failed to delete"); }
  };

  const filtered = reminders.filter(r=>{
    const st = filter==="ALL"||r.status===filter;
    const ct = catF==="ALL"||r.category===catF;
    return st&&ct;
  });

  const total=reminders.length, done=reminders.filter(r=>r.status==="COMPLETED").length, pend=reminders.filter(r=>r.status==="PENDING").length;

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="font-display text-xl font-bold text-surface-100">Incident Response Center</h1>
          <p className="text-xs text-surface-500 font-mono mt-0.5">Lambda · DynamoDB · EventBridge · AIOps Mitigation</p>
        </div>
        <button onClick={openCreate} className="bg-brand-500 hover:bg-brand-600 text-white font-display font-semibold px-4 py-2.5 rounded-xl text-sm transition-all flex items-center gap-2">
          + New Incident
        </button>
      </div>

      <div className="grid grid-cols-4 gap-3">
        {[{l:"Total Alerts",v:total,c:"text-surface-200"},{l:"Active",v:pend,c:"text-orange-400"},{l:"Resolved",v:done,c:"text-green-400"},
          {l:"Resolution Rate",v:`${total?Math.round(done/total*100):0}%`,c:"text-brand-400"}].map(({l,v,c})=>(
          <div key={l} className="glass-card rounded-xl p-4">
            <div className="text-xs font-mono text-surface-500 uppercase tracking-wider">{l}</div>
            <div className={`font-display text-2xl font-bold mt-1 ${c}`}>{v}</div>
          </div>
        ))}
      </div>

      {showForm && (
        <div className="glass-card border-brand-500/30 rounded-2xl p-5 animate-slide-up">
          <div className="flex justify-between items-center mb-4">
            <div>
              <div className="font-display text-sm font-semibold text-surface-100">{editId?"Edit Incident":"New Incident"}</div>
              <div className="text-xs text-surface-500 font-mono">EventBridge rule auto-created · AI mitigates timing</div>
            </div>
            <button onClick={()=>setShowForm(false)} className="text-surface-500 hover:text-surface-300 text-lg">✕</button>
          </div>
          <form onSubmit={submit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">Title *</label>
                <input name="title" value={form.title} onChange={handle} placeholder="Incident description or alert name" required
                  className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-2.5 text-surface-100 placeholder-surface-500 text-sm focus:outline-none focus:border-brand-500 transition-colors" />
              </div>
              <div>
                <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">Schedule Time *</label>
                <input type="datetime-local" name="scheduledTime" value={form.scheduledTime} onChange={handle} required
                  className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-2.5 text-surface-100 text-sm focus:outline-none focus:border-brand-500 transition-colors" />
              </div>
            </div>
            <div>
              <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">Description</label>
              <textarea name="description" value={form.description} onChange={handle} rows={2} placeholder="Optional details..."
                className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-2.5 text-surface-100 placeholder-surface-500 text-sm focus:outline-none focus:border-brand-500 transition-colors resize-none" />
            </div>
            <div className="grid grid-cols-3 gap-4">
              {[{l:"Category",n:"category",opts:CATS},{l:"Priority",n:"priority",opts:PRIS},{l:"Recurrence",n:"recurrence",opts:RECS}].map(({l,n,opts})=>(
                <div key={n}>
                  <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">{l}</label>
                  <select name={n} value={form[n]} onChange={handle}
                    className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-2.5 text-surface-100 text-sm focus:outline-none focus:border-brand-500 transition-colors">
                    {opts.map(o=><option key={o} value={o}>{o}</option>)}
                  </select>
                </div>
              ))}
            </div>
            <div>
              <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">Tags (comma-separated)</label>
              <input name="tags" value={form.tags} onChange={handle} placeholder="meeting, urgent, client"
                className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-2.5 text-surface-100 placeholder-surface-500 text-sm focus:outline-none focus:border-brand-500 transition-colors" />
            </div>
            <div className="flex gap-3">
              <button type="submit" disabled={saving}
                className="bg-brand-500 hover:bg-brand-600 disabled:opacity-50 text-white font-display font-semibold px-5 py-2.5 rounded-xl text-sm transition-all flex items-center gap-2">
                {saving?<><span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />Saving...</>:(editId?"Update":"Create + AI Mitigate")}
              </button>
              <button type="button" onClick={()=>setShowForm(false)}
                className="bg-surface-700 hover:bg-surface-600 text-surface-300 font-display font-semibold px-5 py-2.5 rounded-xl text-sm transition-all">Cancel</button>
            </div>
          </form>
        </div>
      )}

      <div className="flex gap-2 flex-wrap">
        {["ALL","PENDING","COMPLETED"].map(f=>(
          <button key={f} onClick={()=>setFilter(f)}
            className={`px-4 py-1.5 rounded-full text-xs font-mono font-medium transition-all ${filter===f?"bg-brand-500 text-white":"bg-surface-800 text-surface-400 border border-surface-600 hover:border-brand-500/50"}`}>{f}</button>
        ))}
        <div className="w-px h-6 bg-surface-700 self-center mx-1" />
        {["ALL",...CATS.slice(0,5)].map(c=>(
          <button key={c} onClick={()=>setCatF(c)}
            className={`px-3 py-1.5 rounded-full text-xs font-mono font-medium transition-all ${catF===c?"bg-surface-600 text-surface-100":"bg-surface-800 text-surface-500 border border-surface-600 hover:border-surface-500"}`}>
            {c==="ALL"?"All Categories":c}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex justify-center py-12"><div className="w-6 h-6 border-2 border-brand-500/30 border-t-brand-500 rounded-full animate-spin" /></div>
      ) : filtered.length===0 ? (
        <div className="text-center py-16 text-surface-500"><div className="text-4xl mb-3">🛡️</div><div className="font-display text-base text-surface-400">No active incidents</div><div className="text-sm mt-1">Systems are healthy.</div></div>
      ) : (
        <div className="space-y-2">
          {filtered.map(r=>(
            <div key={r.reminderId}
              className={`glass-card rounded-xl px-4 py-3.5 flex items-center gap-3 hover:border-brand-500/30 transition-all group ${r.status==="COMPLETED"?"border-surface-700 opacity-60":"border-surface-600"}`}>
              <button onClick={()=>r.status!=="COMPLETED"&&complete(r.reminderId)}
                className={`w-5 h-5 rounded-md border-2 flex items-center justify-center flex-shrink-0 transition-all ${r.status==="COMPLETED"?"bg-green-500 border-green-500 text-white":"border-surface-500 hover:border-green-400"}`}>
                {r.status==="COMPLETED"&&<span className="text-xs">✓</span>}
              </button>
              <div className="flex-1 min-w-0">
                <div className={`text-sm font-medium ${r.status==="COMPLETED"?"line-through text-surface-500":"text-surface-200"}`}>{r.title}</div>
                <div className="flex flex-wrap items-center gap-2 mt-1.5">
                  <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full ${CAT_C[r.category]||CAT_C.OTHER}`}>{r.category}</span>
                  <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full ${PRI_C[r.priority]||PRI_C.MEDIUM}`}>{r.priority}</span>
                  {r.recurrence&&r.recurrence!=="NONE"&&<span className="text-[10px] font-mono text-surface-500">↻ {r.recurrence}</span>}
                  {r.aiOptimizedTime&&r.aiOptimizedTime!==r.scheduledTime&&<span className="text-[10px] font-mono text-brand-600 bg-brand-50 border border-brand-200 px-2 py-0.5 rounded-full">⚡ AI mitigated</span>}
                  {r.eventBridgeRuleId&&<span className="text-[10px] font-mono text-amber-400 bg-amber-500/10 px-2 py-0.5 rounded-full">⚡ EventBridge</span>}
                  {(r.tags||[]).slice(0,2).map(t=><span key={t} className="text-[10px] font-mono text-surface-500 bg-surface-700 px-2 py-0.5 rounded-full">#{t}</span>)}
                </div>
              </div>
              <div className="text-right flex-shrink-0">
                <div className="text-xs font-mono text-surface-400">🕐 {(r.aiOptimizedTime||r.scheduledTime)?.slice(11,16)}</div>
                <div className="text-[10px] text-surface-600 font-mono mt-0.5">{r.scheduledTime?.slice(0,10)}</div>
              </div>
              <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
                <button onClick={()=>openEdit(r)} className="p-1.5 text-surface-500 hover:text-brand-400 hover:bg-brand-500/10 rounded-lg transition-all text-xs">✏️</button>
                <button onClick={()=>del(r.reminderId)} className="p-1.5 text-surface-500 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-all text-xs">🗑️</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
