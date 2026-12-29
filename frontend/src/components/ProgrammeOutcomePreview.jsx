import { useCallback, useEffect, useState } from "react";
import { CheckCircle2, FileText, GitCompareArrows, History, Loader2, Printer, RotateCcw } from "lucide-react";
import { toast } from "sonner";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

const title = (value) => (value || "").replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());

function Status({ value }) {
  const warning = value?.includes("incomplete") || value === "consent_declined";
  return <span className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] uppercase tracking-wider ${warning ? "border-amber-500/30 text-amber-500" : "border-primary/30 text-primary"}`}>{title(value)}</span>;
}

function Metric({ label, value }) {
  return <div className="rounded-lg border border-border bg-background/30 p-3"><p className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</p><p className="font-serif text-xl text-primary mt-1 break-words">{value ?? 0}</p></div>;
}

export default function ProgrammeOutcomePreview({ programmeId, activityKey, onSelect }) {
  const [detail, setDetail] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [followUp, setFollowUp] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [current, rows] = await Promise.all([
        api.get(`/sound-therapy/outcomes/${programmeId}`),
        api.get("/sound-therapy/outcomes"),
      ]);
      setDetail(current.data);
      setHistory(rows.data.items || []);
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
    } finally {
      setLoading(false);
    }
  }, [programmeId]);

  useEffect(() => { load(); }, [load, activityKey]);

  const linkReport = async () => {
    setBusy("comparison");
    try {
      const { data } = await api.post(`/sound-therapy/outcomes/${programmeId}/follow-up`, { report_id: followUp });
      setDetail(data);
      setFollowUp("");
      toast.success(data.deduplicated ? "This follow-up report was already linked." : "Your newer Planetary report was linked without changing historical reports.");
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
    } finally {
      setBusy("");
    }
  };

  const consent = async (decision) => {
    setBusy(decision);
    try {
      const { data } = await api.post(`/sound-therapy/outcomes/${programmeId}/renewal/consent`, { decision });
      setDetail(data);
      toast.success(decision === "accept" ? "Consent recorded. No programme has been activated or charged." : "Your decision not to continue has been recorded.");
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
    } finally {
      setBusy("");
    }
  };

  if (loading) return <div className="py-8 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div>;
  if (!detail) return null;
  const analytics = detail.analytics;
  const report = detail.outcome_report;
  return <section className="border-t border-border pt-7 mt-7 space-y-6" data-testid="customer-programme-outcome">
    <div className="flex flex-wrap justify-between items-start gap-3"><div><p className="text-xs uppercase tracking-[0.18em] text-primary mb-2">Programme Outcome & History</p><h4 className="font-serif text-2xl">Completion, adherence & final programme report</h4><p className="text-sm text-muted-foreground mt-2 max-w-2xl">Closure uses valid scheduled-listening evidence. Elapsed days, Play clicks, and repeated playback do not create false completion.</p></div><Button variant="outline" className="rounded-full" onClick={() => window.print()}><Printer size={14} /> Print / save report</Button></div>

    <div className="rounded-2xl border border-primary/25 bg-primary/5 p-5"><div className="flex flex-wrap justify-between gap-3"><div><Status value={detail.completion_status} /><h4 className="font-serif text-3xl text-primary mt-3">{report.programme_name}</h4><p className="text-sm text-muted-foreground mt-1">{report.start_date || "Not started"} → {report.end_date || "No end date"} · {report.programme_duration_days} days</p></div><div className="text-right"><p className="font-serif text-4xl text-primary">{report.listening_adherence_percent}%</p><p className="text-xs text-muted-foreground">Listening adherence</p></div></div><div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-5"><Metric label="Scheduled" value={report.sessions_scheduled} /><Metric label="Completed" value={report.sessions_completed} /><Metric label="Missed" value={report.missed_sessions} /><Metric label="Listening minutes" value={analytics.listening_minutes} /></div></div>

    <div className="grid lg:grid-cols-2 gap-4"><section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-medium flex items-center gap-2"><FileText size={17} className="text-primary" /> Final programme report</h4><ul className="list-disc pl-5 text-sm space-y-2 mt-4">{report.neutral_observations.map((text) => <li key={text}>{text}</li>)}</ul><p className="text-sm text-primary mt-4">{report.next_step_recommendation}</p><p className="text-xs text-muted-foreground mt-3">Report generated {new Date(report.generated_at).toLocaleString()}. Neutral observations only; no clinical improvement or disease-prevention claim.</p></section><section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-medium">Additional listening indicators</h4><div className="grid grid-cols-3 gap-3 mt-4"><Metric label="Interrupted" value={analytics.interrupted_sessions} /><Metric label="Replayed" value={analytics.replayed_sessions} /><Metric label="Pending" value={analytics.pending_sessions} /></div><p className="text-xs text-muted-foreground mt-4">Actual listening is recorded separately from scheduled completion. Replays remain visible without becoming extra completed sessions.</p></section></div>

    <section className="rounded-2xl border border-border bg-card p-5"><h4 className="font-medium flex items-center gap-2"><GitCompareArrows size={17} className="text-primary" /> Before-and-after classification comparison</h4><div className="grid md:grid-cols-[1fr_auto] gap-3 items-end mt-4"><div><Label htmlFor="customer-follow-up-report">New authenticated Planetary report ID</Label><Input id="customer-follow-up-report" value={followUp} onChange={(event) => setFollowUp(event.target.value)} placeholder="24-character report ID" className="bg-secondary mt-1 font-mono text-xs" /><p className="text-xs text-muted-foreground mt-2">Create the new report through the existing JVSCAN flow, then link its ID here. Original reports are never modified.</p></div><Button className="rounded-full" onClick={linkReport} disabled={busy === "comparison" || !/^[a-f0-9]{24}$/i.test(followUp)}>Link follow-up report</Button></div>{detail.comparison ? <div className="mt-5"><div className="grid grid-cols-3 gap-3 mb-4"><Metric label="Improved" value={detail.comparison.improved_count} /><Metric label="Unchanged" value={detail.comparison.unchanged_count} /><Metric label="Deteriorated" value={detail.comparison.deteriorated_count} /></div><div className="overflow-x-auto rounded-xl border border-border"><table className="w-full min-w-[600px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Planet", "Before", "After", "Classification change"].map((head) => <th className="px-4 py-3" key={head}>{head}</th>)}</tr></thead><tbody>{detail.comparison.findings.map((row) => <tr key={row.planet} className="border-t border-border"><td className="px-4 py-3">{row.planet_name}</td><td className="px-4 py-3">{title(row.before_classification)}</td><td className="px-4 py-3">{title(row.after_classification)}</td><td className="px-4 py-3"><Status value={row.change} /></td></tr>)}</tbody></table></div><p className="text-xs text-muted-foreground mt-3">Existing raw-hit rules: 0 = Missing, 1–9 = Weak, 10+ = Normal. Classification changes are not clinical assessments.</p></div> : <p className="text-sm text-muted-foreground mt-4">No newer follow-up report is linked. The final report remains valid without a comparison.</p>}</section>

    {detail.renewal && <section className="rounded-2xl border border-primary/30 bg-primary/5 p-5" data-testid="customer-renewal"><h4 className="font-medium flex items-center gap-2"><RotateCcw size={17} className="text-primary" /> Approved next-step option</h4><div className="flex flex-wrap items-center gap-3 mt-3"><Status value={detail.renewal.status} /><p className="text-sm">{detail.renewal.programme?.name || "Administrator-reviewed next step"} · {detail.renewal.programme?.duration_days || "—"} days</p></div><p className="text-sm text-muted-foreground mt-3">Administrator review is complete. Your explicit consent is required; no new programme is automatically prescribed, activated, or charged.</p>{detail.renewal.status === "approved_pending_consent" && <div className="flex flex-wrap gap-3 mt-4"><Button className="rounded-full" onClick={() => consent("accept")} disabled={Boolean(busy)}><CheckCircle2 size={14} /> Accept next-step option</Button><Button variant="outline" className="rounded-full" onClick={() => consent("decline")} disabled={Boolean(busy)}>Decline</Button></div>}{detail.renewal.status === "approved_consented" && <p className="text-sm text-primary mt-4">Consent recorded. An administrator must still complete any separate programme process; activation remains disabled here.</p>}</section>}

    <section className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border"><h4 className="font-medium flex items-center gap-2"><History size={17} className="text-primary" /> Historical programme records</h4></div><div className="overflow-x-auto"><table className="w-full min-w-[760px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Programme", "Dates", "Completion", "Adherence", "Sessions", "Action"].map((head) => <th className="px-4 py-3" key={head}>{head}</th>)}</tr></thead><tbody>{history.map((row) => <tr key={row.programme_id} className="border-t border-border"><td className="px-4 py-3">{row.programme.name}</td><td className="px-4 py-3 text-xs">{row.start_date || "Not activated"}<br /><span className="text-muted-foreground">{row.end_date || "—"}</span></td><td className="px-4 py-3"><Status value={row.completion_status} /></td><td className="px-4 py-3 text-primary">{row.adherence_score}%</td><td className="px-4 py-3">{row.completed_sessions}/{row.scheduled_sessions}</td><td className="px-4 py-3">{row.programme_id === programmeId ? <span className="text-xs text-muted-foreground">Current record</span> : <Button size="sm" variant="ghost" onClick={() => onSelect(row.programme_id)}>View record</Button>}</td></tr>)}</tbody></table></div></section>
  </section>;
}
