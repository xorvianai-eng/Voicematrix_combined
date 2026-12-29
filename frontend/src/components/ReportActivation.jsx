import ActivationTrack from "@/components/ActivationTrack";
import { activationForReport, activationTracks } from "@/data/astroActivations";

export default function ReportActivation({ reportType }) {
  const track = activationForReport(reportType);
  if (!track) return null;

  return (
    <section
      aria-label={`${track.title} for the ${reportType} report`}
      className="mt-16 print:hidden"
      data-testid={`report-activation-${reportType}`}
      data-activation-key={track.key}
    >
      <div className="mb-7 max-w-2xl">
        <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-primary">Your report-specific activation</p>
        <h2 className="mt-2 font-serif text-2xl tracking-tight sm:text-3xl">Continue with your {reportType} protocol</h2>
        <p className="mt-2 text-sm leading-6 text-muted-foreground">Only the activation family associated with this report is shown below. Choose Prarambh, Shakti, or Siddhi.</p>
      </div>
      <ActivationTrack track={track} trackIndex={activationTracks.indexOf(track)} />
    </section>
  );
}
