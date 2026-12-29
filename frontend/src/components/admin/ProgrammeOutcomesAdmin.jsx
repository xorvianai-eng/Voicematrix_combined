import { useCallback, useEffect, useState } from "react";
import { Activity, AlertTriangle, BarChart3, CheckCircle2, FileClock, GitCompareArrows, History, Loader2, RefreshCw, RotateCcw, ShieldCheck } from "lucide-react";
import { toast } from "sonner";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import AudioAssetValidationPanel from "@/components/admin/AudioAssetValidationPanel";

const title = (value) => (value || "").replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());
const minutes = (seconds) => `${Math.floor((seconds || 0) / 60)}m ${Math.round((seconds || 0) % 60)}s`;

function Badge({ value }) {
  const warning = value?.includes("incomplete") || value?.includes("blocked") || value === "rejected";
  return <span className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] uppercase tracking-wider ${warning ? "border-amber-500/30 text-amber-500" : "border-primary/30 text-primary"}`}>{title(value)}</span>;
}

function Metric({ label, value }) {
  return <div className="rounded-xl border border-border bg-secondary/30 p-4"><p className="text-[10px] uppercase tracking-[0.14em] text-muted-foreground">{label}</p><p className="font-serif text-2xl text-primary mt-2 break-words">{value ?? 0}</p></div>;
}

export default function ProgrammeOutcomesAdmin() {
  const [overview, setOverview] = useState(null);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [followUp, setFollowUp] = useState("");
  const [completion, setCompletion] = useState({ action: "confirm_incomplete", reason: "" });
  const [renewal, setRenewal] = useState({ action: "approve", programme_code: "", reason: "" });

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/admin/sound-therapy/outcomes");
      setOverview(data);
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const open = async (id) => {
    setBusy("open");
    try {
      const { data } = await api.get(`/admin/sound-therapy/outcomes/${id}`);
      setDetail(data);
      setFollowUp("");
      setCompletion({ action: "confirm_incomplete", reason: "" });
      setRenewal({ action: "approve", programme_code: "", reason: "" });
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
    } finally {
      setBusy("");
    }
  };

  const mutate = async (path, payload, label) => {
    setBusy(label);
    try {
      const { data } = await api.post(`/admin/sound-therapy/outcomes/${detail.programme_id}/${path}`, payload);
      setDetail(data);
      await load();
      toast.success(data.deduplicated ? "Existing record returned without duplication." : `${label} recorded with append-only audit evidence.`);
      return true;
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
      return false;
    } finally {
      setBusy("");
    }
  };

  const linkFollowUp = async () => {
    if (await mutate("follow-up", { report_id: followUp }, "Follow-up comparison")) setFollowUp("");
  };
  const reviewCompletion = () => mutate("review", completion, "Completion review");
  const assessRenewal = () => mutate("renewal/assess", {}, "Renewal assessment");
  const reviewRenewal = () => mutate("renewal/review", {
    ...renewal,
    programme_code: renewal.programme_code || null,
  }, "Renewal review");

  if (loading) return <div className="py-16 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div>;
  const summary = overview?.summary || {};
  const distributionMax = Math.max(1, ...(overview?.adherence_distribution || []).map((row) => row.count));
  return <div className="space-y-6" data-testid="programme-outcomes-admin">
    <div className="rounded-2xl border border-border bg-card p-5 flex flex-wrap items-start gap-3">
      <Activity className="text-primary mt-1 shrink-0" />
      <div className="flex-1 min-w-64"><h3 className="font-serif text-2xl">Outcomes & Completion</h3><p className="text-sm text-muted-foreground mt-1">Evidence-based adherence, programme closure, neutral report comparisons, reviewed renewals, and the separate real-MP3 validation gate.</p></div>
      <Button variant="outline" className="rounded-full" onClick={load}><RefreshCw size={14} /> Refresh</Button>
    </div>

    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
      <Metric label="Active programmes" value={summary.active_programmes} />
      <Metric label="Completed" value={summary.completed_programmes} />
      <Metric label="Incomplete" value={summary.incomplete_programmes} />
      <Metric label="Renewal review" value={summary.renewal_eligibility} />
    </div>

    <div className="grid lg:grid-cols-2 gap-4">
      <section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-medium flex items-center gap-2"><BarChart3 size={17} className="text-primary" /> Adherence distribution</h4><div className="space-y-3 mt-5">{(overview?.adherence_distribution || []).map((row) => <div key={row.bucket} className="grid grid-cols-[56px_1fr_28px] items-center gap-3 text-xs"><span>{row.bucket}%</span><div className="h-2 rounded-full bg-secondary overflow-hidden"><div className="h-full bg-primary" style={{ width: `${row.count * 100 / distributionMax}%` }} /></div><span className="text-primary text-right">{row.count}</span></div>)}</div></section>
      <section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-medium flex items-center gap-2"><FileClock size={17} className="text-primary" /> Completion trends</h4>{overview?.completion_trends?.length ? <div className="mt-4 space-y-3">{overview.completion_trends.map((row) => <div key={row.month} className="flex justify-between border-b border-border pb-2 text-sm"><span>{row.month}</span><span className="text-muted-foreground">{row.completed} completed · {row.incomplete} incomplete</span></div>)}</div> : <p className="text-sm text-muted-foreground mt-4">Trends appear when programme outcomes are available.</p>}</section>
    </div>

    <div className="overflow-x-auto rounded-2xl border border-border bg-card">
      <table className="w-full min-w-[1060px] text-sm" data-testid="outcomes-programme-table"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Customer / programme", "Delivery", "Completion", "Dates", "Adherence", "Sessions", "Renewal", "Action"].map((head) => <th className="px-4 py-3" key={head}>{head}</th>)}</tr></thead><tbody>{(overview?.items || []).map((item) => <tr key={item.programme_id} className="border-t border-border"><td className="px-4 py-4">{item.customer_name}<p className="text-xs text-muted-foreground mt-1">{item.programme.name} · {item.programme.duration_days} days</p></td><td className="px-4 py-4"><Badge value={item.delivery_status} /></td><td className="px-4 py-4"><Badge value={item.completion_status} /></td><td className="px-4 py-4 text-xs">{item.start_date || "Not activated"}<br /><span className="text-muted-foreground">{item.end_date || "No end date"}</span></td><td className="px-4 py-4 font-serif text-xl text-primary">{item.adherence_score}%</td><td className="px-4 py-4 text-xs">{item.completed_sessions} completed<br /><span className="text-muted-foreground">{item.missed_sessions} missed / {item.scheduled_sessions} scheduled</span></td><td className="px-4 py-4"><Badge value={item.renewal_status || "not assessed"} /></td><td className="px-4 py-4"><Button size="sm" variant="outline" className="rounded-full" onClick={() => open(item.programme_id)}>Open outcome</Button></td></tr>)}</tbody></table>
      {!overview?.items?.length && <p className="p-10 text-center text-muted-foreground">No programme outcomes are available yet.</p>}
    </div>

    {detail && <OutcomeDetail detail={detail} busy={busy} followUp={followUp} setFollowUp={setFollowUp} completion={completion} setCompletion={setCompletion} renewal={renewal} setRenewal={setRenewal} onFollowUp={linkFollowUp} onCompletion={reviewCompletion} onAssess={assessRenewal} onRenewalReview={reviewRenewal} />}
  </div>;
}

function OutcomeDetail({ detail, busy, followUp, setFollowUp, completion, setCompletion, renewal, setRenewal, onFollowUp, onCompletion, onAssess, onRenewalReview }) {
  const analytics = detail.analytics;
  const report = detail.outcome_report;
  return <div className="space-y-5 border-t border-border pt-6">
    <section className="rounded-2xl border border-primary/25 bg-primary/5 p-5"><div className="flex flex-wrap justify-between gap-4"><div><Badge value={detail.completion_status} /><h4 className="font-serif text-3xl text-primary mt-3">{detail.customer_name} · {detail.programme.name}</h4><p className="text-xs text-muted-foreground mt-2 break-all">Original {detail.source_report.public_report_id} · SHA-256 {detail.source_report.sha256}</p></div><div className="text-sm text-muted-foreground">{detail.start_date || "Not started"} → {detail.end_date || "No end date"}<br />{detail.timezone}</div></div><div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3 mt-5"><Metric label="Scheduled" value={analytics.scheduled_sessions} /><Metric label="Valid completed" value={analytics.completed_sessions} /><Metric label="Missed" value={analytics.missed_sessions} /><Metric label="Interrupted" value={analytics.interrupted_sessions} /><Metric label="Replayed" value={analytics.replayed_sessions} /><Metric label="Adherence" value={`${analytics.adherence_score}%`} /></div></section>

    <section className="grid lg:grid-cols-2 gap-4"><div className="rounded-2xl border border-border bg-card p-5"><h4 className="font-serif text-xl">Programme outcome report</h4><p className="text-sm text-muted-foreground mt-2">{analytics.listening_minutes} actual listening minutes · {report.sessions_completed}/{report.sessions_scheduled} valid completed sessions.</p><ul className="list-disc pl-5 text-sm space-y-2 mt-4">{report.neutral_observations.map((text) => <li key={text}>{text}</li>)}</ul><p className="text-sm text-primary mt-4">{report.next_step_recommendation}</p><p className="text-xs text-muted-foreground mt-3">No clinical improvement, disease prevention, diagnosis, or treatment claim is made.</p></div><WeeklyAdherence rows={analytics.weekly_adherence} /></section>

    {analytics.consistently_missed_sessions.length > 0 && <section className="rounded-2xl border border-amber-500/30 bg-card p-5"><h4 className="font-medium text-amber-500 flex items-center gap-2"><AlertTriangle size={17} /> Consistently missed sessions</h4><div className="grid md:grid-cols-2 gap-3 mt-4">{analytics.consistently_missed_sessions.map((row) => <div key={`${row.audio_title}-${row.category}`} className="rounded-xl border border-border p-3 text-sm"><p>{row.audio_title}</p><p className="text-xs text-muted-foreground mt-1">{title(row.category)} · {row.missed_count}/{row.scheduled_count} missed · Days {row.programme_days.join(", ")}</p></div>)}</div></section>}

    <section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-serif text-xl flex items-center gap-2"><GitCompareArrows size={18} className="text-primary" /> Before-and-after JVSCAN comparison</h4><div className="grid md:grid-cols-[1fr_auto] gap-3 items-end mt-4"><div><Label htmlFor="admin-follow-up-report">New authenticated Planetary report ID</Label><Input id="admin-follow-up-report" value={followUp} onChange={(event) => setFollowUp(event.target.value)} placeholder="24-character report ID" className="bg-secondary mt-1 font-mono text-xs" /></div><Button className="rounded-full" onClick={onFollowUp} disabled={busy === "Follow-up comparison" || !/^[a-f0-9]{24}$/i.test(followUp)}>Link & compare</Button></div>{detail.comparison ? <Comparison comparison={detail.comparison} admin /> : <p className="text-sm text-muted-foreground mt-4">No follow-up comparison is available. Historical reports remain unchanged.</p>}</section>

    <section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-medium flex items-center gap-2"><CheckCircle2 size={17} className="text-primary" /> Documented completion review</h4><p className="text-xs text-muted-foreground mt-1">Confirm completed only when every scheduled session has accepted valid listening evidence. Elapsed days alone are insufficient.</p><div className="grid md:grid-cols-[240px_1fr_auto] gap-3 items-end mt-4"><div><Label htmlFor="completion-action">Review outcome</Label><select id="completion-action" value={completion.action} onChange={(event) => setCompletion({ ...completion, action: event.target.value })} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3 text-sm"><option value="confirm_incomplete">Confirm incomplete</option><option value="confirm_completed">Confirm completed</option></select></div><div><Label htmlFor="completion-reason">Reason · required</Label><Textarea id="completion-reason" value={completion.reason} onChange={(event) => setCompletion({ ...completion, reason: event.target.value })} className="bg-secondary mt-1 min-h-10" /></div><Button className="rounded-full" onClick={onCompletion} disabled={busy === "Completion review" || completion.reason.trim().length < 5}>Record review</Button></div></section>

    <section className="rounded-2xl border border-border bg-card p-5"><div className="flex flex-wrap justify-between items-start gap-3"><div><h4 className="font-serif text-xl flex items-center gap-2"><RotateCcw size={18} className="text-primary" /> Renewal intelligence</h4><p className="text-xs text-muted-foreground mt-1">Uses the latest linked report and existing rules. Approval and customer consent never activate or charge for another programme.</p></div><Button variant="outline" className="rounded-full" onClick={onAssess} disabled={busy === "Renewal assessment"}>Assess latest follow-up</Button></div>{detail.renewal ? <div className="mt-4 space-y-4"><div className="flex flex-wrap items-center gap-3"><Badge value={detail.renewal.status} /><span className="text-sm">{detail.renewal.programme?.name || "No automatic programme"} · {detail.renewal.qualifying_count} qualifying planets · Rule {detail.renewal.rule.rule_key}</span></div><div className="grid md:grid-cols-[180px_180px_1fr_auto] gap-3 items-end"><div><Label htmlFor="renewal-action">Administrator action</Label><select id="renewal-action" value={renewal.action} onChange={(event) => setRenewal({ ...renewal, action: event.target.value })} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3 text-sm"><option value="approve">Approve for consent</option><option value="reject">Reject</option></select></div><div><Label htmlFor="renewal-programme">Manual programme</Label><select id="renewal-programme" value={renewal.programme_code} onChange={(event) => setRenewal({ ...renewal, programme_code: event.target.value })} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3 text-sm"><option value="">Rule default</option><option value="prarambh">Prarambh</option><option value="shakti">Shakti</option><option value="siddhi">Siddhi</option></select></div><div><Label htmlFor="renewal-reason">Reason · required</Label><Textarea id="renewal-reason" value={renewal.reason} onChange={(event) => setRenewal({ ...renewal, reason: event.target.value })} className="bg-secondary mt-1 min-h-10" /></div><Button className="rounded-full" onClick={onRenewalReview} disabled={busy === "Renewal review" || renewal.reason.trim().length < 5}>Record renewal review</Button></div></div> : <p className="text-sm text-muted-foreground mt-4">No renewal assessment has run.</p>}</section>

    <AudioAssetValidationPanel programmeId={detail.programme_id} />
    <section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-serif text-xl flex items-center gap-2"><History size={17} className="text-primary" /> Outcome audit history</h4><div className="grid md:grid-cols-2 gap-3 mt-4">{detail.audits.map((row) => <div key={row.audit_id} className="rounded-xl border border-border p-3 text-xs"><p>{title(row.action)}</p><p className="text-muted-foreground mt-1">{row.actor_email} · {new Date(row.created_at).toLocaleString()}</p><p className="text-muted-foreground mt-1">{row.reason}</p></div>)}</div>{!detail.audits.length && <p className="text-sm text-muted-foreground mt-3">No Phase 6 audit events yet.</p>}<p className="text-xs text-muted-foreground mt-4 flex items-center gap-2"><ShieldCheck size={14} className="text-primary" /> Source reports and listening events are not rewritten by outcome reviews.</p></section>
  </div>;
}

function WeeklyAdherence({ rows }) {
  return <div className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border"><h4 className="font-serif text-xl">Week-wise adherence</h4></div><div className="overflow-x-auto"><table className="w-full min-w-[560px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Week", "Completed", "Missed", "Listening", "Score"].map((head) => <th className="px-4 py-3" key={head}>{head}</th>)}</tr></thead><tbody>{rows.map((row) => <tr key={row.programme_week} className="border-t border-border"><td className="px-4 py-3">Week {row.programme_week}</td><td className="px-4 py-3">{row.completed}/{row.scheduled}</td><td className="px-4 py-3">{row.missed}</td><td className="px-4 py-3">{minutes(row.listening_seconds)}</td><td className="px-4 py-3 text-primary">{row.adherence_percent}%</td></tr>)}</tbody></table></div>{!rows.length && <p className="p-6 text-sm text-muted-foreground">No activated sessions yet.</p>}</div>;
}

function Comparison({ comparison, admin }) {
  return <div className="mt-5"><p className="text-xs text-muted-foreground break-all">Before {comparison.before_report.public_report_id} · After {comparison.after_report.public_report_id}</p><div className="grid grid-cols-3 gap-3 my-4"><Metric label="Improved" value={comparison.improved_count} /><Metric label="Unchanged" value={comparison.unchanged_count} /><Metric label="Deteriorated" value={comparison.deteriorated_count} /></div><div className="overflow-x-auto rounded-xl border border-border"><table className="w-full min-w-[720px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Planet", "Before", "After", "Change", ...(admin ? ["Raw hits"] : [])].map((head) => <th className="px-4 py-3" key={head}>{head}</th>)}</tr></thead><tbody>{comparison.findings.map((row) => <tr key={row.planet} className="border-t border-border"><td className="px-4 py-3">{row.planet_name}</td><td className="px-4 py-3">{title(row.before_classification)}</td><td className="px-4 py-3">{title(row.after_classification)}</td><td className="px-4 py-3"><Badge value={row.change} /></td>{admin && <td className="px-4 py-3 text-xs">{row.before_hits} → {row.after_hits}</td>}</tr>)}</tbody></table></div><p className="text-xs text-muted-foreground mt-3">Classification rules remain 0 = Missing, 1–9 = Weak, 10+ = Normal. These are neutral report classifications, not clinical outcomes.</p></div>;
}
