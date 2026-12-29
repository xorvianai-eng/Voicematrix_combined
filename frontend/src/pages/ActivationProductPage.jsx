import { Link } from "react-router-dom";
import { ArrowLeft, Sparkles } from "lucide-react";
import ActivationTrack from "@/components/ActivationTrack";
import { activationForReport, activationTracks } from "@/data/astroActivations";

export default function ActivationProductPage({ trackKey }) {
  const track = activationForReport(trackKey);
  if (!track) return null;

  return (
    <div className="mx-auto max-w-7xl px-5 py-24 sm:px-8">
      <Link to="/products/astro" className="mb-10 inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary">
        <ArrowLeft size={16} strokeWidth={1.5} /> Back to Astro Reports & Activations
      </Link>
      <div className="mb-12 max-w-2xl">
        <span className="inline-flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-primary"><Sparkles size={13} strokeWidth={1.5} /> Standalone activation</span>
        <h1 className="mb-4 mt-3 font-serif text-4xl tracking-tight sm:text-5xl">{track.title}</h1>
        <p className="leading-relaxed text-muted-foreground">This dedicated page contains only the Nakshatra Prime protocols. Choose the 30, 60, or 90-day programme.</p>
      </div>
      <ActivationTrack track={track} trackIndex={activationTracks.indexOf(track)} />
    </div>
  );
}
