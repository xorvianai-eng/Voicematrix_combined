import { useState, useEffect, useCallback, useRef } from "react";
import { Link } from "react-router-dom";
import axios from "axios";
import VoiceRecorder from "@/components/VoiceRecorder";
import { TurnstileWidget } from "@/components/TurnstileWidget";
import OctaveGrid from "@/components/OctaveGrid";
import ReportView from "@/components/ReportView";
import AstroReportPlanetary from "@/components/AstroReportPlanetary";
import AstroReportNakshatra from "@/components/AstroReportNakshatra";
import { Panel, ScoreRing, Spectrum, NoteWheel } from "@/components/viz/ReportViz";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Checkbox } from "@/components/ui/checkbox";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { toast } from "sonner";
import { Lock, Sparkles, ArrowRight, ShieldCheck, Loader2, WifiOff } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const PUBLIC_SCAN_URL = `${BACKEND_URL}/api/public/scan`;

const STATUS_VAL = { strong: 100, normal: 72, weak: 35, missing: 0 };
const STATUS_BADGE = {
  strong: "bg-primary/15 text-primary border border-primary/30",
  normal: "bg-accent/20 text-foreground border border-accent/40",
  weak: "bg-secondary text-muted-foreground border border-border",
  missing: "bg-transparent text-muted-foreground/70 border border-dashed border-border",
};
const STATUS_LABEL = { strong: "Strong", normal: "Balanced", weak: "Weak", missing: "Missing" };

// The 6 reports that stay locked for a free (non-member) scan.
const LOCKED_REPORTS = [
  { title: "Emotional Frequency", text: "Emotional resonance mapped across octave 4." },
  { title: "Blood Biomarkers", text: "Biomarker indicators across octave 6." },
  { title: "Nakshatra Mitra", text: "Planetary frequency archetypes from your voice." },
  { title: "Money Nakshatra", text: "Your wealth & abundance frequency blueprint." },
  { title: "Career Nakshatra", text: "Your professional destiny frequency profile." },
  { title: "Relationship Nakshatra", text: "Love, connection & harmony frequencies." },
];

function Cta() {
  return (
    <div className="rounded-2xl border border-primary/20 bg-primary/5 p-8 text-center" data-testid="public-scan-cta">
      <span className="inline-flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-primary mb-3">
        <Sparkles size={14} strokeWidth={1.5} /> Membership
      </span>
      <h3 className="font-serif text-2xl sm:text-3xl mb-3">Subscribe to unlock all 7 reports</h3>
      <p className="text-muted-foreground max-w-md mx-auto mb-6">
        Your full scan is already saved. Become a member and every locked report opens on this
        exact recording — no need to record again.
      </p>
      <Link to="/products">
        <Button className="rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold" data-testid="public-scan-subscribe-btn">
          Subscribe to unlock all 7 reports <ArrowRight size={16} strokeWidth={1.5} className="ml-1" />
        </Button>
      </Link>
    </div>
  );
}

function LockedGrid() {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4" data-testid="public-locked-reports">
      {LOCKED_REPORTS.map((r) => (
        <div key={r.title} className="rounded-2xl border border-dashed border-border p-6 text-center relative" data-testid={`locked-report-${r.title.toLowerCase().replace(/\s+/g, "-")}`}>
          <span className="absolute top-4 right-4 text-[10px] px-2 py-0.5 rounded-full bg-secondary text-primary border border-primary/30">Member</span>
          <span className="grid place-items-center h-12 w-12 rounded-full bg-secondary text-primary mx-auto mb-4"><Lock size={20} strokeWidth={1.5} /></span>
          <h4 className="font-serif text-lg mb-1">{r.title}</h4>
          <p className="text-xs text-muted-foreground leading-relaxed">{r.text}</p>
        </div>
      ))}
    </div>
  );
}

function PhysicalReport({ report, grid }) {
  return (
    <div className="space-y-8" data-testid="public-physical-report">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-border pb-6">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-2">Free Report · Unlocked</p>
          <h2 className="font-serif text-3xl sm:text-4xl tracking-tight">{report.title}</h2>
        </div>
        <div className="text-right">
          <span className="block font-serif text-4xl text-primary" data-testid="public-report-score">{report.balance_score}</span>
          <span className="text-[11px] uppercase tracking-[0.18em] text-muted-foreground">Balance / 100</span>
        </div>
      </div>

      <p className="text-secondary-foreground text-base leading-relaxed max-w-2xl">{report.summary}</p>

      {grid && (
        <div className="rounded-2xl border border-border bg-card p-6 sm:p-8"><OctaveGrid grid={grid} /></div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Panel title="Balance score" className="flex items-center justify-center">
          <ScoreRing value={report.balance_score} label="balance" />
        </Panel>
        <Panel title="Frequency spectrum" className="lg:col-span-2">
          <Spectrum data={report.findings.map((f) => ({ name: f.note, value: STATUS_VAL[f.status] ?? 0 }))} color="#D4AF37" />
        </Panel>
      </div>
      <Panel title="Note resonance wheel">
        <NoteWheel data={report.findings.map((f) => ({ note: f.note, value: STATUS_VAL[f.status] ?? 0 }))} color="#E8C766" />
      </Panel>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {report.findings.map((f) => (
          <div key={f.note} className="rounded-xl border border-border bg-card p-4 flex gap-3">
            <span className="grid place-items-center h-9 w-9 shrink-0 rounded-lg bg-secondary text-primary font-semibold text-sm">{f.note}</span>
            <div>
              <div className="flex items-center gap-2 mb-1">
                <span className="text-sm font-semibold">{f.area}</span>
                <span className={`text-[10px] px-2 py-0.5 rounded-full ${STATUS_BADGE[f.status]}`}>{STATUS_LABEL[f.status]}</span>
              </div>
              <p className="text-xs text-muted-foreground leading-relaxed">{f.text}</p>
            </div>
          </div>
        ))}
      </div>

      <p className="text-xs text-muted-foreground leading-relaxed border-t border-border pt-6">{report.disclaimer}</p>
    </div>
  );
}

export default function PublicScan() {
  const [step, setStep] = useState("form"); // form | record | results | locked
  const [form, setForm] = useState({ name: "", email: "", age: "", gender: "", phone: "" });
  const [consent, setConsent] = useState({ privacy: false, disclaimer: false });
  const [busy, setBusy] = useState(false);
  const [physical, setPhysical] = useState(null);
  const [health, setHealth] = useState(null);
  const [astro, setAstro] = useState(null);
  const [scanId, setScanId] = useState(null);
  const [grid, setGrid] = useState(null);

  const [botToken, setBotToken] = useState("");
  const turnstileRef = useRef(null);
  const [online, setOnline] = useState(null); // null=checking | true | false

  const checkService = useCallback(async () => {
    setOnline(null);
    try {
      await axios.get(`${BACKEND_URL}/api/`, { timeout: 8000 });
      setOnline(true);
    } catch {
      setOnline(false);
    }
  }, []);

  useEffect(() => { checkService(); }, [checkService]);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const validForm =
    form.name.trim() && /\S+@\S+\.\S+/.test(form.email) && form.age && form.gender &&
    consent.privacy && consent.disclaimer;

  const startRecording = () => {
    if (!validForm) { toast.error("Please complete all required fields and accept both agreements."); return; }
    setStep("record");
  };

  const handleAudio = async (wavBlob, filename) => {
    setBusy(true);
    const fd = new FormData();
    fd.append("name", form.name.trim());
    fd.append("email", form.email.trim());
    fd.append("age", String(form.age));
    fd.append("gender", form.gender);
    if (form.phone.trim()) fd.append("phone", form.phone.trim());
    if (botToken) fd.append("turnstile_token", botToken);
    fd.append("audio", wavBlob, filename || "recording.wav");
    try {
      const { data } = await axios.post(PUBLIC_SCAN_URL, fd, { headers: { "Content-Type": "multipart/form-data" } });
      setPhysical(data.physical_report);
      setGrid(data.grid);
      setHealth(data.health_reports || null);
      setAstro(data.astro_reports || null);
      setScanId(data.scan_id);
      setStep("results");
      toast.success("Scan complete — your report is ready and a copy is on its way to your email.");
    } catch (err) {
      const status = err.response?.status;
      if (status === 402) {
        // Expected flow: free scan already used → show locked state, no error toast.
        setStep("locked");
      } else if (status === 429) {
        toast.error("Daily free-scan limit reached for this network. Please try again tomorrow.");
      } else {
        const detail = err.response?.data?.detail;
        if (Array.isArray(detail)) {
          const fields = detail.map((d) => d.loc?.[d.loc.length - 1]).filter(Boolean).join(", ");
          toast.error(`Please check these fields: ${fields || "form"}.`);
        } else {
          toast.error(typeof detail === "string" ? detail : "Recording unusable, please re-record.");
        }
      }
    } finally {
      setBusy(false);
      turnstileRef.current?.reset();
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-5 sm:px-8 py-12">
      {step === "form" && (
        <div className="max-w-xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-3">Free Voice Scan · No account needed</p>
            <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mb-3">Try a free voice scan</h1>
            <p className="text-muted-foreground max-w-md mx-auto">Tell us a little about you, then record a 30-second vowel tone. You'll get your Physical Health Mapping instantly.</p>
          </div>

          <div className="rounded-2xl border border-border bg-card p-6 sm:p-8 space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <Label htmlFor="ps-name">Name<span className="text-primary">*</span></Label>
                <Input id="ps-name" value={form.name} onChange={set("name")} placeholder="Your name" className="mt-1.5" data-testid="public-form-name" />
              </div>
              <div>
                <Label htmlFor="ps-email">Email<span className="text-primary">*</span></Label>
                <Input id="ps-email" type="email" value={form.email} onChange={set("email")} placeholder="you@email.com" className="mt-1.5" data-testid="public-form-email" />
              </div>
              <div>
                <Label htmlFor="ps-age">Age<span className="text-primary">*</span></Label>
                <Input id="ps-age" type="number" min="1" max="120" value={form.age} onChange={set("age")} placeholder="30" className="mt-1.5" data-testid="public-form-age" />
              </div>
              <div>
                <Label htmlFor="ps-gender">Gender<span className="text-primary">*</span></Label>
                <Select value={form.gender} onValueChange={(v) => setForm((f) => ({ ...f, gender: v }))}>
                  <SelectTrigger id="ps-gender" className="mt-1.5" data-testid="public-form-gender"><SelectValue placeholder="Select" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="female" data-testid="gender-female">Female</SelectItem>
                    <SelectItem value="male" data-testid="gender-male">Male</SelectItem>
                    <SelectItem value="other" data-testid="gender-other">Other</SelectItem>
                    <SelectItem value="prefer_not_to_say" data-testid="gender-prefer-not">Prefer not to say</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="sm:col-span-2">
                <Label htmlFor="ps-phone">Phone <span className="text-muted-foreground text-xs">(optional)</span></Label>
                <Input id="ps-phone" value={form.phone} onChange={set("phone")} placeholder="+91 …" className="mt-1.5" data-testid="public-form-phone" />
              </div>
            </div>

            <div className="space-y-3 pt-2">
              <label className="flex items-start gap-3 cursor-pointer">
                <Checkbox checked={consent.privacy} onCheckedChange={(v) => setConsent((c) => ({ ...c, privacy: !!v }))} data-testid="public-consent-privacy" className="mt-0.5" />
                <span className="text-sm text-secondary-foreground">I agree to the <Link to="/privacy" className="text-primary underline">privacy policy</Link> and to my details being stored to deliver this scan.</span>
              </label>
              <label className="flex items-start gap-3 cursor-pointer">
                <Checkbox checked={consent.disclaimer} onCheckedChange={(v) => setConsent((c) => ({ ...c, disclaimer: !!v }))} data-testid="public-consent-disclaimer" className="mt-0.5" />
                <span className="text-sm text-secondary-foreground">I understand this is a wellness screening, <strong className="text-foreground">not a medical diagnosis</strong>, and I consent to my voice being analysed.</span>
              </label>
            </div>

            {online === false && (
              <div className="rounded-xl border border-destructive/30 bg-destructive/5 p-4 flex items-start gap-3" data-testid="scan-service-offline">
                <WifiOff className="w-5 h-5 text-destructive shrink-0 mt-0.5" />
                <div className="flex-1 text-sm">
                  <p className="font-semibold text-foreground">Scan service temporarily unavailable</p>
                  <p className="text-muted-foreground">Please don't start recording yet. Try again in a minute.</p>
                </div>
                <Button size="sm" variant="outline" onClick={checkService} className="rounded-full" data-testid="scan-service-retry-btn">Retry</Button>
              </div>
            )}

            <Button onClick={startRecording} disabled={!validForm || online !== true} className="w-full rounded-full h-12 bg-primary text-primary-foreground hover:bg-primary/85 font-semibold" data-testid="public-form-continue-btn">
              {online === null ? "Checking scan service…" : "Continue to recording"}
            </Button>
          </div>
        </div>
      )}

      {step === "record" && (
        <div className="max-w-2xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-3">Step 2 · Record</p>
          <h1 className="font-serif text-4xl tracking-tight mb-3">Record your voice</h1>
          <p className="text-muted-foreground mb-10 max-w-md mx-auto">Find a quiet space. Hold a steady vowel tone ("aaah") for up to 30 seconds. Minimum 5 seconds.</p>
          <VoiceRecorder onComplete={handleAudio} busy={busy} />
          <TurnstileWidget ref={turnstileRef} onToken={setBotToken} />
          {!botToken && <p className="text-xs text-muted-foreground" data-testid="turnstile-hint">Complete the quick bot check above to submit your scan.</p>}
        </div>
      )}

      {step === "results" && physical && (
        <div className="space-y-12">
          <div className="flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-primary">
            <ShieldCheck size={14} strokeWidth={1.5} /> Scan saved · {LOCKED_REPORTS.length + 1} reports computed
          </div>
          <PhysicalReport report={physical} grid={grid} />
          {health?.emotional && <ReportView report={health.emotional} />}
          {health?.blood && <ReportView report={health.blood} />}
          {astro?.planetary && <AstroReportPlanetary scanId={scanId} report={astro.planetary} grid={grid} />}
          {astro?.money && <AstroReportNakshatra scanId={scanId} type="money" report={astro.money} grid={grid} />}
          {astro?.career && <AstroReportNakshatra scanId={scanId} type="career" report={astro.career} grid={grid} />}
          {astro?.relationship && <AstroReportNakshatra scanId={scanId} type="relationship" report={astro.relationship} grid={grid} />}
        </div>
      )}

      {step === "locked" && (
        <div className="max-w-4xl mx-auto space-y-10">
          <div className="text-center">
            <span className="grid place-items-center h-14 w-14 rounded-full bg-secondary text-primary mx-auto mb-5"><Lock strokeWidth={1.5} /></span>
            <h1 className="font-serif text-4xl tracking-tight mb-3">Your reports are ready to unlock</h1>
            <p className="text-muted-foreground max-w-lg mx-auto">You've already used your free scan for this email. Become a member to open all 7 reports on your existing scan.</p>
          </div>
          <LockedGrid />
          <Cta />
        </div>
      )}
    </div>
  );
}
