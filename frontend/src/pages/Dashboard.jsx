import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import AppHeader from "@/components/AppHeader";
import { Button } from "@/components/ui/button";
import { Mic, Loader2, FileAudio, ArrowRight, Sparkles, CalendarHeart, ShoppingBag } from "lucide-react";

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

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <Link to="/app/scan" className="md:col-span-2 group rounded-2xl border border-border bg-card p-8 hover:border-primary/40 transition-colors" data-testid="new-scan-card">
            <span className="grid place-items-center h-12 w-12 rounded-full bg-primary/15 text-primary mb-5"><Mic strokeWidth={1.5} /></span>
            <h2 className="font-serif text-2xl mb-2">Take a new voice scan</h2>
            <p className="text-muted-foreground text-sm max-w-md mb-5">30 seconds of steady voice generates all 7 reports — Physical, Emotional, Blood, Planetary, Money, Career and Relationship.</p>
            <span className="inline-flex items-center gap-2 text-primary text-sm font-semibold">Start scan <ArrowRight size={16} className="group-hover:translate-x-1 transition-transform" strokeWidth={1.5} /></span>
          </Link>
          <div className="rounded-2xl border border-border bg-card p-8 flex flex-col justify-between">
            <div>
              <span className="grid place-items-center h-12 w-12 rounded-full bg-accent/20 text-accent-foreground mb-5"><Sparkles strokeWidth={1.5} /></span>
              <h3 className="font-serif text-xl mb-2">All 7 reports included</h3>
              <p className="text-muted-foreground text-sm">3 Health reports (Physical, Emotional, Blood) + 4 Astro reports (Planetary, Money, Career, Relationship) from one scan.</p>
            </div>
            {calendly && <a href={calendly} target="_blank" rel="noopener noreferrer" className="mt-5"><Button variant="outline" className="w-full rounded-full border-border"><CalendarHeart size={16} strokeWidth={1.5} /> Book a 1:1 session</Button></a>}
          </div>
        </section>
        <section className="mb-12">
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
                    <p className="text-sm font-medium truncate">Voice scan · {s.duration}s</p>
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