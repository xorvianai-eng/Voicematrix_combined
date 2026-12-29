import { useCallback, useEffect, useMemo, useState } from "react";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "sonner";
import { AlertTriangle, CheckCircle2, Clock3, FileAudio, History, ListMusic, Loader2, Plus, RefreshCw, Settings2, ShieldCheck, Trash2 } from "lucide-react";

const title = (value) => (value || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
const duration = (seconds) => {
  if (seconds === null || seconds === undefined) return "—";
  const total = Math.round(seconds);
  return `${Math.floor(total / 60)}m ${total % 60}s`;
};
const CATEGORIES = ["planetary_sound", "core_session", "beej_mantra", "gayatri_mantra", "diet_plan", "bach_flower", "aroma_oil", "crystal", "rudraksha", "nakshatra_deity", "guided_instructions", "other"];
const PROGRAMME_DAYS = { prarambh: 30, shakti: 60, siddhi: 90 };

function Badge({ children, good, warn }) {
  return <span className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] uppercase tracking-wider ${good ? "border-primary/30 bg-primary/10 text-primary" : warn ? "border-amber-500/30 bg-amber-500/10 text-amber-500" : "border-border bg-secondary text-muted-foreground"}`}>{children}</span>;
}

function Metric({ label, value }) {
  return <div className="rounded-xl border border-border bg-secondary/40 p-4"><p className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</p><p className="font-serif text-2xl text-primary mt-1 break-words">{value ?? "—"}</p></div>;
}

export default function PersonalisedProgrammeStudio() {
  const [options, setOptions] = useState([]);
  const [customer, setCustomer] = useState("");
  const [recommendation, setRecommendation] = useState("");
  const [programmes, setProgrammes] = useState([]);
  const [detail, setDetail] = useState(null);
  const [history, setHistory] = useState({ generations: [], audits: [] });
  const [rules, setRules] = useState([]);
  const [ruleProgramme, setRuleProgramme] = useState("prarambh");
  const [ruleReason, setRuleReason] = useState("Administrator-approved listening configuration");
  const [review, setReview] = useState({ action: "approve", reason: "" });
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [scheduleDay, setScheduleDay] = useState("all");
  const [preview, setPreview] = useState(false);

  const loadOptions = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/admin/sound-therapy/programme-studio/options");
      const rows = data.items || [];
      setOptions(rows);
      if (rows.length) {
        const current = rows[0];
        setCustomer(current.customer_id);
        setRecommendation(current.recommendation_id);
      } else {
        setCustomer(""); setRecommendation(""); setDetail(null); setProgrammes([]);
      }
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { loadOptions(); }, [loadOptions]);

  const customers = useMemo(() => {
    const map = new Map();
    options.forEach((row) => map.set(row.customer_id, row.customer_name));
    return [...map.entries()];
  }, [options]);
  const customerOptions = options.filter((row) => row.customer_id === customer);
  const selected = options.find((row) => row.recommendation_id === recommendation) || null;

  const open = useCallback(async (programmeId) => {
    if (!programmeId) { setDetail(null); return; }
    setBusy("open");
    try {
      const [d, h] = await Promise.all([
        api.get(`/admin/sound-therapy/programmes/${programmeId}`),
        api.get(`/admin/sound-therapy/programmes/${programmeId}/history`),
      ]);
      setDetail(d.data); setHistory(h.data); setScheduleDay("all"); setPreview(false);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  }, []);

  const loadRules = useCallback(async (programmeCode) => {
    try {
      const { data } = await api.get("/admin/sound-therapy/listening-rules", { params: { programme_code: programmeCode } });
      setRules(data.items || []);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
  }, []);

  useEffect(() => {
    if (!selected) return;
    setRuleProgramme(selected.programme_code);
    loadRules(selected.programme_code);
    api.get("/admin/sound-therapy/programmes", { params: { recommendation_id: selected.recommendation_id } })
      .then(({ data }) => {
        const rows = data.items || [];
        setProgrammes(rows);
        if (rows.length) open(rows[0].programme_id);
        else setDetail(null);
      })
      .catch((e) => toast.error(apiError(e.response?.data?.detail)));
  }, [selected, loadRules, open]);

  const assemble = async () => {
    if (!recommendation) return;
    setBusy("assemble");
    try {
      const { data } = await api.post("/admin/sound-therapy/programmes/assemble", { recommendation_id: recommendation });
      setDetail(data);
      toast.success(data.deduplicated ? "Existing personalised programme returned without duplication." : `Programme revision ${data.revision} assembled.`);
      const list = await api.get("/admin/sound-therapy/programmes", { params: { recommendation_id: recommendation } });
      setProgrammes(list.data.items || []);
      const h = await api.get(`/admin/sound-therapy/programmes/${data.programme_id}/history`);
      setHistory(h.data);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const regenerate = async () => {
    setBusy("regenerate");
    try {
      const { data } = await api.post(`/admin/sound-therapy/programmes/${detail.programme_id}/regenerate`);
      setDetail(data); setPreview(false);
      toast.success(`Programme revision ${data.revision} created from the same approved source.`);
      const list = await api.get("/admin/sound-therapy/programmes", { params: { recommendation_id: recommendation } });
      setProgrammes(list.data.items || []);
      const h = await api.get(`/admin/sound-therapy/programmes/${data.programme_id}/history`);
      setHistory(h.data);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const submitReview = async () => {
    setBusy("review");
    try {
      const { data } = await api.post(`/admin/sound-therapy/programmes/${detail.programme_id}/review`, review);
      setDetail(data);
      toast.success(`Programme review recorded: ${title(review.action)}.`);
      const list = await api.get("/admin/sound-therapy/programmes", { params: { recommendation_id: recommendation } });
      setProgrammes(list.data.items || []);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const updateRule = (index, key, value) => setRules((rows) => rows.map((row, i) => i === index ? { ...row, [key]: value } : row));
  const addRule = () => setRules((rows) => [...rows, {
    category: "planetary_sound", session_number: null, start_day: 1,
    end_day: PROGRAMME_DAYS[ruleProgramme], repeat_every_days: "",
    listening_period: "", instructions: "",
  }]);
  const saveRules = async () => {
    setBusy("rules");
    try {
      const payload = rules.map((rule) => ({
        ...rule,
        session_number: rule.category === "core_session" ? Number(rule.session_number) : null,
        start_day: Number(rule.start_day), end_day: Number(rule.end_day),
        repeat_every_days: Number(rule.repeat_every_days),
      }));
      const { data } = await api.put("/admin/sound-therapy/listening-rules", {
        programme_code: ruleProgramme, rules: payload, reason: ruleReason,
      });
      setRules(data.items || []);
      toast.success("New listening ruleset saved and audited. Existing programme revisions remain pinned.");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  if (loading) return <div className="py-16 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div>;
  return <div className="space-y-5" data-testid="personalised-programme-studio">
    <div className="rounded-2xl border border-border bg-card p-5 flex flex-wrap items-start gap-3">
      <ListMusic className="text-primary mt-1" size={22} />
      <div className="flex-1 min-w-64"><h3 className="font-serif text-2xl">Personalised Programme Studio</h3><p className="text-sm text-muted-foreground mt-1">Assemble approved Phase 3 recommendations into ordered playlists and administrator-configured listening schedules. Playback, activation, payments, notifications, and public sharing remain disabled.</p></div>
      <Button variant="outline" className="rounded-full" onClick={loadOptions}><RefreshCw size={14} /> Refresh</Button>
    </div>
    <div className="rounded-2xl border border-border bg-card p-5 grid md:grid-cols-[1fr_1fr_auto] gap-3 items-end">
      <div><Label htmlFor="studio-customer">Customer</Label><select id="studio-customer" value={customer} onChange={(e) => { const id = e.target.value; setCustomer(id); setRecommendation(options.find((row) => row.customer_id === id)?.recommendation_id || ""); }} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3 text-sm"><option value="">Select customer</option>{customers.map(([id, name]) => <option key={id} value={id}>{name}</option>)}</select></div>
      <div><Label htmlFor="studio-recommendation">Approved recommendation / source report</Label><select id="studio-recommendation" value={recommendation} onChange={(e) => setRecommendation(e.target.value)} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3 text-sm"><option value="">Select recommendation</option>{customerOptions.map((row) => <option key={row.recommendation_id} value={row.recommendation_id}>{row.public_report_id} · {title(row.programme_code)} · Phase 3 revision {row.recommendation_revision}</option>)}</select></div>
      <Button className="rounded-full" disabled={!recommendation || busy === "assemble"} onClick={assemble}>{busy === "assemble" ? <Loader2 size={15} className="animate-spin" /> : <ListMusic size={15} />} Generate playlist</Button>
    </div>
    {!selected && <div className="rounded-2xl border border-dashed border-border p-10 text-center text-muted-foreground">No approved Phase 3 recommendation is available for assembly.</div>}
    {selected && <Tabs defaultValue="playlist">
      <TabsList className="bg-secondary rounded-full p-1 flex-wrap h-auto"><TabsTrigger value="playlist" className="rounded-full">Playlist assembly</TabsTrigger><TabsTrigger value="rules" className="rounded-full">Listening rules</TabsTrigger><TabsTrigger value="history" className="rounded-full">Generation & audit history</TabsTrigger></TabsList>
      <TabsContent value="playlist" className="pt-5 space-y-5">
        <SourcePanel selected={selected} programmes={programmes} detail={detail} open={open} busy={busy} />
        {detail && <ProgrammeDetail detail={detail} scheduleDay={scheduleDay} setScheduleDay={setScheduleDay} preview={preview} setPreview={setPreview} review={review} setReview={setReview} busy={busy} regenerate={regenerate} submitReview={submitReview} />}
      </TabsContent>
      <TabsContent value="rules" className="pt-5"><RulesEditor programme={ruleProgramme} setProgramme={(code) => { setRuleProgramme(code); loadRules(code); }} rules={rules} update={updateRule} add={addRule} remove={(index) => setRules((rows) => rows.filter((_, i) => i !== index))} reason={ruleReason} setReason={setRuleReason} save={saveRules} busy={busy} /></TabsContent>
      <TabsContent value="history" className="pt-5"><HistoryPanel history={history} /></TabsContent>
    </Tabs>}
  </div>;
}

function SourcePanel({ selected, programmes, detail, open, busy }) {
  return <div className="grid lg:grid-cols-3 gap-4">
    <div className="lg:col-span-2 rounded-2xl border border-border bg-card p-5"><p className="text-xs uppercase tracking-wider text-primary">Authenticated source</p><h4 className="font-serif text-xl mt-2">{selected.public_report_id} · {selected.programme.name}</h4><div className="grid sm:grid-cols-2 gap-3 mt-4 text-sm"><div><p className="text-muted-foreground">Customer</p><p className="break-all">{selected.customer_name} · {selected.customer_id}</p></div><div><p className="text-muted-foreground">MongoDB source report</p><p className="font-mono text-xs break-all">{selected.source_report_id}</p></div></div><p className="text-xs text-muted-foreground mt-3 break-all">Source SHA-256: {selected.source_report_hash}</p><div className="flex flex-wrap gap-2 mt-4">{selected.qualifying_planets.map((planet) => <Badge key={planet}>{planet}</Badge>)}</div></div>
    <div className="rounded-2xl border border-border bg-card p-5"><Label htmlFor="programme-revision">Assembled programme revision</Label><select id="programme-revision" value={detail?.programme_id || ""} onChange={(e) => open(e.target.value)} disabled={!programmes.length || busy === "open"} className="h-10 w-full mt-2 rounded-md border border-border bg-secondary px-3 text-sm"><option value="">Not assembled</option>{programmes.map((row) => <option key={row.programme_id} value={row.programme_id}>Revision {row.revision} · {title(row.status)}</option>)}</select><p className="text-xs text-muted-foreground mt-3">Generation is idempotent. Regeneration creates a new revision and preserves prior asset-version evidence.</p></div>
  </div>;
}

function ProgrammeDetail({ detail, scheduleDay, setScheduleDay, preview, setPreview, review, setReview, busy, regenerate, submitReview }) {
  const days = [...new Set(detail.schedule.map((row) => row.day))].sort((a, b) => a - b);
  const schedule = scheduleDay === "all" ? detail.schedule : detail.schedule.filter((row) => row.day === Number(scheduleDay));
  const approved = detail.status === "approved" && detail.review_status === "approved";
  return <>
    <div className="rounded-2xl border border-border bg-card p-5" data-testid="assembled-programme-detail">
      <div className="flex flex-wrap justify-between items-start gap-3"><div><Badge good={approved} warn={!approved}>{title(detail.status)}</Badge><h4 className="font-serif text-3xl text-primary mt-3">{detail.programme.name}</h4><p className="text-sm text-muted-foreground">{detail.programme.positioning} · Revision {detail.revision}</p></div><div className="flex flex-wrap gap-2"><Button variant="outline" className="rounded-full" onClick={() => setPreview(!preview)}>{preview ? "Hide" : "Preview"} customer view</Button><Button variant="outline" className="rounded-full" onClick={regenerate} disabled={busy === "regenerate" || detail.status === "superseded"}>{busy === "regenerate" ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />} Regenerate</Button></div></div>
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-3 mt-5"><Metric label="Programme days" value={detail.programme.duration_days} /><Metric label="Audio tracks" value={detail.track_count} /><Metric label="Total audio" value={duration(detail.total_audio_seconds)} /><Metric label="Schedule entries" value={detail.schedule.length} /><Metric label="Listening ruleset" value={detail.listening_ruleset ? `v${detail.listening_ruleset.version}` : "Not configured"} /></div>
      <div className="mt-4 rounded-xl border border-border bg-secondary/30 p-4 text-xs text-muted-foreground flex gap-2"><ShieldCheck size={16} className="text-primary shrink-0" /><p className="break-all">Source report {detail.source_report.public_report_id}, SHA-256 {detail.source_report.sha256}. Asset versions are pinned per track. Customer playback and activation are disabled.</p></div>
    </div>
    {detail.validation_results.length > 0 && <div className="rounded-2xl border border-amber-500/30 bg-amber-500/5 p-5" data-testid="assembly-warnings"><h4 className="font-medium text-amber-500 flex items-center gap-2"><AlertTriangle size={17} /> Missing or blocked programme requirements</h4><div className="grid md:grid-cols-2 gap-3 mt-4">{detail.validation_results.map((issue) => <div key={issue.validation_id} className="rounded-xl border border-amber-500/20 p-3"><Badge warn>{title(issue.status)}</Badge><p className="text-sm mt-2">{issue.message}</p><p className="text-xs font-mono text-muted-foreground mt-2 break-all">{issue.requirement_key}{issue.asset_id ? ` · ${issue.asset_id}` : ""}</p></div>)}</div></div>}
    {preview && <div className="rounded-2xl border border-primary/30 bg-primary/5 p-5" data-testid="admin-customer-programme-preview"><p className="text-xs uppercase tracking-[0.18em] text-primary">Customer programme preview</p><h4 className="font-serif text-2xl mt-2">{detail.programme.name} · {detail.track_count} tracks</h4><p className="text-sm text-muted-foreground mt-2">{approved ? "Approved playlist, sequence, and listening schedule are visible to this customer." : "Before approval, the customer sees only that the programme is being prepared; none of these assets or schedules are exposed."}</p></div>}
    <div className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border"><h4 className="font-serif text-xl flex items-center gap-2"><FileAudio size={18} className="text-primary" /> Ordered personalised audio collection</h4></div><div className="overflow-x-auto"><table className="w-full min-w-[980px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Sequence", "Audio title", "Asset / version", "Association", "Duration", "Listening period"].map((h) => <th key={h} className="px-4 py-3 font-medium">{h}</th>)}</tr></thead><tbody>{detail.items.map((item) => <tr key={item.item_id} className="border-t border-border align-top"><td className="px-4 py-4 font-serif text-xl text-primary">{item.sequence}</td><td className="px-4 py-4"><p>{item.audio_title}</p><p className="text-xs text-muted-foreground mt-1 uppercase">{item.file_format}</p></td><td className="px-4 py-4 font-mono text-xs break-all">{item.asset_id}<br />v{item.asset_version}</td><td className="px-4 py-4">{title(item.category)}<p className="text-xs text-muted-foreground mt-1">{item.planet ? title(item.planet) : item.session_number ? `Session ${item.session_number}` : item.nakshatra ? title(item.nakshatra) : "Programme collection"}</p></td><td className="px-4 py-4">{duration(item.duration_seconds)}</td><td className="px-4 py-4 text-xs text-muted-foreground">{item.scheduled_listening_periods.length ? item.scheduled_listening_periods.join(" · ") : "Awaiting administrator rule"}<p className="mt-1">{item.listening_instructions || "No instructions assumed."}</p></td></tr>)}</tbody></table></div>{!detail.items.length && <p className="p-8 text-center text-muted-foreground">No valid assets selected. Resolve the listed requirements and regenerate.</p>}</div>
    <div className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border flex flex-wrap items-center justify-between gap-3"><h4 className="font-serif text-xl flex items-center gap-2"><Clock3 size={18} className="text-primary" /> Complete listening schedule</h4><select aria-label="Filter schedule day" value={scheduleDay} onChange={(e) => setScheduleDay(e.target.value)} className="h-9 rounded-md border border-border bg-secondary px-3 text-xs"><option value="all">All scheduled days · {detail.schedule.length} entries</option>{days.map((day) => <option key={day} value={day}>Day {day}</option>)}</select></div><div className="overflow-x-auto"><table className="w-full min-w-[760px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Day", "Sequence", "Audio", "Period", "Approved instructions"].map((h) => <th key={h} className="px-4 py-3">{h}</th>)}</tr></thead><tbody>{schedule.map((row) => <tr key={row.schedule_id} className="border-t border-border"><td className="px-4 py-3 text-primary">Day {row.day}</td><td className="px-4 py-3">{row.sequence}</td><td className="px-4 py-3">{row.audio_title}</td><td className="px-4 py-3">{row.listening_period}</td><td className="px-4 py-3 text-muted-foreground">{row.instructions}</td></tr>)}</tbody></table></div>{!schedule.length && <p className="p-8 text-center text-muted-foreground">No schedule is generated until every required listening rule is explicitly configured.</p>}</div>
    <div className="rounded-2xl border border-border bg-card p-5 grid md:grid-cols-[220px_1fr_auto] gap-3 items-end"><div><Label htmlFor="programme-review-action">Administrator decision</Label><select id="programme-review-action" value={review.action} onChange={(e) => setReview({ ...review, action: e.target.value })} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3"><option value="approve">Approve</option><option value="reject">Reject</option></select></div><div><Label htmlFor="programme-review-reason">Reason {review.action === "reject" && "· required"}</Label><Textarea id="programme-review-reason" value={review.reason} onChange={(e) => setReview({ ...review, reason: e.target.value })} className="bg-secondary border-border mt-1 min-h-10" /></div><Button className="rounded-full" onClick={submitReview} disabled={busy === "review" || detail.status === "superseded"}>{busy === "review" ? <Loader2 size={14} className="animate-spin" /> : <CheckCircle2 size={14} />} Record review</Button></div>
  </>;
}

function RulesEditor({ programme, setProgramme, rules, update, add, remove, reason, setReason, save, busy }) {
  return <div className="rounded-2xl border border-border bg-card overflow-hidden" data-testid="listening-rules-editor">
    <div className="p-5 border-b border-border"><h4 className="font-serif text-xl flex items-center gap-2"><Settings2 size={18} className="text-primary" /> Administrator listening rules</h4><p className="text-xs text-muted-foreground mt-2">No frequency, period, or instruction is assumed. Each core session needs a separate rule. Saving creates a new audited ruleset; existing playlist revisions remain pinned and must be regenerated before approval.</p><div className="mt-4 max-w-xs"><Label htmlFor="rules-programme">Programme</Label><select id="rules-programme" value={programme} onChange={(e) => setProgramme(e.target.value)} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3"><option value="prarambh">Prarambh · 30 days</option><option value="shakti">Shakti · 60 days</option><option value="siddhi">Siddhi · 90 days</option></select></div></div>
    <div className="p-5 space-y-4">{rules.map((rule, index) => <div key={`${rule.rule_id || "new"}-${index}`} className="rounded-xl border border-border p-4 space-y-3" data-testid={`listening-rule-${index}`}><div className="flex justify-between items-center gap-3"><Badge>{title(rule.category)}{rule.session_number ? ` · Session ${rule.session_number}` : ""}</Badge><Button size="sm" variant="ghost" className="text-destructive" onClick={() => remove(index)} aria-label={`Remove rule ${index + 1}`}><Trash2 size={14} /></Button></div><div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3"><div><Label>Category</Label><select value={rule.category} onChange={(e) => update(index, "category", e.target.value)} className="h-10 w-full mt-1 rounded-md border border-border bg-secondary px-3 text-sm">{CATEGORIES.map((category) => <option key={category} value={category}>{title(category)}</option>)}</select></div>{rule.category === "core_session" ? <div><Label>Session number · required</Label><Input type="number" min="1" value={rule.session_number || ""} onChange={(e) => update(index, "session_number", e.target.value)} className="bg-secondary mt-1" /></div> : <div><Label>Start day</Label><Input type="number" min="1" max={PROGRAMME_DAYS[programme]} value={rule.start_day} onChange={(e) => update(index, "start_day", e.target.value)} className="bg-secondary mt-1" /></div>}<div><Label>{rule.category === "core_session" ? "Start day" : "End day"}</Label><Input type="number" min="1" max={PROGRAMME_DAYS[programme]} value={rule.category === "core_session" ? rule.start_day : rule.end_day} onChange={(e) => update(index, rule.category === "core_session" ? "start_day" : "end_day", e.target.value)} className="bg-secondary mt-1" /></div><div><Label>{rule.category === "core_session" ? "End day" : "Repeat every N days"}</Label>{rule.category === "core_session" ? <Input type="number" min="1" max={PROGRAMME_DAYS[programme]} value={rule.end_day} onChange={(e) => update(index, "end_day", e.target.value)} className="bg-secondary mt-1" /> : <Input type="number" min="1" required value={rule.repeat_every_days} onChange={(e) => update(index, "repeat_every_days", e.target.value)} className="bg-secondary mt-1" placeholder="Required" />}</div></div>{rule.category === "core_session" && <div className="max-w-xs"><Label>Repeat every N days</Label><Input type="number" min="1" required value={rule.repeat_every_days} onChange={(e) => update(index, "repeat_every_days", e.target.value)} className="bg-secondary mt-1" placeholder="Required" /></div>}<div><Label>Listening period · administrator supplied</Label><Input value={rule.listening_period} onChange={(e) => update(index, "listening_period", e.target.value)} className="bg-secondary mt-1" placeholder="No default assumed" /></div><div><Label>Listening instructions · administrator supplied</Label><Textarea value={rule.instructions} onChange={(e) => update(index, "instructions", e.target.value)} className="bg-secondary mt-1" placeholder="Enter the approved instruction; do not infer one from the asset" /></div></div>)}{!rules.length && <div className="rounded-xl border border-dashed border-amber-500/30 p-6 text-center text-muted-foreground"><AlertTriangle className="mx-auto text-amber-500 mb-2" size={20} />No listening rules configured. Playlist approval is blocked until every required category and core session is covered.</div>}<Button variant="outline" className="rounded-full" onClick={add}><Plus size={14} /> Add listening rule</Button></div>
    <div className="p-5 border-t border-border"><Label htmlFor="listening-rule-reason">Configuration audit reason</Label><Textarea id="listening-rule-reason" value={reason} onChange={(e) => setReason(e.target.value)} className="bg-secondary border-border mt-2" /><Button className="rounded-full mt-3" onClick={save} disabled={busy === "rules"}>{busy === "rules" && <Loader2 size={14} className="animate-spin" />} Save new audited ruleset</Button></div>
  </div>;
}

function HistoryPanel({ history }) {
  return <div className="grid lg:grid-cols-2 gap-4"><div className="rounded-2xl border border-border bg-card p-5"><h4 className="font-serif text-xl flex items-center gap-2"><History size={17} className="text-primary" /> Generation history</h4><div className="space-y-3 mt-4">{history.generations.map((row) => <div key={row.generation_id} className="rounded-xl border border-border p-3 text-xs"><p>{title(row.action)} · Revision {row.revision} · {title(row.status)}</p><p className="text-muted-foreground mt-1">{row.actor_email} · {new Date(row.created_at).toLocaleString()}</p><p className="text-muted-foreground mt-1 break-all">Source {row.source_report_hash}</p><p className="text-muted-foreground mt-1">{Object.keys(row.asset_versions || {}).length} pinned assets · Ruleset {row.listening_ruleset ? `v${row.listening_ruleset.version}` : "not configured"}</p></div>)}</div>{!history.generations.length && <p className="text-sm text-muted-foreground mt-4">Select an assembled programme to view generation evidence.</p>}</div><div className="rounded-2xl border border-border bg-card p-5"><h4 className="font-serif text-xl">Administrator audit trail</h4><div className="space-y-3 mt-4">{history.audits.map((row) => <div key={row.audit_id} className="rounded-xl border border-border p-3 text-xs"><p>{title(row.action)}</p><p className="text-muted-foreground mt-1">{row.actor_email} · {new Date(row.created_at).toLocaleString()}</p><p className="text-muted-foreground mt-1">{row.reason}</p></div>)}</div>{!history.audits.length && <p className="text-sm text-muted-foreground mt-4">No programme-specific audit events yet. Listening-rule changes also appear in the global assembly audit log.</p>}</div></div>;
}
