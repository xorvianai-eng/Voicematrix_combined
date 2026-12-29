import { useCallback, useEffect, useState } from "react";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "sonner";
import { Activity, AlertTriangle, CheckCircle2, History, Loader2, PauseCircle, PlayCircle, RefreshCw, ShieldCheck, XCircle } from "lucide-react";

const title = (value) => (value || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
const time = (seconds) => `${Math.floor((seconds || 0) / 60)}m ${Math.round((seconds || 0) % 60)}s`;

function Badge({ children, warn }) {
  return <span className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] uppercase tracking-wider ${warn ? "border-amber-500/30 text-amber-500" : "border-primary/30 text-primary"}`}>{children}</span>;
}

export default function ProgrammeDeliveryAdmin() {
  const [items, setItems] = useState([]);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [filter, setFilter] = useState("all");
  const [status, setStatus] = useState({ action: "pause", reason: "" });
  const [correction, setCorrection] = useState({ session_id: "", completion_status: "completed", actual_listening_seconds: 0, playback_position_seconds: 0, reason: "" });

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/admin/sound-therapy/delivery");
      setItems(data.items || []);
      if (!data.items?.length) setDetail(null);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setLoading(false); }
  }, []);
  useEffect(() => { load(); }, [load]);

  const open = async (id) => {
    setBusy("open");
    try {
      const { data } = await api.get(`/admin/sound-therapy/delivery/${id}`);
      setDetail(data); setFilter("all");
      setCorrection({ session_id: "", completion_status: "completed", actual_listening_seconds: 0, playback_position_seconds: 0, reason: "" });
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };
  const changeStatus = async () => {
    setBusy("status");
    try {
      const { data } = await api.post(`/admin/sound-therapy/delivery/${detail.programme_id}/status`, status);
      setDetail(data); setStatus({ action: "pause", reason: "" }); await load();
      toast.success(`Programme ${status.action} action recorded with audit evidence.`);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };
  const correct = async () => {
    setBusy("correction");
    try {
      const { data } = await api.post(`/admin/sound-therapy/listening-sessions/${correction.session_id}/correction`, {
        ...correction,
        actual_listening_seconds: Number(correction.actual_listening_seconds),
        playback_position_seconds: Number(correction.playback_position_seconds),
      });
      setDetail(data); toast.success("Correction appended to listening history and audit log.");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  if (loading) return <div className="py-16 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div>;
  const sessions = detail?.sessions.filter((row) => filter === "missed" ? row.completion_status === "missed" : true) || [];
  return <div className="space-y-5" data-testid="programme-delivery-admin">
    <div className="rounded-2xl border border-border bg-card p-5 flex flex-wrap items-start gap-3"><Activity className="text-primary mt-1" /><div className="flex-1 min-w-64"><h3 className="font-serif text-2xl">Programme Delivery & Listening</h3><p className="text-sm text-muted-foreground mt-1">Monitor customer lifecycle, scheduled sessions, interruptions, missed sessions, and completion. Corrections append auditable evidence; historical listening events are never silently rewritten.</p></div><Button variant="outline" className="rounded-full" onClick={load}><RefreshCw size={14} /> Refresh</Button></div>
    <div className="overflow-x-auto rounded-2xl border border-border bg-card"><table className="w-full min-w-[960px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Customer / programme", "Lifecycle", "Start / day", "Progress", "Completed / pending / missed", "Action"].map((h) => <th key={h} className="px-4 py-3">{h}</th>)}</tr></thead><tbody>{items.map((item) => <tr key={item.programme_id} className="border-t border-border"><td className="px-4 py-4">{item.customer_name}<p className="text-xs text-muted-foreground mt-1">{item.programme.name} · {item.programme.duration_days} days</p></td><td className="px-4 py-4"><Badge warn={["paused", "cancelled"].includes(item.lifecycle_status)}>{title(item.lifecycle_status)}</Badge></td><td className="px-4 py-4">{item.start_date || "Not activated"}<p className="text-xs text-muted-foreground mt-1">{item.progress.current_programme_day ? `Day ${item.progress.current_programme_day}` : item.timezone}</p></td><td className="px-4 py-4 font-serif text-xl text-primary">{item.progress.progress_percent}%</td><td className="px-4 py-4 text-xs">{item.progress.completed_sessions} / {item.progress.pending_sessions} / {item.progress.missed_sessions}</td><td className="px-4 py-4"><Button size="sm" variant="outline" className="rounded-full" onClick={() => open(item.programme_id)}>Inspect activity</Button></td></tr>)}</tbody></table>{!items.length && <p className="p-10 text-center text-muted-foreground">No personalised programmes are available for delivery.</p>}</div>
    {detail && <>
      <div className="rounded-2xl border border-border bg-card p-5"><div className="flex flex-wrap justify-between gap-3"><div><Badge warn={detail.lifecycle_status === "paused"}>{title(detail.lifecycle_status)}</Badge><h4 className="font-serif text-3xl text-primary mt-3">{detail.customer_name} · {detail.programme.name}</h4><p className="text-xs text-muted-foreground mt-2 break-all">Source {detail.source_report.public_report_id} · SHA-256 {detail.source_report.sha256}</p></div><div className="grid grid-cols-2 gap-2 text-center"><Metric label="Progress" value={`${detail.progress.progress_percent}%`} /><Metric label="Sessions" value={detail.progress.total_sessions} /><Metric label="Completed" value={detail.progress.completed_sessions} /><Metric label="Missed" value={detail.progress.missed_sessions} /></div></div></div>
      {detail.validation_results.length > 0 && <div className="rounded-xl border border-amber-500/30 bg-amber-500/5 p-4 text-sm text-amber-500 flex gap-2"><AlertTriangle size={17} className="shrink-0" />{detail.validation_results.length} unresolved Phase 4 validation issue(s). Activation and playback remain blocked.</div>}
      <div className="rounded-2xl border border-border bg-card p-5"><h4 className="font-medium flex items-center gap-2"><ShieldCheck size={17} className="text-primary" /> Administrator access control</h4><div className="grid md:grid-cols-[220px_1fr_auto] gap-3 items-end mt-3"><div><Label htmlFor="delivery-action">Action</Label><select id="delivery-action" value={status.action} onChange={(e) => setStatus({ ...status, action: e.target.value })} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3"><option value="pause">Pause access</option><option value="resume">Resume access</option><option value="cancel">Cancel programme</option></select></div><div><Label htmlFor="delivery-action-reason">Documented reason · required</Label><Textarea id="delivery-action-reason" value={status.reason} onChange={(e) => setStatus({ ...status, reason: e.target.value })} className="bg-secondary mt-1 min-h-10" /></div><Button className="rounded-full" onClick={changeStatus} disabled={busy === "status"}>{status.action === "pause" ? <PauseCircle size={14} /> : status.action === "resume" ? <PlayCircle size={14} /> : <XCircle size={14} />} Record {status.action}</Button></div></div>
      <div className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border flex flex-wrap justify-between items-center gap-3"><h4 className="font-serif text-xl">Listening activity</h4><select aria-label="Filter listening activity" value={filter} onChange={(e) => setFilter(e.target.value)} className="h-9 rounded-md border border-border bg-secondary px-3 text-xs"><option value="all">All sessions · {detail.sessions.length}</option><option value="missed">Missed sessions · {detail.progress.missed_sessions}</option></select></div><div className="overflow-x-auto"><table className="w-full min-w-[1080px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Date / day", "Track", "Status", "Actual listening", "Position", "Interruptions", "Revision", "Start / end"].map((h) => <th key={h} className="px-4 py-3">{h}</th>)}</tr></thead><tbody>{sessions.map((row) => <tr key={row.session_id} className="border-t border-border"><td className="px-4 py-3">{row.scheduled_date}<p className="text-xs text-muted-foreground">Day {row.programme_day}</p></td><td className="px-4 py-3">{row.sequence}. {row.audio_title}<p className="text-xs text-muted-foreground">{title(row.category)}</p></td><td className="px-4 py-3"><Badge warn={row.completion_status === "missed"}>{title(row.completion_status)}</Badge></td><td className="px-4 py-3">{time(row.actual_listening_seconds)}</td><td className="px-4 py-3">{time(row.playback_position_seconds)}</td><td className="px-4 py-3">{row.interruption_count}</td><td className="px-4 py-3">v{row.revision}</td><td className="px-4 py-3 text-xs text-muted-foreground">{row.started_at ? new Date(row.started_at).toLocaleString() : "—"}<br />{row.ended_at ? new Date(row.ended_at).toLocaleString() : "—"}</td></tr>)}</tbody></table></div>{!sessions.length && <p className="p-8 text-center text-muted-foreground">No listening sessions match this view.</p>}</div>
      <div className="rounded-2xl border border-border bg-card p-5" data-testid="session-correction-panel"><h4 className="font-medium">Correct a documented administrative error</h4><p className="text-xs text-muted-foreground mt-1">This appends a correction event and before/after audit record. Existing listening events remain unchanged.</p><div className="grid md:grid-cols-2 lg:grid-cols-4 gap-3 mt-4"><div className="lg:col-span-2"><Label htmlFor="correction-session">Listening session</Label><select id="correction-session" value={correction.session_id} onChange={(e) => { const row = detail.sessions.find((s) => s.session_id === e.target.value); setCorrection({ ...correction, session_id: e.target.value, actual_listening_seconds: row?.actual_listening_seconds || 0, playback_position_seconds: row?.playback_position_seconds || 0 }); }} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3 text-sm"><option value="">Select session</option>{detail.sessions.map((row) => <option key={row.session_id} value={row.session_id}>{row.scheduled_date} · {row.sequence}. {row.audio_title}</option>)}</select></div><div><Label htmlFor="correction-status">Corrected status</Label><select id="correction-status" value={correction.completion_status} onChange={(e) => setCorrection({ ...correction, completion_status: e.target.value })} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3"><option value="pending">Pending</option><option value="missed">Missed</option><option value="completed">Completed</option></select></div><div><Label htmlFor="correction-actual">Actual listening seconds</Label><Input id="correction-actual" type="number" min="0" value={correction.actual_listening_seconds} onChange={(e) => setCorrection({ ...correction, actual_listening_seconds: e.target.value })} className="bg-secondary mt-1" /></div><div><Label htmlFor="correction-position">Playback position seconds</Label><Input id="correction-position" type="number" min="0" value={correction.playback_position_seconds} onChange={(e) => setCorrection({ ...correction, playback_position_seconds: e.target.value })} className="bg-secondary mt-1" /></div><div className="lg:col-span-3"><Label htmlFor="correction-reason">Documented correction reason · required</Label><Textarea id="correction-reason" value={correction.reason} onChange={(e) => setCorrection({ ...correction, reason: e.target.value })} className="bg-secondary mt-1" /></div></div><Button className="rounded-full mt-3" onClick={correct} disabled={!correction.session_id || correction.reason.trim().length < 5 || busy === "correction"}><CheckCircle2 size={14} /> Append correction</Button></div>
      <div className="rounded-2xl border border-border bg-card p-5"><h4 className="font-serif text-xl flex items-center gap-2"><History size={17} className="text-primary" /> Delivery history</h4><div className="grid md:grid-cols-2 gap-3 mt-4">{detail.audits.map((row) => <div key={row.audit_id} className="rounded-xl border border-border p-3 text-xs"><p>{title(row.action)}</p><p className="text-muted-foreground mt-1">{row.actor_email} · {new Date(row.created_at).toLocaleString()}</p><p className="text-muted-foreground mt-1">{row.reason}</p></div>)}</div>{!detail.audits.length && <p className="text-sm text-muted-foreground mt-3">No delivery audit events yet.</p>}<p className="text-xs text-muted-foreground mt-4">{detail.events.length} append-only listening/correction events retained for this programme.</p></div>
    </>}
  </div>;
}

function Metric({ label, value }) {
  return <div className="rounded-lg border border-border bg-secondary/40 p-3 min-w-24"><p className="text-[10px] uppercase text-muted-foreground">{label}</p><p className="font-serif text-xl text-primary">{value}</p></div>;
}
