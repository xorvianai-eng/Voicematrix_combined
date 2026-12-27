import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import api, { apiError } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import AppHeader from "@/components/AppHeader";
import ConsentGate from "@/components/ConsentGate";
import VoiceRecorder from "@/components/VoiceRecorder";
import OctaveGrid from "@/components/OctaveGrid";
import ReportView from "@/components/ReportView";
import AstroReportPlanetary from "@/components/AstroReportPlanetary";
import AstroReportNakshatra from "@/components/AstroReportNakshatra";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";
import { Loader2, RotateCcw } from "lucide-react";

const TABS = [
  { key: "physical", label: "Physical" },
  { key: "emotional", label: "Emotional" },
  { key: "blood", label: "Blood" },
  { key: "planetary", label: "Planetary" },
    { key: "nakshatra", label: "Nakshatra" },
  { key: "money", label: "Money" },
  { key: "career", label: "Career" },
  { key: "relationship", label: "Relationship" },
];

export default function Scan() {
  const { user, refreshUser } = useAuth();
  const [params] = useSearchParams();
  const [busy, setBusy] = useState(false);
  const [scanId, setScanId] = useState(null);
  const [grid, setGrid] = useState(null);
  const [health, setHealth] = useState({});
  const [astro, setAstro] = useState({});
  const [loadingExisting, setLoadingExisting] = useState(false);
  const [active, setActive] = useState("physical");

  const loadAstro = async (id, gridData) => {
    try {
      const res = await api.get(`/astro/report/${id}`);
      if (res.data) {
        setAstro(res.data);
        if (!gridData && res.data.grid) setGrid(res.data.grid);
        return;
      }
    } catch (e) {}
    try {
      const gen = await api.post("/astro/generate", { scan_id: id });
      setAstro(gen.data);
    } catch (e) {}
  };

  const loadAllReports = async (id) => {
    setLoadingExisting(true);
    try {
      let scanGrid = null;
      try {
        const scanRes = await api.get(`/scans/${id}`);
        scanGrid = scanRes.data?.grid || null;
        if (scanGrid) setGrid(scanGrid);
        setScanId(id);
      } catch (e) {}

      const results = {};
      for (const type of ["physical", "emotional", "blood"]) {
        try {
          const r = await api.post("/reports/generate", { scan_id: id, type });
          results[type] = r.data;
        } catch (e) {}
      }
      setHealth(results);
      await loadAstro(id, scanGrid);
    } finally {
      setLoadingExisting(false);
    }
  };

  useEffect(() => {
    const existing = params.get("scan");
    if (!existing) return;
    loadAllReports(existing);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params]);

  const handleAudio = async (blob, filename) => {
    setBusy(true);
    setGrid(null);
    setHealth({});
    setAstro({});
    const fd = new FormData();
    fd.append("file", blob, filename);
    try {
      const { data } = await api.post("/scan", fd, { headers: { "Content-Type": "multipart/form-data" } });
      setScanId(data.scan_id);
      setGrid(data.grid);
      const initialHealth = {};
      if (data.physical_report) initialHealth.physical = data.physical_report;
      if (data.emotional_report) initialHealth.emotional = data.emotional_report;
      if (data.blood_report) initialHealth.blood = data.blood_report;
      setHealth(initialHealth);

      for (const type of ["physical", "emotional", "blood"].filter((t) => !initialHealth[t])) {
        try {
          const r = await api.post("/reports/generate", { scan_id: data.scan_id, type });
          initialHealth[type] = r.data;
        } catch (e) {}
      }
      setHealth({ ...initialHealth });
      await loadAstro(data.scan_id, data.grid);
      toast.success("Scan complete — all 7 reports are ready.");
    } catch (err) {
      const msg = apiError(err.response?.data?.detail);
      toast.error(msg || "Recording unusable, please re-record.");
    } finally {
      setBusy(false);
    }
  };

  const reset = () => {
    setGrid(null);
    setHealth({});
    setAstro({});
    setScanId(null);
    setActive("physical");
  };

  if (user && !user.consent_accepted) {
    return (
      <div className="min-h-screen bg-background">
        <AppHeader />
        <div className="px-5 py-16"><ConsentGate onAccepted={refreshUser} /></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      <AppHeader />
      <div className="max-w-5xl mx-auto px-5 sm:px-8 py-10">
        {!grid && !loadingExisting && (
          <div className="max-w-2xl mx-auto text-center">
            <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-3">Voice Scan</p>
            <h1 className="font-serif text-4xl tracking-tight mb-3">Record your voice</h1>
            <p className="text-muted-foreground mb-12 max-w-md mx-auto">Speak in your normal voice without pauses for 30 seconds. One scan generates all 7 reports.</p>
            <VoiceRecorder onComplete={handleAudio} busy={busy} />
          </div>
        )}

        {loadingExisting && <div className="py-24 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>}

        {grid && (
          <div className="space-y-12">
            <div className="flex items-center justify-between">
              <h1 className="font-serif text-3xl tracking-tight">Your frequency map</h1>
              <Button variant="outline" className="rounded-full border-border" onClick={reset} data-testid="rescan-btn"><RotateCcw size={16} strokeWidth={1.5} /> New scan</Button>
            </div>
            <div className="rounded-2xl border border-border bg-card p-6 sm:p-8"><OctaveGrid grid={grid} /></div>

            <div>
              <div className="flex gap-2 flex-wrap border-b border-border pb-3">
                {TABS.map((t) => (
                  <button key={t.key} onClick={() => setActive(t.key)}
                    className={`inline-flex items-center gap-1.5 rounded-full px-4 py-2 text-sm transition-colors ${active === t.key ? "bg-primary text-primary-foreground font-semibold" : "border border-border text-muted-foreground hover:border-primary/40"}`}>
                    {t.label}
                  </button>
                ))}
              </div>

              <div className="pt-8">
                {active === "physical" && (health.physical ? <ReportView report={health.physical} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
                {active === "emotional" && (health.emotional ? <ReportView report={health.emotional} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
                {active === "blood" && (health.blood ? <ReportView report={health.blood} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
                {active === "planetary" && (astro.planetary ? <AstroReportPlanetary scanId={scanId} report={astro.planetary} grid={grid} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
                {active === "nakshatra" && (astro.nakshatra ? <AstroReportNakshatra scanId={scanId} type="nakshatra" report={astro.nakshatra} grid={grid} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
                {active === "money" && (astro.money ? <AstroReportNakshatra scanId={scanId} type="money" report={astro.money} grid={grid} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
                {active === "career" && (astro.career ? <AstroReportNakshatra scanId={scanId} type="career" report={astro.career} grid={grid} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
                {active === "relationship" && (astro.relationship ? <AstroReportNakshatra scanId={scanId} type="relationship" report={astro.relationship} grid={grid} /> : <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>)}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}