import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { vizColor } from '@/components/viz/ReportViz';

const tip = { background: 'rgba(10,11,13,.96)', border: '1px solid #262A31', borderRadius: 8, color: '#FBFBFB', fontSize: 12 };
const axis = { fill: '#9A9AAB', fontSize: 10 };
const pal = ['#FF9E40', '#5FA8C7', '#8B7CF6', '#4FC3A1', '#D9A24A', '#D85C46', '#B088D9'];

export function VisualPanel({ eyebrow = 'VISUAL ANALYSIS', title, children, className = '' }) {
  return <section className={`panel visual-panel ${className}`}><div className="visual-panel-heading"><span>{eyebrow}</span><h3>{title}</h3></div>{children}</section>;
}

export function ElementBars({ report, height = 260 }) {
  const el = report?.elements_balance?.elements || [];
  const data = el.map((e) => ({ name: e.element, score: Number(e.score || 0) }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={80} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tip} formatter={(v) => [`${Number(v).toFixed(1)}%`, 'Element']} />
    <Bar dataKey="score" barSize={19} radius={[0, 5, 5, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#FBFBFB', fontSize: 10, formatter: (v) => `${Number(v).toFixed(1)}%` }}>
      {data.map((_, i) => <Cell key={i} fill={pal[i % pal.length]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function ChakraBars({ report, height = 260 }) {
  const ch = report?.chakra_balance || [];
  const data = ch.map((c) => ({ name: c.chakra, score: Number(c.score || 0) }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={120} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tip} formatter={(v) => [`${Number(v).toFixed(1)}%`, 'Chakra']} />
    <Bar dataKey="score" barSize={19} radius={[0, 5, 5, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#FBFBFB', fontSize: 10, formatter: (v) => `${Number(v).toFixed(1)}%` }}>
      {data.map((_, i) => <Cell key={i} fill={pal[i % pal.length]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function PlanetarySummaryBars({ report, height = 300 }) {
  const ps = report?.planetary_summary?.planet_scores || [];
  const data = ps.map((p) => ({ name: p.planet, score: Number(p.avg_score || 0) }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={90} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tip} formatter={(v) => [`${Number(v).toFixed(1)}%`, 'Avg score']} />
    <Bar dataKey="score" barSize={19} radius={[0, 5, 5, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#FBFBFB', fontSize: 10, formatter: (v) => `${Number(v).toFixed(1)}%` }}>
      {data.map((_, i) => <Cell key={i} fill={pal[i % pal.length]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function StatusPie({ report, height = 280 }) {
  const b = report?.executive_summary?.breakdown || {};
  const data = [
    { name: 'EXALTED', value: b.exalted || 0 },
    { name: 'NORMAL', value: b.normal || 0 },
    { name: 'MALEFIC', value: b.malefic || 0 },
    { name: 'INACTIVE', value: b.inactive || 0 },
  ].filter((d) => d.value > 0);
  if (!data.length) return <p className="visual-empty">No status data</p>;
  return <ResponsiveContainer width="100%" height={height}><PieChart>
    <Pie data={data} dataKey="value" nameKey="name" innerRadius={62} outerRadius={96} paddingAngle={3} stroke="#0A0B0D" strokeWidth={2} isAnimationActive={false} label={{ fill: '#FBFBFB', fontSize: 10 }}>
      {data.map((d) => <Cell key={d.name} fill={vizColor(d.name)} />)}
    </Pie>
    <Tooltip contentStyle={tip} />
    <Legend wrapperStyle={{ color: '#B8BCC4', fontSize: 10 }} />
  </PieChart></ResponsiveContainer>;
}