import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import api from "@/lib/api";
import AppHeader from "@/components/AppHeader";
import ProgrammeRecommendationPreview from "@/components/ProgrammeRecommendationPreview";
import { activationTracks } from "@/data/astroActivations";
import { Button } from "@/components/ui/button";
import { ArrowRight, CalendarDays, CheckCircle2, Clock3, Loader2, Mic, ShieldCheck, Sparkles } from "lucide-react";

const FAMILY_PREFIXES = {
  "astro-planet-": "planetary",
  "nakshatra-": "nakshatra",
  "wealth-": "wealth",
  "career-": "career",
  "relationship-": "relationship"
};

const title = (value) => (value || "").replaceAll("-", " ").replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
const dateLabel = (value) => value ? new Date(value).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }) : "—";

function productDetails(plan) {
  const prefix = Object.keys(FAMILY_PREFIXES).find((item) => plan.product_id.startsWith(item));
  const track = activationTracks.find((item) => item.key === FAMILY_PREFIXES[prefix]);
  const tier = track?.tiers.find((item) => item.name.toLowerCase() === plan.tier);
  return {
    title: track ? `${track.title} — ${tier?.name || title(plan.tier)}` : title(plan.product_id),
    subtitle: track?.subtitle || "Verified activation purchase",
    theme: tier?.theme || "Your selected activation protocol"
  };
}

export default function ActivationDashboard({ paymentReturn = false }) {
  const [plans, setPlans] = useState(null);
  const [loadFailed, setLoadFailed] = useState(false);

  useEffect(() => {
    api.get("/voice-sessions/me")
      .then(({ data }) => setPlans((data.plans || []).filter((plan) => plan.plan_days > 0)))
      .catch(() => { setPlans([]); setLoadFailed(true); });
  }, []);

  const summary = useMemo(() => ({
    plans: plans?.length || 0,
    openWindows: plans?.filter((plan) => plan.status === "window-open").length || 0,
    recordings: plans?.reduce((total, plan) => total + (plan.recordings_count || 0), 0) || 0
  }), [plans]);

  return (
    <div className="min-h-screen bg-background">
      <AppHeader />
      <main className="mx-auto max-w-6xl px-5 py-10 sm:px-8" data-testid="activation-dashboard">
        <div className="mb-8 flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
          <div>
            <p className="mb-2 text-xs uppercase tracking-[0.2em] text-primary">My VoiceMatrix journey</p>
            <h1 className="font-serif text-4xl tracking-tight">My Activations</h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">Your verified activation purchases, voice check-ins, and personalised sound-therapy journey in one dashboard.</p>
          </div>
          <Link to="/app"><Button variant="outline" className="w-fit rounded-full">Main dashboard <ArrowRight size={15} /></Button></Link>
        </div>

        {paymentReturn && (
          <section className="mb-8 rounded-2xl border border-primary/30 bg-primary/[0.055] p-5" data-testid="razorpay-return-status">
            <div className="flex items-start gap-3">
              <ShieldCheck className="mt-0.5 shrink-0 text-primary" size={21} />
              <div>
                <h2 className="font-medium">Razorpay return received</h2>
                <p className="mt-1 text-sm leading-6 text-muted-foreground">
                  {plans === null
                    ? "Checking your account for a verified activation purchase…"
                    : plans.length
                      ? "Your verified purchase is shown below. A return URL alone never unlocks a programme or private audio."
                      : "No verified activation purchase is visible yet. A payment return by itself does not unlock access; the verified purchase must first appear in your account."}
                </p>
              </div>
            </div>
          </section>
        )}

        <section aria-label="Activation summary" className="mb-8 grid grid-cols-3 gap-3">
          <Summary label="Activations" value={plans === null ? "—" : summary.plans} />
          <Summary label="Open check-ins" value={plans === null ? "—" : summary.openWindows} />
          <Summary label="Voice recordings" value={plans === null ? "—" : summary.recordings} />
        </section>

        {plans === null ? (
          <div className="grid place-items-center rounded-2xl border border-border bg-card py-16"><Loader2 className="animate-spin text-primary" /></div>
        ) : plans.length === 0 ? (
          <section className="mb-12 rounded-2xl border border-dashed border-border bg-card p-8 text-center" data-testid="activation-purchases-empty">
            <Clock3 className="mx-auto mb-4 text-muted-foreground" size={30} />
            <h2 className="font-serif text-2xl">No verified activation purchase yet</h2>
            <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-muted-foreground">
              {loadFailed ? "Your activation dashboard could not be loaded. Please try again shortly." : "Your purchased activation will appear here after payment verification. Personalised audio remains locked until administrator approval."}
            </p>
            <Link to="/products/astro" className="mt-5 inline-block"><Button variant="outline" className="rounded-full">View activation details</Button></Link>
          </section>
        ) : (
          <section aria-labelledby="purchased-activations-title" className="mb-12">
            <div className="mb-5 flex items-end justify-between gap-4">
              <div><p className="text-[10px] uppercase tracking-[0.2em] text-primary">Verified purchases</p><h2 id="purchased-activations-title" className="mt-1 font-serif text-2xl">Your activation programmes</h2></div>
              <p className="hidden text-xs text-muted-foreground sm:block">Payment verification is separate from programme approval.</p>
            </div>
            <div className="space-y-5" data-testid="activation-purchases-list">
              {plans.map((plan) => <ActivationCard key={plan.purchase_id} plan={plan} />)}
            </div>
          </section>
        )}

        <section id="personal-sound-therapy" className="scroll-mt-24" aria-label="Personalised sound therapy">
          <ProgrammeRecommendationPreview />
        </section>
      </main>
    </div>
  );
}

function Summary({ label, value }) {
  return <div className="rounded-xl border border-border bg-card p-4 sm:p-5"><p className="font-serif text-2xl text-primary sm:text-3xl">{value}</p><p className="mt-1 text-[10px] uppercase tracking-[0.14em] text-muted-foreground sm:text-xs">{label}</p></div>;
}

function ActivationCard({ plan }) {
  const product = productDetails(plan);
  return (
    <article className="overflow-hidden rounded-2xl border border-border bg-card" data-testid={`activation-purchase-${plan.product_id}`}>
      <div className="flex flex-col justify-between gap-5 border-b border-border p-6 sm:flex-row sm:items-start">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full border border-primary/30 bg-primary/10 px-2.5 py-1 text-[10px] uppercase tracking-[0.14em] text-primary"><CheckCircle2 size={12} /> Verified purchase record</span>
          <h3 className="mt-3 font-serif text-2xl">{product.title}</h3>
          <p className="mt-1 text-sm text-primary">{product.theme}</p>
          <p className="mt-2 text-xs text-muted-foreground">{product.subtitle}</p>
        </div>
        <div className="shrink-0 sm:text-right"><p className="font-serif text-4xl text-primary">{plan.plan_days}</p><p className="text-[10px] uppercase tracking-[0.18em] text-muted-foreground">Programme days</p></div>
      </div>
      <div className="grid gap-5 p-6 md:grid-cols-[0.85fr_1.15fr]">
        <div>
          <h4 className="mb-3 flex items-center gap-2 text-sm font-medium"><Sparkles size={15} className="text-primary" /> Purchase details</h4>
          <dl className="space-y-3 text-sm">
            <Detail label="Current status" value={title(plan.status)} />
            <Detail label="Starts" value={dateLabel(plan.starts_on)} />
            <Detail label="Valid until" value={dateLabel(plan.expires_on)} />
            <Detail label="Voice recordings" value={`${plan.recordings_count || 0} received`} />
          </dl>
        </div>
        <div>
          <h4 className="mb-3 flex items-center gap-2 text-sm font-medium"><CalendarDays size={15} className="text-primary" /> Voice check-in windows</h4>
          <div className="space-y-2">
            {(plan.windows || []).map((window) => (
              <div key={window.day} className="flex flex-col justify-between gap-1 rounded-lg border border-border bg-secondary/25 px-3 py-2.5 text-xs sm:flex-row sm:items-center" data-testid={`checkin-day-${window.day}`}>
                <span className="font-medium">Day {window.day} · {title(window.state)}</span>
                <span className="text-muted-foreground">{dateLabel(window.opens_at)} – {dateLabel(window.closes_at)}</span>
              </div>
            ))}
            {!plan.windows?.length && <p className="text-xs text-muted-foreground">Check-in windows will appear from the verified purchase schedule.</p>}
          </div>
          <p className="mt-3 flex items-start gap-2 text-xs leading-5 text-muted-foreground"><Mic size={14} className="mt-0.5 shrink-0 text-primary" /> Recording availability follows the verified check-in schedule. This purchase does not bypass personalised programme approval.</p>
        </div>
      </div>
    </article>
  );
}

function Detail({ label, value }) {
  return <div className="flex items-center justify-between gap-4 border-b border-border/70 pb-2"><dt className="text-muted-foreground">{label}</dt><dd className="text-right">{value}</dd></div>;
}
