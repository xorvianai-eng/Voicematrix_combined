import { Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { CategoryRadar, StatusDonut, vizColor } from '@/components/viz/ReportViz';
import { reportAnalysis, reportCategories, reportConcerns, reportPoints } from '@/lib/report';

const ORANGE = '#FF9E40';
const CYAN = '#5FA8C7';
const GRID = '#262A31';
const tooltipStyle = { background: '#121316', border: '1px solid #262A31', borderRadius: 8, color: '#FBFBFB', fontSize: 12 };
const axisTick = { fill: '#9A9AAB', fontSize: 10, fontFamily: 'JetBrains Mono, monospace' };

export function ReportVisualPanel({ eyebrow, title, children, className = '' }) {
  return <section className={`visual-panel ${className}`}><div className="visual-panel-heading"><span>{eyebrow}</span><h3>{title}</h3></div>{children}</section>;
}

export function ReportCategoryBars({ type, report }) {
  const categories = reportCategories(type, report);
  if (categories.length > 1 && categories.length <= 6) {
    return <div className="chart-box"><ResponsiveContainer width="100%" height={280}><BarChart data={categories} layout="vertical" margin={{ left: 18, right: 28 }}>
      <CartesianGrid stroke={GRID} horizontal={false} /><XAxis type="number" domain={[0, 100]} tick={axisTick} /><YAxis type="category" dataKey="label" width={92} tick={axisTick} />
      <Tooltip contentStyle={tooltipStyle} /><Bar dataKey="score" name="Average score" fill={ORANGE} radius={[0, 5, 5, 0]} label={{ position: 'right', fill: '#FBFBFB', fontSize: 10, formatter: (value) => `${value}%` }} />
    </BarChart></ResponsiveContainer></div>;
  }
  return <ReportStrengthLadder type={type} report={report} compact />;
}

export function ReportCategoryRadar({ type, report }) {
  const categories = reportCategories(type, report);
  if (categories.length < 3) return <ReportCategoryBars type={type} report={report} />;
  return <CategoryRadar data={categories.map((item) => ({ name: item.label, score: item.score }))} color={ORANGE} />;
}

export function ReportStatusComposition({ type, report }) {
  const analysis = reportAnalysis(type, report);
  const data = Object.entries(analysis.status_breakdown).filter(([, value]) => value > 0).map(([name, value]) => ({ name, value }));
  const total = data.reduce((sum, item) => sum + item.value, 0);
  return <div className="status-pie-wrap"><ResponsiveContainer width="100%" height={245}><PieChart><Pie data={data} dataKey="value" nameKey="name" innerRadius={62} outerRadius={91} paddingAngle={3} stroke="none">
    {data.map((item) => <Cell key={item.name} fill={vizColor(item.name)} />)}
  </Pie><Tooltip contentStyle={tooltipStyle} /></PieChart></ResponsiveContainer><div className="pie-center-label"><strong>{total}</strong><span>readings</span></div><div className="pie-status-legend">{data.map((item) => <span key={item.name}><i style={{ background: vizColor(item.name) }} />{item.name} · {item.value}</span>)}</div></div>;
}

export function ReportScoreMatrix({ type, report }) {
  const data = reportPoints(type, report);
  return <div className="chart-box"><ResponsiveContainer width="100%" height={330}><BarChart data={data} margin={{ top: 16, right: 12, bottom: 18, left: -12 }}>
    <CartesianGrid stroke={GRID} vertical={false} /><XAxis dataKey="name" tick={axisTick} interval={0} angle={-32} textAnchor="end" height={74} /><YAxis domain={[0, 100]} tick={axisTick} />
    <Tooltip contentStyle={tooltipStyle} /><ReferenceLine y={85} stroke={ORANGE} strokeDasharray="4 4" /><ReferenceLine y={70} stroke={CYAN} strokeDasharray="4 4" /><ReferenceLine y={50} stroke="#D85C46" strokeDasharray="4 4" />
    <Bar dataKey="score" name="Score" radius={[4, 4, 0, 0]}>{data.map((item) => <Cell key={item.name} fill={vizColor(item.status)} />)}</Bar>
  </BarChart></ResponsiveContainer></div>;
}

export function ReportConcernGap({ type, report }) {
  const data = reportConcerns(type, report).slice(0, 7).map((item) => ({ name: item.nakshatra || item.planet, Current: Number(item.current_score || 0), Target: Number(item.target_score || 70) }));
  if (!data.length) return <div className="visual-empty">No priority concerns were generated for this sample.</div>;
  return <div className="chart-box"><ResponsiveContainer width="100%" height={280}><BarChart data={data} layout="vertical" margin={{ left: 20, right: 16 }}>
    <CartesianGrid stroke={GRID} horizontal={false} /><XAxis type="number" domain={[0, 100]} tick={axisTick} /><YAxis type="category" dataKey="name" width={92} tick={axisTick} /><Tooltip contentStyle={tooltipStyle} />
    <Bar dataKey="Current" fill="#D85C46" radius={[0, 4, 4, 0]} /><Bar dataKey="Target" fill={CYAN} radius={[0, 4, 4, 0]} />
  </BarChart></ResponsiveContainer></div>;
}

export function ReportStrengthLadder({ type, report, compact = false }) {
  const data = reportPoints(type, report).slice().sort((a, b) => b.score - a.score).slice(0, compact ? 6 : 10);
  return <div className="chart-box"><ResponsiveContainer width="100%" height={compact ? 280 : 330}><BarChart data={data} layout="vertical" margin={{ left: 20, right: 35 }}>
    <CartesianGrid stroke={GRID} horizontal={false} /><XAxis type="number" domain={[0, 100]} tick={axisTick} /><YAxis type="category" dataKey="name" width={100} tick={axisTick} /><Tooltip contentStyle={tooltipStyle} />
    <Bar dataKey="score" name="Score" radius={[0, 5, 5, 0]} label={{ position: 'right', fill: '#FBFBFB', fontSize: 10, formatter: (value) => `${value}%` }}>{data.map((item) => <Cell key={item.name} fill={vizColor(item.status)} />)}</Bar>
  </BarChart></ResponsiveContainer></div>;
}

export function ReportTargetTrajectory({ type, report }) {
  const score = reportAnalysis(type, report).overall_score;
  const data = [
    { stage: 'Measured baseline', score },
    { stage: 'Month 2 target', score: Math.min(100, Number((score * 1.2).toFixed(1))) },
    { stage: 'Month 3 target', score: Math.min(100, Number((score * 1.3).toFixed(1))) },
  ];
  return <><div className="chart-box"><ResponsiveContainer width="100%" height={250}><LineChart data={data} margin={{ top: 20, right: 28, left: -8, bottom: 10 }}>
    <CartesianGrid stroke={GRID} /><XAxis dataKey="stage" tick={axisTick} /><YAxis domain={[0, 100]} tick={axisTick} /><Tooltip contentStyle={tooltipStyle} />
    <Line type="monotone" dataKey="score" stroke={ORANGE} strokeWidth={3} dot={{ r: 5, fill: ORANGE }} label={{ position: 'top', fill: '#FBFBFB', fontSize: 10, formatter: (value) => `${value}%` }} />
  </LineChart></ResponsiveContainer></div><p className="visual-method-note">Targets are goals from the report protocol, not measured future outcomes.</p></>;
}

export function ReportSectionVisual({ type, report, sectionKey }) {
  if (/categories|voice_reveals/.test(sectionKey)) return <ReportVisualPanel eyebrow="CATEGORY INTELLIGENCE" title="Category balance"><ReportCategoryRadar type={type} report={report} /></ReportVisualPanel>;
  if (/analysis$|executive_summary|profile_at_a_glance/.test(sectionKey)) return <ReportVisualPanel eyebrow="SIGNAL MATRIX" title="Every generated reading"><ReportScoreMatrix type={type} report={report} /></ReportVisualPanel>;
  if (/concern|dosha|root_cause|predispositions/.test(sectionKey)) return <ReportVisualPanel eyebrow="ACTIVATION PRIORITIES" title="Current-to-target gaps"><ReportConcernGap type={type} report={report} /></ReportVisualPanel>;
  if (/strength|superpowers/.test(sectionKey)) return <ReportVisualPanel eyebrow="STRENGTH LADDER" title="Strongest available signals"><ReportStrengthLadder type={type} report={report} /></ReportVisualPanel>;
  if (/success|conclusion/.test(sectionKey)) return <ReportVisualPanel eyebrow="TARGET MODEL" title="Improvement trajectory"><ReportTargetTrajectory type={type} report={report} /></ReportVisualPanel>;
  return null;
}
