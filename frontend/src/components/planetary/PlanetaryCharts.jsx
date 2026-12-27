import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { CategoryRadar, StatusDonut } from '@/components/viz/ReportViz';

const tooltipStyle = { background: 'rgba(10,11,13,.96)', border: '1px solid #262A31', borderRadius: 8, color: '#FBFBFB', fontSize: 12 };
const axis = { fill: '#9A9AAB', fontSize: 10 };
const palette = ['#FF9E40', '#5FA8C7', '#8B7CF6', '#4FC3A1', '#D9A24A', '#D85C46', '#B088D9'];
const statusColor = (s) => ({
  EXALTED: '#FF9E40', NORMAL: '#5FA8C7', AFFLICTED: '#D9A24A',
  WEAK: '#E8853A', DEPLETED: '#D85C46', MALEFIC: '#D85C46', INACTIVE: '#69707A',
}[s] || '#5FA8C7');

export function VisualPanel({ eyebrow = 'VISUAL ANALYSIS', title, children, className = '' }) {
  return <section className={`panel visual-panel ${className}`}><div className="visual-panel-heading"><span>{eyebrow}</span><h3>{title}</h3></div>{children}</section>;
}

export function PlanetaryStatusDistribution({ summary }) {
  return <div className="career-status-donut" aria-label="Planetary status distribution"><StatusDonut breakdown={summary} /></div>;
}

export function PlanetaryElementChart({ data }) {
  const radarData = data.map((item) => ({ name: item.label, score: item.score }));
  return <div className="chart-box" aria-label="Planetary element scores"><CategoryRadar data={radarData} color="#FF9E40" /></div>;
}

export function ElementBars({ report, height = 280 }) {
  const detailed = report.detailed_planets || [];
  const elemOf = Object.fromEntries(detailed.map((d) => [d.planet, d.element || 'Space']));
  const profile = report.profile_at_a_glance || [];
  const buckets = {};
  profile.forEach((p) => {
    const el = elemOf[p.planet] || 'Space';
    if (!buckets[el]) buckets[el] = [];
    buckets[el].push(p.score);
  });
  const data = Object.entries(buckets).map(([el, scores]) => ({
    name: el,
    score: scores.reduce((a, b) => a + b, 0) / scores.length,
  }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 15, right: 46, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={102} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Element average']} cursor={{ fill: '#FF9E40', fillOpacity: 0.04 }} />
    <Bar dataKey="score" barSize={19} radius={[0, 5, 5, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#FBFBFB', fontSize: 10, formatter: (value) => `${Number(value).toFixed(1)}%` }}>
      {data.map((item, index) => <Cell key={item.name} fill={palette[index % palette.length]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function StatusCompositionPie({ report, height = 280 }) {
  const s = report.executive_summary?.planetary_health_summary || {};
  const data = [
    { name: 'EXALTED', value: s.exalted || 0 },
    { name: 'NORMAL', value: s.normal || 0 },
    { name: 'AFFLICTED', value: s.afflicted || 0 },
    { name: 'WEAK', value: s.weak || 0 },
    { name: 'DEPLETED', value: s.depleted || 0 },
  ].filter((d) => d.value > 0);
  if (!data.length) return <p className="visual-empty">No status readings available.</p>;
  return <div className="visual-pie-wrap"><ResponsiveContainer width="100%" height={height}><PieChart>
    <Pie data={data} dataKey="value" nameKey="name" innerRadius={68} outerRadius={98} paddingAngle={3} stroke="#0A0B0D" strokeWidth={2} isAnimationActive={false} label={{ fill: '#FBFBFB', fontSize: 10 }}>
      {data.map((item) => <Cell key={item.name} fill={statusColor(item.name)} />)}
    </Pie><Tooltip contentStyle={tooltipStyle} /><Legend wrapperStyle={{ color: '#B8BCC4', fontSize: 10 }} />
  </PieChart></ResponsiveContainer><div className="pie-center"><strong>{Number(report.executive_summary?.overall_score || 0).toFixed(1)}</strong><span>OVERALL</span></div></div>;
}

export function ScoreMatrixChart({ report, height = 360 }) {
  const data = (report.profile_at_a_glance || []).map((p) => ({ name: p.planet, score: p.score, status: p.status }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} ticks={[0, 25, 50, 70, 85, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={100} tick={{ ...axis, fill: '#B8BCC4' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Planet score']} cursor={{ fill: '#5FA8C7', fillOpacity: 0.04 }} />
    <ReferenceLine x={50} stroke="#69707A" strokeDasharray="4 4" /><ReferenceLine x={70} stroke="#69707A" strokeDasharray="4 4" /><ReferenceLine x={85} stroke="#69707A" strokeDasharray="4 4" />
    <Bar dataKey="score" barSize={18} radius={[0, 4, 4, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#B8BCC4', fontSize: 10, formatter: (value) => `${Number(value).toFixed(1)}%` }}>
      {data.map((item) => <Cell key={item.name} fill={statusColor(item.status)} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function ConcernGapChart({ report, height = 260 }) {
  const rows = (report.executive_summary?.most_afflicted_planets || []).filter((r) => r.planet && r.planet !== 'None');
  if (!rows.length) return <p className="visual-empty">No afflicted planets in this scan.</p>;
  const data = rows.map((r) => ({ name: r.planet, current: r.score, target: 70 }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 24, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} /><XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={110} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => `${Number(value).toFixed(1)}%`} /><Legend wrapperStyle={{ color: '#B8BCC4', fontSize: 10 }} />
    <Bar name="NORMAL target" dataKey="target" fill="#262A31" barSize={12} isAnimationActive={false} /><Bar name="Current" dataKey="current" fill="#D85C46" barSize={12} isAnimationActive={false} />
  </BarChart></ResponsiveContainer>;
}

export function BodySystemsChart({ report, height = 300 }) {
  const data = (report.health_mapping?.body_systems || []).map((b) => ({ name: b.system, score: b.score }));
  if (!data.length) return <p className="visual-empty">No body-system data in this scan.</p>;
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={140} tick={{ ...axis, fill: '#B8BCC4', fontSize: 9 }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}`, 'System score']} />
    <Bar dataKey="score" barSize={16} radius={[0, 4, 4, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#B8BCC4', fontSize: 9, formatter: (v) => `${Number(v).toFixed(1)}` }}>
      {data.map((item) => <Cell key={item.name} fill={item.score >= 70 ? '#FF9E40' : item.score >= 50 ? '#5FA8C7' : item.score >= 30 ? '#D9A24A' : '#D85C46'} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function BodyBlueprintChart({ report, height = 260 }) {
  const bp = report.health_mapping?.body_blueprint || {};
  const strengths = (bp.strength_areas || []).length;
  const vulns = (bp.vulnerability_areas || []).length;
  if (!strengths && !vulns) return <p className="visual-empty">No body blueprint entries.</p>;
  const data = [
    { name: `Strength · ${strengths}`, value: strengths },
    { name: `Vulnerability · ${vulns}`, value: vulns },
  ].filter((d) => d.value > 0);
  return <ResponsiveContainer width="100%" height={height}><PieChart>
    <Pie data={data} dataKey="value" nameKey="name" innerRadius={62} outerRadius={96} paddingAngle={3} stroke="#0A0B0D" strokeWidth={2} isAnimationActive={false} label={{ fill: '#FBFBFB', fontSize: 10 }}>
      {data.map((item, i) => <Cell key={item.name} fill={i === 0 ? '#5FA8C7' : '#D85C46'} />)}
    </Pie><Tooltip contentStyle={tooltipStyle} /><Legend wrapperStyle={{ color: '#B8BCC4', fontSize: 10 }} />
  </PieChart></ResponsiveContainer>;
}

export function DiseasePriorityChart({ report, height = 250 }) {
  const hp = report.disease_predispositions?.high_priority || [];
  if (!hp.length) return <p className="visual-empty">No high-priority planets in this scan.</p>;
  const data = hp.map((p) => ({ name: p.planet, actions: (p.preventive_actions || []).length }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} margin={{ left: 0, right: 12, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" vertical={false} />
    <XAxis dataKey="name" tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis allowDecimals={false} tick={axis} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [value, 'Preventive actions']} />
    <Bar dataKey="actions" barSize={38} radius={[4, 4, 0, 0]} isAnimationActive={false}>
      {data.map((item, idx) => <Cell key={item.name} fill={palette[idx % palette.length]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function KarmicChart({ report, height = 260 }) {
  const dosha = report.karmic_patterns?.dosha_analysis || [];
  const profile = report.profile_at_a_glance || [];
  const scoreOf = Object.fromEntries(profile.map((p) => [p.planet, p.score]));
  const data = dosha.flatMap((d) => (d.affected_planets || []).map((p) => ({
    name: p,
    score: scoreOf[p] || 0,
  })));
  if (!data.length) return <p className="visual-empty">No dosha entries in this scan.</p>;
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={110} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Dosha score']} />
    <Bar dataKey="score" barSize={20} radius={[0, 4, 4, 0]} isAnimationActive={false} fill="#D85C46" label={{ position: 'right', fill: '#B8BCC4', fontSize: 10, formatter: (v) => `${Number(v).toFixed(1)}%` }} />
  </BarChart></ResponsiveContainer>;
}

export function RemediesLoadChart({ report, height = 260 }) {
  const remedies = report.remedies || [];
  if (!remedies.length) return <p className="visual-empty">No remedies generated for this scan.</p>;
  const data = remedies.map((r) => ({
    name: `${r.planet} · ${r.status}`,
    count: ['sound_therapy', 'gemstone_therapy', 'dietary', 'lifestyle', 'color_aroma'].filter((k) => r[k]).length,
  }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" allowDecimals={false} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={140} tick={{ ...axis, fill: '#B8BCC4', fontSize: 9 }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [value, 'Remedy categories']} />
    <Bar dataKey="count" barSize={16} radius={[0, 4, 4, 0]} isAnimationActive={false} fill="#5FA8C7" label={{ position: 'right', fill: '#B8BCC4', fontSize: 10 }} />
  </BarChart></ResponsiveContainer>;
}

export function BalancingRoadmapChart({ report, height = 250 }) {
  const plan = report.balancing_plan || {};
  const data = Object.entries(plan).map(([k, p], i) => ({
    name: `Month ${i + 1}`,
    steps: Object.keys(p.daily_protocol || {}).length,
  }));
  if (!data.length) return <p className="visual-empty">No balancing plan entries.</p>;
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} margin={{ left: 0, right: 12, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" vertical={false} />
    <XAxis dataKey="name" tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis allowDecimals={false} tick={axis} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [value, 'Protocol steps']} />
    <Bar dataKey="steps" barSize={38} radius={[4, 4, 0, 0]} isAnimationActive={false}>
      {data.map((item, idx) => <Cell key={item.name} fill={palette[idx % palette.length]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function TargetTrajectory({ report, height = 260 }) {
  const baseline = Number(report.executive_summary?.overall_score || 0);
  const data = [
    { name: 'Baseline', score: baseline },
    { name: 'Month 1 target', score: Math.min(100, baseline * 1.1) },
    { name: 'Month 2 target', score: Math.min(100, baseline * 1.2) },
    { name: 'Month 3 target', score: Math.min(100, baseline * 1.3) },
  ];
  return <><ResponsiveContainer width="100%" height={height}><LineChart data={data} margin={{ left: 0, right: 24, top: 18, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" vertical={false} />
    <XAxis dataKey="name" tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis domain={[0, 100]} tick={axis} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Target / baseline']} />
    <Line type="monotone" dataKey="score" stroke="#FF9E40" strokeWidth={3} dot={{ r: 6, fill: '#FF9E40', stroke: '#0A0B0D', strokeWidth: 2 }} isAnimationActive={false} />
  </LineChart></ResponsiveContainer><p className="visual-footnote">Targets are goals from the balancing protocol, not measured future results.</p></>;
}

export function ArchetypeRankingChart({ report, height = 320 }) {
  const data = (report.detailed_planets || [])
    .filter((d) => d.archetype)
    .map((d) => ({ name: `${d.planet} · ${d.archetype}`, score: d.score, status: d.status }))
    .sort((a, b) => b.score - a.score);
  if (!data.length) return <p className="visual-empty">No archetype entries.</p>;
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={210} tick={{ ...axis, fill: '#B8BCC4', fontSize: 9 }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Archetype score']} />
    <Bar dataKey="score" barSize={16} radius={[0, 4, 4, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#B8BCC4', fontSize: 9, formatter: (v) => `${Number(v).toFixed(1)}%` }}>
      {data.map((item) => <Cell key={item.name} fill={statusColor(item.status)} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function PlanetarySectionVisual({ section, report }) {
  const visuals = {
    voiceReveals: ['STATUS COMPOSITION', 'Reading distribution at a glance', <StatusCompositionPie report={report} />],
    profile: ['SCORE MATRIX', 'All nine readings against thresholds', <ScoreMatrixChart report={report} />],
    strength: ['ARCHETYPE RANKING', 'Planet archetypes ranked by score', <ArchetypeRankingChart report={report} />],
    health: ['BODY SYSTEMS', 'Relative score per system', <BodySystemsChart report={report} />],
    disease: ['PREVENTIVE PRIORITY', 'Actions per high-priority planet', <DiseasePriorityChart report={report} />],
    karmic: ['NAKSHATRA DOSHA', 'Affected planets', <KarmicChart report={report} />],
    remedies: ['REMEDIES LOAD', 'Therapy categories per planet', <RemediesLoadChart report={report} />],
    balancing: ['90-DAY ROADMAP', 'Protocol steps by month', <BalancingRoadmapChart report={report} />],
    conclusion: ['TARGET TRAJECTORY', 'Baseline and stated improvement goals', <TargetTrajectory report={report} />],
  };
  const visual = visuals[section];
  if (!visual) return null;
  return <VisualPanel eyebrow={visual[0]} title={visual[1]} className="section-visual-panel">{visual[2]}</VisualPanel>;
}