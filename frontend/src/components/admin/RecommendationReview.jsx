import { useCallback, useEffect, useState } from "react";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { toast } from "sonner";
import { AlertTriangle, CheckCircle2, ClipboardCheck, FileSearch, History, Loader2, RefreshCw, Settings2 } from "lucide-react";

const title = (v) => (v || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
const fmt = (v) => v ? new Date(v).toLocaleString() : "—";
const outcomes = { programme: "Programme", manual_review: "Manual review", no_recommendation: "No recommendation" };

function Badge({ children, good, warn }) {
  return <span className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] uppercase tracking-wider ${good ? "border-primary/30 bg-primary/10 text-primary" : warn ? "border-amber-500/30 bg-amber-500/10 text-amber-500" : "border-border bg-secondary text-muted-foreground"}`}>{children}</span>;
}

export default function RecommendationReview() {
  const [items, setItems] = useState([]);
  const [rules, setRules] = useState([]);
  const [definitions, setDefinitions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [reportId, setReportId] = useState("");
  const [detail, setDetail] = useState(null);
  const [history, setHistory] = useState([]);
  const [review, setReview] = useState({ action: "approve", reason: "", programme_code: "prarambh", explanation: "" });
  const [ruleReason, setRuleReason] = useState("Administrator-approved eligibility configuration");

  const load = useCallback(async () => {
    setLoading(true);
    const results = await Promise.allSettled([
      api.get("/admin/sound-therapy/recommendations"),
      api.get("/admin/sound-therapy/eligibility-rules"),
      api.get("/admin/sound-therapy/programme-definitions"),
    ]);
    if (results[0].status === "fulfilled") setItems(results[0].value.data.items || []);
    if (results[1].status === "fulfilled") setRules(results[1].value.data.items || []);
    if (results[2].status === "fulfilled") setDefinitions(results[2].value.data.items || []);
    const failure = results.find((r) => r.status === "rejected");
    if (failure) toast.error(apiError(failure.reason?.response?.data?.detail));
    setLoading(false);
  }, []);
  useEffect(() => { load(); }, [load]);

  const process = async () => {
    if (!reportId.trim()) return;
    setBusy("process");
    try {
      const { data } = await api.post("/admin/sound-therapy/recommendations/process", { report_id: reportId.trim() });
      toast.success(data.deduplicated ? "Existing recommendation returned without duplication." : `Recommendation ${data.recommendation_id.slice(0, 8)} created.`);
      setReportId("");
      await load();
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const open = async (item) => {
    setBusy(`open-${item.recommendation_id}`);
    try {
      const [d, h] = await Promise.all([
        api.get(`/admin/sound-therapy/recommendations/${item.recommendation_id}`),
        api.get(`/admin/sound-therapy/recommendations/${item.recommendation_id}/history`),
      ]);
      setDetail(d.data);
      setHistory(h.data.items || []);
      setReview({ action: "approve", reason: "", programme_code: d.data.programme_code || "prarambh", explanation: "" });
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const submitReview = async () => {
    setBusy("review");
    try {
      await api.post(`/admin/sound-therapy/recommendations/${detail.recommendation_id}/review`, {
        ...review, programme_code: review.action === "override" ? review.programme_code : null,
        explanation: review.explanation || null,
      });
      toast.success(`Review action recorded: ${title(review.action)}.`);
      setDetail(null);
      await load();
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const reevaluate = async () => {
    setBusy("reevaluate");
    try {
      const { data } = await api.post(`/admin/sound-therapy/recommendations/${detail.recommendation_id}/reevaluate`);
      toast.success(`Revision ${data.revision} created from the unchanged source report.`);
      setDetail(null);
      await load();
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const updateRule = (index, key, value) => setRules((rows) => rows.map((row, i) => i === index ? { ...row, [key]: value } : row));
  const saveRules = async () => {
    setBusy("rules");
    try {
      const payload = rules.map((r) => ({
        rule_key: r.rule_key, min_count: Number(r.min_count), max_count: Number(r.max_count),
        outcome: r.outcome, programme_code: r.outcome === "programme" ? r.programme_code : null,
        review_reason: r.review_reason || null,
      }));
      const { data } = await api.put("/admin/sound-therapy/eligibility-rules", { rules: payload, reason: ruleReason });
      setRules(data.items || []);
      toast.success("New eligibility ruleset version saved and audited. Existing recommendations retain their rule snapshots.");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  return <div className="space-y-5" data-testid="recommendation-review">
    <div className="rounded-2xl border border-border bg-card p-5 flex flex-wrap items-start gap-3">
      <FileSearch className="text-primary mt-1" size={20} />
      <div className="flex-1 min-w-64"><h3 className="font-serif text-2xl">Recommendation Review</h3><p className="text-sm text-muted-foreground mt-1">Deterministic processing of authenticated Planetary reports and approved registry mappings. No playlist, checkout, activation, notification, or streaming action is available.</p></div>
      <Button variant="outline" className="rounded-full" onClick={load}><RefreshCw size={14} /> Refresh</Button>
    </div>
    <Tabs defaultValue="recommendations">
      <TabsList className="bg-secondary rounded-full p-1"><TabsTrigger value="recommendations" className="rounded-full">Recommendations</TabsTrigger><TabsTrigger value="rules" className="rounded-full">Eligibility rules</TabsTrigger></TabsList>
      <TabsContent value="recommendations" className="pt-5 space-y-5">
        <div className="rounded-2xl border border-border bg-card p-5">
          <Label htmlFor="source-report-id">Authenticated Planetary report ID</Label>
          <div className="flex flex-col sm:flex-row gap-3 mt-2"><Input id="source-report-id" value={reportId} onChange={(e) => setReportId(e.target.value)} placeholder="MongoDB report ID — never a sample or public preview" className="bg-secondary border-border" /><Button onClick={process} disabled={!reportId.trim() || busy === "process"} className="rounded-full shrink-0">{busy === "process" ? <Loader2 className="animate-spin" size={15} /> : <ClipboardCheck size={15} />} Process report</Button></div>
        </div>
        <RecommendationTable items={items} loading={loading} busy={busy} onOpen={open} />
      </TabsContent>
      <TabsContent value="rules" className="pt-5"><RulesEditor rules={rules} reason={ruleReason} setReason={setRuleReason} update={updateRule} save={saveRules} busy={busy} /></TabsContent>
    </Tabs>
    <ReviewDialog detail={detail} history={history} review={review} setReview={setReview} busy={busy} onClose={() => setDetail(null)} onSubmit={submitReview} onReevaluate={reevaluate} />
  </div>;
}

function RecommendationTable({ items, loading, busy, onOpen }) {
  if (loading) return <div className="py-16 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div>;
  if (!items.length) return <div className="rounded-2xl border border-dashed border-border p-12 text-center text-muted-foreground">No genuine report recommendations yet. Static samples and public previews are never listed.</div>;
  return <div className="overflow-x-auto rounded-2xl border border-border"><table className="w-full min-w-[1080px] text-sm" data-testid="recommendation-table">
    <thead className="bg-secondary text-left text-xs uppercase text-muted-foreground"><tr>{["Customer / report", "Findings", "Programme", "Rule", "Asset validation", "Review", "Action"].map((h) => <th key={h} className="px-4 py-3 font-medium">{h}</th>)}</tr></thead>
    <tbody>{items.map((item) => <tr key={item.recommendation_id} className="border-t border-border" data-testid={`recommendation-${item.recommendation_id}`}>
      <td className="px-4 py-4"><p className="font-medium">{item.customer_name}</p><p className="text-xs text-muted-foreground mt-1">{item.customer_id}</p><p className="text-xs text-muted-foreground mt-1">{item.public_report_id} · Revision {item.revision}</p></td>
      <td className="px-4 py-4"><span className="font-serif text-2xl text-primary">{item.qualifying_count}</span><p className="text-xs text-muted-foreground mt-1">{item.qualifying_planets?.map(title).join(", ") || "None"}</p></td>
      <td className="px-4 py-4">{item.programme_code ? title(item.programme_code) : "None"}<p className="text-xs text-muted-foreground mt-1">{item.programme?.duration_days ? `${item.programme.duration_days} days` : "No automatic programme"}</p></td>
      <td className="px-4 py-4"><p>{item.rule?.rule_key}</p><p className="text-xs text-muted-foreground mt-1">Ruleset v{item.rule?.version}</p></td>
      <td className="px-4 py-4"><Badge good={item.validation_status === "complete"} warn={item.validation_status === "incomplete"}>{title(item.validation_status)}</Badge><p className="text-xs text-muted-foreground mt-2">{item.matched_count || 0}/{item.requirement_count || 0} requirements · {item.missing_mappings?.length || 0} issues</p></td>
      <td className="px-4 py-4"><Badge good={item.review_status === "approved"} warn={item.review_status !== "approved"}>{title(item.review_status)}</Badge><p className="text-xs text-muted-foreground mt-2">{title(item.status)}</p></td>
      <td className="px-4 py-4"><Button size="sm" variant="outline" className="rounded-full" onClick={() => onOpen(item)} disabled={busy === `open-${item.recommendation_id}`}>{busy === `open-${item.recommendation_id}` ? <Loader2 size={13} className="animate-spin" /> : null} Review</Button></td>
    </tr>)}</tbody>
  </table></div>;
}

function RulesEditor({ rules, reason, setReason, update, save, busy }) {
  return <div className="rounded-2xl border border-border bg-card overflow-hidden">
    <div className="p-5 border-b border-border"><h3 className="font-serif text-xl flex items-center gap-2"><Settings2 size={17} className="text-primary" /> Administrator-configurable eligibility</h3><p className="text-xs text-muted-foreground mt-2">Rules must cover every count from 0–9 exactly once. Overlaps and gaps are rejected. Saving creates a new audited ruleset version; historical recommendations remain unchanged.</p></div>
    <div className="overflow-x-auto"><table className="w-full min-w-[720px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Rule", "Minimum", "Maximum", "Outcome", "Programme"].map((h) => <th className="px-4 py-3" key={h}>{h}</th>)}</tr></thead><tbody>{rules.map((rule, index) => <tr key={rule.rule_key} className="border-t border-border"><td className="px-4 py-3 font-mono text-xs">{rule.rule_key}</td><td className="px-4 py-3"><Input type="number" min="0" max="9" value={rule.min_count} onChange={(e) => update(index, "min_count", e.target.value)} className="bg-secondary w-24" /></td><td className="px-4 py-3"><Input type="number" min="0" max="9" value={rule.max_count} onChange={(e) => update(index, "max_count", e.target.value)} className="bg-secondary w-24" /></td><td className="px-4 py-3"><select value={rule.outcome} onChange={(e) => update(index, "outcome", e.target.value)} className="h-10 rounded-md border border-border bg-secondary px-3"><option value="programme">Programme</option><option value="manual_review">Manual review</option><option value="no_recommendation">No recommendation</option></select></td><td className="px-4 py-3"><select value={rule.programme_code || ""} onChange={(e) => update(index, "programme_code", e.target.value || null)} disabled={rule.outcome !== "programme"} className="h-10 rounded-md border border-border bg-secondary px-3 disabled:opacity-50"><option value="">None</option><option value="prarambh">Prarambh</option><option value="shakti">Shakti</option><option value="siddhi">Siddhi</option></select></td></tr>)}</tbody></table></div>
    <div className="p-5 border-t border-border"><Label htmlFor="rule-reason">Configuration audit reason</Label><Textarea id="rule-reason" value={reason} onChange={(e) => setReason(e.target.value)} className="bg-secondary border-border mt-2" /><Button className="rounded-full mt-3" onClick={save} disabled={!rules.length || busy === "rules"}>{busy === "rules" && <Loader2 size={14} className="animate-spin" />} Save new audited ruleset</Button></div>
  </div>;
}

function ReviewDialog({ detail, history, review, setReview, busy, onClose, onSubmit, onReevaluate }) {
  const matched = detail?.asset_mappings?.filter((r) => r.status === "matched") || [];
  return <Dialog open={Boolean(detail)} onOpenChange={onClose}><DialogContent className="bg-card border-border max-w-4xl max-h-[92vh] overflow-y-auto" data-testid="recommendation-review-dialog">
    <DialogHeader><DialogTitle className="font-serif text-2xl">Explainable recommendation review</DialogTitle><DialogDescription>{detail?.public_report_id} · {detail?.customer_name} · Revision {detail?.revision}</DialogDescription></DialogHeader>
    {detail && <div className="space-y-5">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3"><Info label="Qualifying" value={detail.qualifying_count} /><Info label="Candidate" value={title(detail.programme_code) || "None"} /><Info label="Rule" value={detail.rule?.rule_key} /><Info label="Validation" value={title(detail.validation_status)} /></div>
      <div className="rounded-xl border border-border p-4"><p className="text-xs uppercase tracking-wider text-primary mb-2">Deterministic explanation</p><p className="text-sm text-muted-foreground leading-relaxed">{detail.explanation}</p><p className="text-xs text-muted-foreground mt-3">Source report SHA-256: {detail.source_report_hash}</p></div>
      <div className="overflow-x-auto rounded-xl border border-border"><table className="w-full min-w-[520px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr><th className="px-3 py-2">Planet</th><th className="px-3 py-2">Raw hits</th><th className="px-3 py-2">Classification</th><th className="px-3 py-2">Qualifies</th></tr></thead><tbody>{detail.findings?.map((f) => <tr key={f.planet} className="border-t border-border"><td className="px-3 py-2">{f.planet_name}</td><td className="px-3 py-2 font-mono">{f.hits}</td><td className="px-3 py-2">{title(f.classification)}</td><td className="px-3 py-2">{f.qualifying ? "Yes" : "No"}</td></tr>)}</tbody></table></div>
      <div className="grid md:grid-cols-2 gap-4"><div className="rounded-xl border border-border p-4"><h4 className="font-medium mb-3">Matched approved assets</h4>{matched.length ? <ul className="space-y-2 text-xs text-muted-foreground">{matched.map((r) => <li key={r.record_id} className="flex items-start gap-2"><CheckCircle2 size={13} className="text-primary mt-0.5 shrink-0" />{r.asset?.filename} · v{r.asset?.version}<br />{r.description}</li>)}</ul> : <p className="text-xs text-muted-foreground">No matched assets.</p>}</div><div className="rounded-xl border border-border p-4"><h4 className="font-medium mb-3">Missing / blocked requirements</h4>{detail.missing_mappings?.length ? <ul className="space-y-2 text-xs text-muted-foreground">{detail.missing_mappings.map((r, i) => <li key={`${r.requirement_key}-${i}`} className="flex items-start gap-2"><AlertTriangle size={13} className="text-amber-500 mt-0.5 shrink-0" />{r.description} · {title(r.status)}</li>)}</ul> : <p className="text-xs text-muted-foreground">No outstanding requirement issues.</p>}</div></div>
      <div className="rounded-xl border border-border p-4 space-y-3"><h4 className="font-medium">Administrator decision</h4><div className="grid sm:grid-cols-2 gap-3"><div><Label>Action</Label><select value={review.action} onChange={(e) => setReview({ ...review, action: e.target.value })} className="h-10 w-full rounded-md border border-border bg-secondary px-3 mt-1"><option value="approve">Approve</option><option value="reject">Reject</option><option value="request_correction">Request correction</option><option value="override">Manual override</option></select></div>{review.action === "override" && <div><Label>Override programme</Label><select value={review.programme_code} onChange={(e) => setReview({ ...review, programme_code: e.target.value })} className="h-10 w-full rounded-md border border-border bg-secondary px-3 mt-1"><option value="prarambh">Prarambh</option><option value="shakti">Shakti</option><option value="siddhi">Siddhi</option></select></div>}</div><div><Label>Reason {review.action !== "approve" && "· required"}</Label><Textarea value={review.reason} onChange={(e) => setReview({ ...review, reason: e.target.value })} className="bg-secondary border-border mt-1" /></div>{review.action === "override" && <div><Label>Optional explanation</Label><Textarea value={review.explanation} onChange={(e) => setReview({ ...review, explanation: e.target.value })} className="bg-secondary border-border mt-1" /></div>}<p className="text-xs text-muted-foreground">Approval requires complete asset validation. Overrides require re-evaluation and cannot activate a programme.</p></div>
      <div className="rounded-xl border border-border p-4"><h4 className="font-medium flex items-center gap-2 mb-3"><History size={15} /> Review history</h4>{history.length ? history.map((h) => <p key={h.review_id} className="text-xs text-muted-foreground py-1">{fmt(h.created_at)} · {title(h.action)} · {h.actor_email} · {h.reason || "Approved"}</p>) : <p className="text-xs text-muted-foreground">No review decisions yet.</p>}</div>
    </div>}
    <DialogFooter><Button variant="outline" onClick={onReevaluate} disabled={busy === "reevaluate"}>{busy === "reevaluate" ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />} Re-evaluate</Button><Button variant="outline" onClick={onClose}>Close</Button><Button onClick={onSubmit} disabled={busy === "review"}>{busy === "review" && <Loader2 size={14} className="animate-spin" />} Record decision</Button></DialogFooter>
  </DialogContent></Dialog>;
}

function Info({ label, value }) {
  return <div className="rounded-xl border border-border bg-secondary/50 p-3"><p className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</p><p className="text-sm font-medium mt-1 break-words">{value}</p></div>;
}
