import { useCallback, useEffect, useState } from "react";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";
import PersonalisedProgrammePreview from "@/components/PersonalisedProgrammePreview";
import { AlertCircle, CheckCircle2, Clock3, FileSearch, Loader2, RefreshCw, ShieldCheck, Sparkles } from "lucide-react";

const title = (v) => (v || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());

export default function ProgrammeRecommendationPreview() {
  const [items, setItems] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const open = useCallback(async (id) => {
    try {
      const { data } = await api.get(`/sound-therapy/recommendations/${id}`);
      setSelected(data);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
  }, []);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/sound-therapy/recommendations");
      const rows = data.items || [];
      setItems(rows);
      if (rows.length) await open(rows[0].recommendation_id);
      else setSelected(null);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setLoading(false); }
  }, [open]);
  useEffect(() => { load(); }, [load]);

  const evaluate = async () => {
    setBusy(true);
    try {
      const { data } = await api.post("/sound-therapy/recommendations", {});
      setSelected(data);
      const list = await api.get("/sound-therapy/recommendations");
      setItems(list.data.items || []);
      toast.success("Your latest authenticated Planetary report was checked without creating a duplicate recommendation.");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(false); }
  };

  return <section className="mb-12 rounded-2xl border border-border bg-card overflow-hidden" data-testid="customer-recommendation-preview">
    <div className="p-6 sm:p-8 border-b border-border flex flex-wrap justify-between items-start gap-4">
      <div className="max-w-2xl"><p className="text-xs uppercase tracking-[0.2em] text-primary mb-2 flex items-center gap-2"><Sparkles size={13} /> My Personal Sound Therapy</p><h2 className="font-serif text-2xl">Programme recommendation</h2><p className="text-sm text-muted-foreground mt-2">A read-only preview based on your authenticated Planetary report. Administrator review and verified registry assets are required. No checkout or programme activation occurs here.</p></div>
      <div className="flex gap-2">{items.length > 1 && <select aria-label="Recommendation history" value={selected?.recommendation_id || ""} onChange={(e) => open(e.target.value)} className="h-10 rounded-md border border-border bg-secondary px-3 text-xs">{items.map((item) => <option key={item.recommendation_id} value={item.recommendation_id}>Revision {item.revision} · {title(item.status)}</option>)}</select>}<Button variant="outline" className="rounded-full border-border" onClick={evaluate} disabled={busy}>{busy ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />} Check latest report</Button></div>
    </div>
    <div className="p-6 sm:p-8">
      {loading ? <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div> : !selected ? <div className="text-center py-8"><FileSearch className="mx-auto text-muted-foreground mb-4" /><p className="text-muted-foreground">No recommendation exists yet. Check your latest completed Planetary report when it is available.</p></div> : <RecommendationDetail data={selected} />}
    </div>
    {selected?.status === "approved" && selected?.programme && <PersonalisedProgrammePreview />}
  </section>;
}

function RecommendationDetail({ data }) {
  if (data.status === "under_review" || data.status === "rejected" || data.status === "superseded") return <div className="flex items-start gap-3"><Clock3 className="text-amber-500 mt-1" /><div><h3 className="font-medium">Recommendation under review</h3><p className="text-sm text-muted-foreground mt-2">{data.message}</p></div></div>;
  if (!data.programme) return <div className="flex items-start gap-3"><AlertCircle className="text-muted-foreground mt-1" /><p className="text-sm text-muted-foreground">{data.message}</p></div>;
  const pricing = data.pricing || {};
  return <div className="space-y-7">
    <div className="grid md:grid-cols-3 gap-5">
      <div className="md:col-span-2"><Badge text="Administrator approved" /><h3 className="font-serif text-4xl text-primary mt-3">{data.programme.name}</h3><p className="text-sm text-muted-foreground mt-1">{data.programme.positioning}</p><p className="text-sm leading-relaxed text-muted-foreground mt-4">{data.message}</p></div>
      <div className="rounded-xl border border-border bg-secondary/50 p-5"><p className="text-xs uppercase tracking-wider text-muted-foreground">Programme duration</p><p className="font-serif text-4xl mt-2">{data.programme.duration_days}<span className="text-base text-muted-foreground"> days</span></p><p className="text-xs text-muted-foreground mt-3">Recommendation revision {data.revision}</p></div>
    </div>
    <div className="grid md:grid-cols-2 gap-6">
      <div><h4 className="font-medium mb-3">Personalised inclusions</h4><ul className="space-y-2">{data.programme.inclusions.map((item) => <li key={item} className="flex items-start gap-2 text-sm text-muted-foreground"><CheckCircle2 size={15} className="text-primary mt-0.5 shrink-0" />{item}</li>)}</ul></div>
      <div><h4 className="font-medium mb-3">Relevant planetary findings</h4><div className="space-y-2">{data.findings.map((finding) => <div key={finding.planet} className="flex items-center justify-between rounded-lg border border-border px-3 py-2 text-sm"><span>{finding.planet}</span><Badge text={title(finding.classification)} /></div>)}</div></div>
    </div>
    <div className="rounded-xl border border-border bg-secondary/40 p-4 flex items-start gap-3"><ShieldCheck size={18} className="text-primary mt-0.5 shrink-0" /><div><p className="text-sm font-medium">{pricing.available ? `Verified price: ₹${(pricing.amount_paise / 100).toLocaleString("en-IN")} ${pricing.currency}` : "Pricing not yet verified"}</p><p className="text-xs text-muted-foreground mt-1">{pricing.available ? "Checkout remains disabled in Phase 4." : pricing.reason} No payment or programme activation is available from this preview.</p></div></div>
  </div>;
}

function Badge({ text }) {
  return <span className="inline-flex rounded-full border border-primary/30 bg-primary/10 px-2.5 py-1 text-[10px] uppercase tracking-wider text-primary">{text}</span>;
}
