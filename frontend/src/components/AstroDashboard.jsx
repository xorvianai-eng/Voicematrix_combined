import { useState } from "react";
import { motion } from "framer-motion";
import api from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Download, Loader2, Info } from "lucide-react";
import { toast } from "sonner";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Cell, Tooltip,
  RadarChart, PolarGrid, PolarAngleAxis, Radar, RadialBarChart, RadialBar,
} from "recharts";

const STATUS_COLOR = { exalted: "#D4AF37", normal: "#5B8C6E", afflicted: "#C98A3C", depleted: "#5A6B60" };
const STATUS_LABEL = { exalted: "Exalted", normal: "Normal", afflicted: "Afflicted", depleted: "Depleted" };

export default function AstroDashboard({ report }) {
  const [pdfLoading, setPdfLoading] = useState(false);
  const planetData = report.planets.map((p) => ({ name: p.name, score: p.score, status: p.status }));
  const overall = report.overall_score;
  const overallColor = overall >= 60 ? "#D4AF37" : overall >= 30 ? "#C98A3C" : "#5A6B60";

  const downloadPdf = async () => {
    setPdfLoading(true);
    try {
      const res = await api.get(`/astro/report/${report.scan_id}/pdf`, { responseType: "blob" });
      const url = URL.createObjectURL(res.data);
      const a = document.createElement("a");
      a.href = url; a.download = "voicematrix-astro-report.pdf"; a.click();
      URL.revokeObjectURL(url);
    } catch { toast.error("Could not generate PDF."); }
    finally { setPdfLoading(false); }
  };

  return (
    <div className="space-y-8" data-testid="astro-dashboard">
      <div className="flex justify-end">
        <Button onClick={downloadPdf} disabled={pdfLoading} variant="outline" className="rounded-full border-border" data-testid="astro-pdf-btn">
          {pdfLoading ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} strokeWidth={1.5} />} Download PDF
        </Button>
      </div>
      {report.mapping_note && (
        <div className="flex items-start gap-3 rounded-xl border border-border bg-muted/40 p-4 text-xs text-muted-foreground" data-testid="astro-mapping-note">
          <Info size={15} className="text-primary shrink-0 mt-0.5" strokeWidth={1.5} /> {report.mapping_note}
        </div>
      )}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Overall gauge */}
        <div className="rounded-2xl border border-border bg-card p-6 flex flex-col items-center justify-center">
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-2">Overall frequency</p>
          <div className="relative h-48 w-48">
            <ResponsiveContainer width="100%" height="100%">
              <RadialBarChart innerRadius="72%" outerRadius="100%" data={[{ v: overall, fill: overallColor }]} startAngle={90} endAngle={-270}>
                <RadialBar background={{ fill: "#1a231d" }} dataKey="v" cornerRadius={20} />
              </RadialBarChart>
            </ResponsiveContainer>
            <div className="absolute inset-0 grid place-items-center">
              <div className="text-center">
                <span className="font-serif text-4xl" style={{ color: overallColor }}>{overall}</span>
                <span className="block text-[10px] uppercase tracking-widest text-muted-foreground">/ 100</span>
              </div>
            </div>
          </div>
          <div className="flex gap-3 mt-4 flex-wrap justify-center">
            {Object.entries(report.breakdown).map(([k, v]) => (
              <div key={k} className="flex items-center gap-1.5 text-xs text-muted-foreground">
                <span className="h-2.5 w-2.5 rounded-full" style={{ background: STATUS_COLOR[k] }} /> {v} {STATUS_LABEL[k]}
              </div>
            ))}
          </div>
        </div>

        {/* Planet bars */}
        <div className="lg:col-span-2 rounded-2xl border border-border bg-card p-6">
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-4">Planetary strength</p>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={planetData} margin={{ left: -18 }}>
              <XAxis dataKey="name" tick={{ fill: "#8A998F", fontSize: 11 }} axisLine={false} tickLine={false} />
              <YAxis domain={[0, 100]} tick={{ fill: "#8A998F", fontSize: 11 }} axisLine={false} tickLine={false} />
              <Tooltip cursor={{ fill: "#ffffff08" }} contentStyle={{ background: "#111814", border: "1px solid #2A362D", borderRadius: 12, color: "#F0F4F1" }} />
              <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                {planetData.map((d, i) => <Cell key={i} fill={STATUS_COLOR[d.status]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Element radar + top nakshatras */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="rounded-2xl border border-border bg-card p-6">
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-4">Elemental balance</p>
          <ResponsiveContainer width="100%" height={260}>
            <RadarChart data={report.elements}>
              <PolarGrid stroke="#2A362D" />
              <PolarAngleAxis dataKey="element" tick={{ fill: "#C6D0C9", fontSize: 12 }} />
              <Radar dataKey="score" stroke="#D4AF37" fill="#D4AF37" fillOpacity={0.35} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
        <div className="rounded-2xl border border-border bg-card p-6">
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-4">Top Nakshatras</p>
          <div className="space-y-3">
            {report.nakshatras.slice(0, 6).map((n) => (
              <div key={n.name} data-testid={`nak-${n.name}`}>
                <div className="flex justify-between text-sm mb-1">
                  <span>{n.name} <span className="text-xs text-muted-foreground">· {n.ruler}</span></span>
                  <span style={{ color: STATUS_COLOR[n.status] }}>{n.score}</span>
                </div>
                <div className="h-2 rounded-full bg-secondary overflow-hidden">
                  <div className="h-full rounded-full" style={{ width: `${n.score}%`, background: STATUS_COLOR[n.status] }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Planet detail cards */}
      <div>
        <h3 className="font-serif text-2xl mb-4">Your nine planets</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {report.planets.map((p, i) => (
            <motion.div key={p.name} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.04 }}
              className="rounded-2xl border border-border bg-card p-5" data-testid={`planet-${p.name}`}>
              <div className="flex items-center justify-between mb-2">
                <span className="font-serif text-xl">{p.name}</span>
                <span className="text-[10px] px-2 py-0.5 rounded-full" style={{ background: STATUS_COLOR[p.status] + "22", color: STATUS_COLOR[p.status] }}>{STATUS_LABEL[p.status]} · {p.score}</span>
              </div>
              <p className="text-xs text-muted-foreground mb-3">{p.archetype} · {p.element}{p.hz ? ` · ${p.hz} Hz` : ""}</p>
              <div className="h-1.5 rounded-full bg-secondary overflow-hidden mb-3">
                <div className="h-full rounded-full" style={{ width: `${p.score}%`, background: STATUS_COLOR[p.status] }} />
              </div>
              <div className="text-xs text-muted-foreground space-y-1">
                <p><span className="text-secondary-foreground">Remedy:</span> {p.gemstone} · {p.colour}</p>
                <p><span className="text-secondary-foreground">Mantra:</span> {p.mantra}</p>
                <p><span className="text-secondary-foreground">Diet:</span> {p.diet.join(", ")}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>

      <p className="text-xs text-muted-foreground leading-relaxed border-t border-border pt-6">{report.disclaimer}</p>
    </div>
  );
}
