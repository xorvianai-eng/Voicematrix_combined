import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { CategoryRadar, StatusDonut, vizColor } from '@/components/viz/ReportViz';

const tooltipStyle = { background: 'rgba(10,11,13,.96)', border: '1px solid #262A31', borderRadius: 8, color: '#FBFBFB', fontSize: 12 };
const axis = { fill: '#9A9AAB', fontSize: 10 };
const palette = ['#FF9E40', '#5FA8C7', '#8B7CF6', '#4FC3A1', '#D9A24A', '#D85C46'];

export function VisualPanel({ eyebrow = 'VISUAL ANALYSIS', title, children, className = '' }) {
  return <section className={`panel visual-panel ${className}`}><div className="visual-panel-heading"><span>{eyebrow}</span><h3>{title}</h3></div>{children}</section>;
}

export function CareerStatusDistribution({ summary }) {
  return <div className="career-status-donut" aria-label="Career Nakshatra status distribution"><StatusDonut breakdown={summary} /></div>;
}

export function CareerCategoryChart({ data }) {
  const radarData = data.map((item) => ({ name: item.label, score: item.score }));
  return <div className="chart-box" aria-label="Five career category scores"><CategoryRadar data={radarData} color="#FF9E40" /></div>;
}

export function CategoryBars({ report, height = 280 }) {
  const data = Object.entries(report.section4_analysis.category_breakdown).map(([key, item]) => ({ name: key[0] + key.slice(1).toLowerCase(), score: item.score }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 15, right: 46, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={102} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Category score']} cursor={{ fill: '#FF9E40', fillOpacity: 0.04 }} />
    <Bar dataKey="score" barSize={19} radius={[0, 5, 5, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#FBFBFB', fontSize: 10, formatter: (value) => `${Number(value).toFixed(1)}%` }}>
      {data.map((item, index) => <Cell key={item.name} fill={palette[index]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function StatusCompositionPie({ report, height = 280 }) {
  const analysis = report.section4_analysis;
  const data = Object.entries(analysis.status_breakdown).filter(([, value]) => value > 0).map(([name, value]) => ({ name, value }));
  return <div className="visual-pie-wrap"><ResponsiveContainer width="100%" height={height}><PieChart>
    <Pie data={data} dataKey="value" nameKey="name" innerRadius={68} outerRadius={98} paddingAngle={3} stroke="#0A0B0D" strokeWidth={2} isAnimationActive={false} label={{ fill: '#FBFBFB', fontSize: 10 }}>
      {data.map((item) => <Cell key={item.name} fill={vizColor(item.name)} />)}
    </Pie><Tooltip contentStyle={tooltipStyle} /><Legend wrapperStyle={{ color: '#B8BCC4', fontSize: 10 }} />
  </PieChart></ResponsiveContainer><div className="pie-center"><strong>{analysis.overall_score.toFixed(1)}</strong><span>OVERALL</span></div></div>;
}

export function ScoreMatrixChart({ report, height = 430 }) {
  const data = report.section4_analysis.status_map.map((item) => ({ name: item.nakshatra, score: item.score, status: item.status }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} />
    <XAxis type="number" domain={[0, 100]} ticks={[0, 25, 50, 70, 85, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={125} tick={{ ...axis, fill: '#B8BCC4' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Reading']} cursor={{ fill: '#5FA8C7', fillOpacity: 0.04 }} />
    <ReferenceLine x={50} stroke="#69707A" strokeDasharray="4 4" /><ReferenceLine x={70} stroke="#69707A" strokeDasharray="4 4" /><ReferenceLine x={85} stroke="#69707A" strokeDasharray="4 4" />
    <Bar dataKey="score" barSize={15} radius={[0, 4, 4, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#B8BCC4', fontSize: 9, formatter: (value) => `${Number(value).toFixed(1)}%` }}>
      {data.map((item) => <Cell key={item.name} fill={vizColor(item.status)} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function ConcernGapChart({ report, height = 290 }) {
  const rows = report.section6_areas_of_concern.priority_list;
  if (!rows.length) return <p className="visual-empty">No activation-priority gaps were generated.</p>;
  const data = rows.map((item) => ({ name: item.nakshatra, current: item.current_score, target: item.target_score }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 24, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} /><XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={110} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => `${Number(value).toFixed(1)}%`} /><Legend wrapperStyle={{ color: '#B8BCC4', fontSize: 10 }} />
    <Bar name="Target" dataKey="target" fill="#262A31" barSize={12} isAnimationActive={false} /><Bar name="Current" dataKey="current" fill="#D85C46" barSize={12} isAnimationActive={false} />
  </BarChart></ResponsiveContainer>;
}

export function CareerFitChart({ report, height = 290 }) {
  const data = report.section9_career_recommendations.top_5_careers.map((item) => ({ name: item.career, score: item.category_score }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} layout="vertical" margin={{ left: 12, right: 42, top: 8, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" horizontal={false} /><XAxis type="number" domain={[0, 100]} tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis type="category" dataKey="name" width={142} tick={{ ...axis, fill: '#FBFBFB' }} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Category alignment']} />
    <Bar dataKey="score" barSize={18} radius={[0, 4, 4, 0]} isAnimationActive={false} label={{ position: 'right', fill: '#FBFBFB', fontSize: 9, formatter: (value) => `${Number(value).toFixed(1)}%` }}>
      {data.map((item, index) => <Cell key={item.name} fill={palette[index]} />)}
    </Bar>
  </BarChart></ResponsiveContainer>;
}

export function RootCauseChart({ report, height = 270 }) {
  const rows = report.section11_root_cause.category_analysis;
  if (!rows.length) return <p className="visual-empty">No category root-cause pattern was generated.</p>;
  const data = rows.map((item) => ({ name: item.category.replace(' & ', ' / '), blocked: item.blocked_nakshatras.length, weak: item.weak_nakshatras.length }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} margin={{ left: 0, right: 12, top: 12, bottom: 20 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" vertical={false} /><XAxis dataKey="name" tick={{ ...axis, fontSize: 8 }} axisLine={{ stroke: '#262A31' }} tickLine={false} />
    <YAxis allowDecimals={false} tick={axis} axisLine={false} tickLine={false} /><Tooltip contentStyle={tooltipStyle} /><Legend wrapperStyle={{ color: '#B8BCC4', fontSize: 10 }} />
    <Bar name="Blocked" dataKey="blocked" fill="#D85C46" barSize={24} isAnimationActive={false} /><Bar name="Weak" dataKey="weak" fill="#D9A24A" barSize={24} isAnimationActive={false} />
  </BarChart></ResponsiveContainer>;
}

export function PracticeRhythmChart({ report, height = 250 }) {
  const practices = report.section13_daily_practices;
  const data = [['Morning', practices.morning_ritual.length], ['Workday', practices.workday_integration.length], ['Evening', practices.evening_review.length], ['Weekly', practices.weekly_review.length]].map(([name, count]) => ({ name, count }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} margin={{ left: 0, right: 12, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" vertical={false} /><XAxis dataKey="name" tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} /><YAxis allowDecimals={false} tick={axis} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [value, 'Practices / prompts']} /><Bar dataKey="count" barSize={34} radius={[4, 4, 0, 0]} isAnimationActive={false}>{data.map((item, index) => <Cell key={item.name} fill={palette[index]} />)}</Bar>
  </BarChart></ResponsiveContainer>;
}

export function ActivationLoadChart({ report, height = 250 }) {
  const data = Object.entries(report.section12_activation_plan).map(([month, plan], index) => ({ name: `Month ${index + 1}`, actions: plan.protocol.length, focus: plan.focus }));
  return <ResponsiveContainer width="100%" height={height}><BarChart data={data} margin={{ left: 0, right: 12, top: 12, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" vertical={false} /><XAxis dataKey="name" tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} /><YAxis allowDecimals={false} tick={axis} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [value, 'Protocol actions']} /><Bar dataKey="actions" barSize={38} radius={[4, 4, 0, 0]} isAnimationActive={false}>{data.map((item, index) => <Cell key={item.name} fill={palette[index]} />)}</Bar>
  </BarChart></ResponsiveContainer>;
}

export function TargetTrajectory({ report, height = 260 }) {
  const baseline = report.section4_analysis.overall_score;
  const data = [{ name: 'Baseline', score: baseline }, { name: 'Month 2 target', score: Math.min(100, baseline * 1.2) }, { name: 'Month 3 target', score: Math.min(100, baseline * 1.3) }];
  return <><ResponsiveContainer width="100%" height={height}><LineChart data={data} margin={{ left: 0, right: 24, top: 18, bottom: 4 }}>
    <CartesianGrid stroke="#262A31" strokeDasharray="2 5" vertical={false} /><XAxis dataKey="name" tick={axis} axisLine={{ stroke: '#262A31' }} tickLine={false} /><YAxis domain={[0, 100]} tick={axis} axisLine={false} tickLine={false} />
    <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${Number(value).toFixed(1)}%`, 'Target / baseline']} /><Line type="monotone" dataKey="score" stroke="#FF9E40" strokeWidth={3} dot={{ r: 6, fill: '#FF9E40', stroke: '#0A0B0D', strokeWidth: 2 }} isAnimationActive={false} />
  </LineChart></ResponsiveContainer><p className="visual-footnote">Targets stated in Section 15; not measured future results.</p></>;
}

export function TransformationPath({ report }) {
  return <div className="transformation-visual">{report.section14_transformation_timeline.map((item, index) => <div className="transformation-node" key={item.timeline}><span style={{ background: palette[index % palette.length] }}>{String(index + 1).padStart(2, '0')}</span><strong>{item.timeline}</strong><small>{item.expectation.split(' - ')[0]}</small></div>)}</div>;
}

export function CareerSectionVisual({ section, report }) {
  const visuals = {
    categories: ['CATEGORY SIGNATURE', 'Five-axis career balance', <CategoryBars report={report} />],
    states: ['STATUS COMPOSITION', 'Reading distribution at a glance', <StatusCompositionPie report={report} />],
    frequency: ['SCORE MATRIX', 'All twelve readings against thresholds', <ScoreMatrixChart report={report} />],
    concerns: ['ACTIVATION GAPS', 'Current readings versus generated targets', <ConcernGapChart report={report} />],
    recommendations: ['CAREER ALIGNMENT', 'Top five professional directions', <CareerFitChart report={report} />],
    rootCause: ['ROOT-CAUSE MATRIX', 'Blocked and weak category members', <RootCauseChart report={report} />],
    activation: ['90-DAY ROADMAP', 'Protocol actions by month', <ActivationLoadChart report={report} />],
    practices: ['PRACTICE RHYTHM', 'Daily and weekly integration load', <PracticeRhythmChart report={report} />],
    timeline: ['TRANSFORMATION PATH', 'Seven stages from awareness to integration', <TransformationPath report={report} />],
    success: ['TARGET TRAJECTORY', 'Baseline and stated improvement goals', <TargetTrajectory report={report} />],
  };
  const visual = visuals[section];
  if (!visual) return null;
  return <VisualPanel eyebrow={visual[0]} title={visual[1]} className="section-visual-panel">{visual[2]}</VisualPanel>;
}
