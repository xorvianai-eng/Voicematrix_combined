import { motion } from "framer-motion";
import { ArrowRight, CheckCircle2, Target } from "lucide-react";
import { Button } from "@/components/ui/button";
import ActivationArtwork from "@/components/ActivationArtwork";

export default function ActivationTrack({ track, trackIndex }) {
  const titleId = `activation-${track.key}-title`;

  return (
    <motion.section
      id={`activation-${track.key}`}
      aria-labelledby={titleId}
      data-testid={`activation-track-${track.key}`}
      initial={{ opacity: 0, y: 22 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.08 }}
      transition={{ duration: 0.5, delay: Math.min(trackIndex * 0.04, 0.16) }}
      className="mb-20 scroll-mt-24"
    >
      <div className="mb-6 flex flex-col gap-3 border-t border-border pt-6 sm:flex-row sm:items-end sm:justify-between">
        <div className="min-w-0">
          <p className="mb-2 text-[10px] uppercase tracking-[0.28em] text-primary/75">Activation {String(trackIndex + 1).padStart(2, "0")}</p>
          <h2 id={titleId} className="font-serif text-2xl tracking-tight sm:text-3xl">{track.title}</h2>
          <p className="mt-1 text-sm leading-6 text-muted-foreground">{track.subtitle}</p>
        </div>
        <p className="shrink-0 text-[10px] uppercase tracking-[0.22em] text-muted-foreground">30 · 60 · 90 days</p>
      </div>

      <div className="grid grid-cols-1 items-stretch gap-5 md:grid-cols-3">
        {track.tiers.map((tier, tierIndex) => (
          <motion.article
            key={tier.name}
            data-testid={`activation-card-${track.key}-${tier.name.toLowerCase()}`}
            initial={{ opacity: 0, y: 14 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.12 }}
            transition={{ duration: 0.4, delay: tierIndex * 0.07 }}
            className={`group relative flex min-w-0 flex-col overflow-hidden rounded-2xl border bg-card transition-[transform,border-color,box-shadow] duration-300 hover:-translate-y-1 hover:border-primary/45 hover:shadow-[0_20px_55px_rgba(0,0,0,0.22)] ${tier.popular ? "border-primary/80 bg-primary/[0.035]" : "border-border"}`}
          >
            {tier.popular && (
              <span className="absolute right-4 top-4 z-10 rounded-full bg-primary px-3 py-1 text-[9px] font-semibold uppercase tracking-[0.2em] text-primary-foreground shadow-sm">Most popular</span>
            )}

            <ActivationArtwork track={track.artwork} tier={tier} tierIndex={tierIndex} />

            <div className="flex min-w-0 flex-1 flex-col p-6">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <h3 className="font-serif text-2xl">{tier.name}</h3>
                  <p className="mt-1 text-[10px] uppercase tracking-[0.2em] text-muted-foreground">{tier.duration}</p>
                </div>
                <span className="pt-1 text-[9px] uppercase tracking-[0.2em] text-primary/60">Level 0{tierIndex + 1}</span>
              </div>

              <p className="mt-5 min-h-12 text-sm font-medium leading-6 text-primary">{tier.theme}</p>
              <p className="mb-6 mt-2 font-serif text-3xl">{tier.price}</p>

              <ul className="mb-6 flex-1 space-y-3">
                {tier.features.map((feature) => (
                  <li key={feature} className="flex items-start text-sm leading-5 text-muted-foreground">
                    <CheckCircle2 size={15} className="mr-2.5 mt-0.5 shrink-0 text-primary" strokeWidth={1.8} />
                    <span>{feature}</span>
                  </li>
                ))}
              </ul>

              <div className="mb-6 rounded-xl border border-border/80 bg-secondary/35 p-4">
                <div className="mb-2 flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[0.18em] text-primary">
                  <Target size={13} strokeWidth={1.7} /> The Aim
                </div>
                <p className="text-sm leading-6 text-muted-foreground">{tier.aim}</p>
              </div>

              {tier.href ? (
                <Button asChild className="mt-auto h-11 w-full rounded-full bg-primary font-semibold text-primary-foreground shadow-none hover:bg-primary/85">
                  <a href={tier.href} target="_blank" rel="noopener noreferrer" aria-label={`Buy ${track.title} — ${tier.name}`} data-testid={`activation-buy-${track.key}-${tier.name.toLowerCase()}`}>
                    Buy <ArrowRight size={15} strokeWidth={1.6} />
                  </a>
                </Button>
              ) : (
                <Button disabled className="mt-auto h-11 w-full rounded-full bg-secondary font-semibold text-muted-foreground cursor-not-allowed" aria-label={`${track.title} — ${tier.name} payments coming soon`} data-testid={`activation-buy-${track.key}-${tier.name.toLowerCase()}`}>
                  Payments launching soon
                </Button>
              )}
            </div>
          </motion.article>
        ))}
      </div>
    </motion.section>
  );
}
