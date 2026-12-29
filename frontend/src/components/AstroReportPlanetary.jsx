import { useState } from "react";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Download, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { downloadAstroPdf } from "@/lib/astro";
import {
  Panel, ScoreRing, Spectrum, NoteWheel, StatusDonut, StrengthBars, StatusPill, vizColor,
} from "@/components/viz/ReportViz";
import RemedyCrossSell from "@/components/RemedyCrossSell";
import ReportActivation from "@/components/ReportActivation";
import { PlanetarySections } from "@/components/planetary/PlanetarySections";
import "@/career.css";

const NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];

export default function AstroReportPlanetary({ scanId, report, grid }) {
  const [pdfLoading, setPdfLoading] = useState(false);
  const exec = report.executive_summary || {};
  const overall = exec.overall_score ?? 0;
  const breakdown = exec.planetary_health_summary || {};
  const profile = report.profile_at_a_glance || [];
  const detailed = report.detailed_planets || [];
  const bodySystems = report.health_mapping?.body_systems || [];

  const spectrum = profile.map((p) => ({ name: p.planet, value: p.score }));
  const octave5 = grid?.["5"] || [];
  const noteWheel = NOTES.map((nt) => {
    const cell = octave5.find((c) => c.note === nt);
    return { note: nt, value: cell ? Math.round(cell.hits) : 0 };
  });

  const doPdf = async () => {
    setPdfLoading(true);
    try { await downloadAstroPdf(scanId, "planetary"); }
    catch { toast.error("Could not generate PDF."); }
    finally { setPdfLoading(false); }
  };

  return (
    <div className="space-y-6" data-testid="astro-report-planetary">
      <div className="flex items-start justify-between flex-wrap gap-3">
        <div>
          <h2 className="text-2xl tracking-tight text-slate-50" style={{ fontFamily: "Outfit, sans-serif" }}>{report.report_title}</h2>
          <p className="text-sm text-slate-400">{report.subtitle}</p>
        </div>
        <Button onClick={doPdf} disabled={pdfLoading} className="rounded-full bg-cyan-400/10 text-cyan-300 border border-cyan-400/30 hover:bg-cyan-400/20" data-testid="astro-pdf-planetary">
          {pdfLoading ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} strokeWidth={1.5} />} Download PDF
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Panel title="Overall vitality" className="flex flex-col items-center justify-center gap-4">
          <ScoreRing value={overall} label="vitality" />
          <StatusDonut breakdown={breakdown} />
        </Panel>
        <Panel title="Planetary spectrum" className="lg:col-span-2">
          <Spectrum data={spectrum} color="#FBBF24" />
        </Panel>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Panel title="Octave-5 note wheel"><NoteWheel data={noteWheel} color="#FBBF24" /></Panel>
        <Panel title="Planetary strength"><StrengthBars rows={profile.map((p) => ({ name: p.planet, score: p.score, status: p.status }))} /></Panel>
      </div>

      {bodySystems.length > 0 && (
        <Panel title="Body-system mapping">
          <StrengthBars rows={bodySystems.map((b) => ({ name: b.system, score: Math.round(b.score) }))} />
        </Panel>
      )}

      <RemedyCrossSell keywords={["Full Astro-Planet", "Starter Planet", "Complete VoiceStrology"]} />

      <div className="career-shell career-app">
        <PlanetarySections report={report} />
      </div>
      <div className="career-shell career-app"><ReportActivation reportType="planetary" /></div>
    </div>
  );
}
