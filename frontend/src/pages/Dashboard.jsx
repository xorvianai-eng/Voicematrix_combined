import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import AppHeader from "@/components/AppHeader";
import { Button } from "@/components/ui/button";
import { Mic, Loader2, FileAudio, ArrowRight, Sparkles, CalendarHeart, ShoppingBag } from "lucide-react";
import ProgrammeRecommendationPreview from "@/components/ProgrammeRecommendationPreview";

const REPORTS = [
  { n: 1, title: "Physical Health Mapping", desc: "Body-system frequency map across octave 5." },
  { n: 2, title: "Emotional Frequency", desc: "Emotional resonance across octave 4." },
  { n: 3, title: "Blood Biomarkers", desc: "Biomarker indicators across octave 6." },
  { n: 4, title: "Planetary", desc: "Nine-planet vitality & karmic blueprint." },
  { n: 5, title: "Money Nakshatra", desc: "Wealth & abundance frequency profile." },
  { n: 6, title: "Career Nakshatra", desc: "Professional direction frequency profile." },
  { n: 7, title: "Relationship Nakshatra", desc: "Connection & harmony frequency profile." },
];
export default function Dashboard() {
  const { user } = useAuth();
  const [scans, setScans] = useState(null);
  const [calendly, setCalendly] = useState("");

  useEffect(() => {
    api.get("/scans").then((r) => setScans(r.data)).catch(() => setScans([]));
    api.get("/settings/public").then((r) => setCalendly(r.data.calendly_link || "")).catch(() => {});
  }, []);

  return (
    <div className="min-h-screen bg-background">
      <AppHeader />
      <div className="max-w-6xl mx-auto px-5 sm:px-8 py-10">
        <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-2">Dashboard</p>
        <h1 className="font-serif text-4xl tracking-tight mb-8">Hello, {user?.name?.split(" ")[0]}</h1>

                <section className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-12">
          <Link
            to="/app/scan"
            className="md:col-span-2 group rounded-2xl border border-border bg-card p-7 hover:border-primary/40 transition-colors flex flex-col justify-between"
          >
            <div>
              <span className="grid place-items-center h-11 w-11 rounded-full bg-primary/15 text-primary mb-5">
                <Mic strokeWidth={1.5} size={20} />
              </span>
              <h2 className="font-serif text-2xl mb-2">New voice scan</h2>
              <p className="text-muted-foreground text-sm max-w-md">
                Speak in your normal voice without pauses for 30 seconds. Your voice frequency profile will be generated instantly.
              </p>
            </div>
            <span className="mt-6 inline-flex items-center gap-2 text-primary text-sm font-semibold">
              Start scan <ArrowRight size={16} className="group-hover:translate-x-1 transition-transform" strokeWidth={1.5} />
            </span>
          </Link>
          <div className="rounded-2xl border border-border bg-card p-7 flex flex-col justify-between gap-6">
            <div>
              <p className="text-xs uppercase tracking-[0.18em] text-muted-foreground mb-2">Account</p>
              <p className="text-sm text-secondary-foreground mb-1 truncate">{user?.email}</p>
              <p className="text-3xl font-serif text-primary mt-4">
                {scans === null ? "â€”" : scans.length}
              </p>
              <p className="text-xs text-muted-foreground">
                {scans?.length === 1 ? "saved scan" : "saved scans"}
              </p>
            </div>
            <div className="space-y-2">
              <Link to="/app/purchases" className="block">
                <Button variant="outline" className="w-full rounded-full border-border justify-center">
                  <ShoppingBag size={15} strokeWidth={1.5} /> My purchases
                </Button>
              </Link>
              {calendly && (
                <a href={calendly} target="_blank" rel="noopener noreferrer" className="block">
                  <Button variant="ghost" className="w-full rounded-full justify-center text-muted-foreground hover:text-primary">
                    <CalendarHeart size={15} strokeWidth={1.5} /> Book a 1:1 session
                  </Button>
                </a>
              )}
            </div>
          </div>
        </section>
        <section className="mb-12">
          <ProgrammeRecommendationPreview />

        <h2 className="font-serif text-2xl mb-5">Reports</h2>
          <div className="rounded-2xl border border-border bg-card divide-y divide-border">
            {REPORTS.map((r) => (
              <div key={r.n} className="flex items-center justify-between gap-4 px-5 py-4">
                <div className="flex items-start gap-4 min-w-0">
                  <span className="grid place-items-center h-8 w-8 rounded-full bg-secondary text-primary text-sm font-semibold shrink-0">
                    {r.n}
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm font-medium">{r.title}</p>
                    <p className="text-xs text-muted-foreground">{r.desc}</p>
                  </div>
                </div>
                <Link to="/app/scan" className="shrink-0">
                  <Button size="sm" variant="outline" className="rounded-full border-border">
                    Take a scan <ArrowRight size={14} strokeWidth={1.5} />
                  </Button>
                </Link>
              </div>
            ))}
          </div>
        </section>

        <h2 className="font-serif text-2xl mb-5">Scan history</h2>

        {scans === null ? (
          <div className="py-12 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>
        ) : scans.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-border p-12 text-center text-muted-foreground" data-testid="history-empty">
            <FileAudio className="mx-auto mb-4 text-muted-foreground/60" strokeWidth={1.5} />
            No scans yet. Click "Take a scan" above to record your voice.
          </div>
        ) : (
          <div className="space-y-3" data-testid="history-list">
            {scans.map((s) => (
              <Link key={s.id} to={`/app/scan?scan=${s.id}`} className="flex items-center justify-between gap-3 rounded-xl border border-border bg-card p-4 hover:border-primary/40 transition-colors group" data-testid={`history-item-${s.id}`}>
                <div className="flex items-center gap-4 min-w-0">
                  <span className="grid place-items-center h-10 w-10 rounded-lg bg-secondary text-primary shrink-0"><FileAudio size={18} strokeWidth={1.5} /></span>
                  <div className="min-w-0">
                    <p className="text-sm font-medium truncate">Voice scan Â· {s.duration}s</p>
                    <p className="text-xs text-muted-foreground truncate">{new Date(s.created_at).toLocaleString()}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-primary/10 border border-primary/30 px-3 py-1.5 text-xs text-primary font-medium group-hover:bg-primary/20 transition-colors">Open <ArrowRight size={13} strokeWidth={1.5} /></span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
