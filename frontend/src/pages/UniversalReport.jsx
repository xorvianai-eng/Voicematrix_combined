import { useEffect, useMemo, useState } from 'react';
import { Activity, AudioWaveform, BarChart3, Check, ChevronRight, CircleStop, Download, FileJson, FlaskConical, Play, Radio, RotateCcw, ShieldCheck } from 'lucide-react';
import planetarySample from '@/data/planetary-sample.json';
import planetaryFrames from '@/data/planetary-demo-frames.json';
import moneySample from '@/data/money-sample.json';
import moneyFrames from '@/data/money-demo-frames.json';
import relationshipSample from '@/data/relationship-sample.json';
import relationshipFrames from '@/data/relationship-demo-frames.json';
import { ScoreRing, Spectrum, StatusDonut, StrengthBars } from '@/components/viz/ReportViz';
import { PlanetSpectrum3D } from '@/components/career/PlanetSpectrum3D';
import { ReportSwitcher } from '@/components/career/ReportSwitcher';
import { ReportCategoryBars, ReportCategoryRadar, ReportConcernGap, ReportScoreMatrix, ReportStatusComposition, ReportStrengthLadder, ReportTargetTrajectory, ReportVisualPanel } from '@/components/report/ReportCharts';
import { ReportSections } from '@/components/report/ReportSections';
import { downloadReportJson, reportAnalysis, reportCover, reportPoints, reportSections, REPORT_CONFIGS } from '@/lib/report';
import '@/career.css';
import '@/report.css';
import ReportActivation from '@/components/ReportActivation';

const DATA = {
  planetary: { sample: planetarySample, frames: planetaryFrames },
  money: { sample: moneySample, frames: moneyFrames },
  relationship: { sample: relationshipSample, frames: relationshipFrames },
};
function formatElapsed(seconds) { return `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`; }
function scrollToSection(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  window.history.replaceState(null, '', `#${id}`);
}

export default function UniversalReport({ type }) {
  const config = REPORT_CONFIGS[type];
  const sourceData = DATA[type];
  const [active, setActive] = useState(false);
  const [source, setSource] = useState('sample');
  const [frameIndex, setFrameIndex] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  useEffect(() => {
    if (!active) return;
    const timer = window.setInterval(() => setElapsed((value) => value + 1), 1000);
    return () => window.clearInterval(timer);
  }, [active]);
  useEffect(() => {
    if (!active) return;
    const timer = window.setInterval(() => setFrameIndex((value) => (value + 1) % sourceData.frames.length), 1600);
    return () => window.clearInterval(timer);
  }, [active, sourceData.frames.length]);
  const report = source === 'demo' ? sourceData.frames[frameIndex] : sourceData.sample;
  const points = useMemo(() => reportPoints(type, report), [type, report]);
  const analysis = reportAnalysis(type, report);
  const cover = reportCover(report);
  const sections = reportSections(type);
  const overviewId = `${type}-overview`;
  const analysisId = sections.find((section) => /analysis$|executive_summary/.test(section.key))?.id || sections[0].id;
  const priorityId = sections.find((section) => /concern|predispositions/.test(section.key))?.id || sections[0].id;
  const planId = sections.find((section) => /remediation|activation_plan|balancing_plan/.test(section.key))?.id || sections[0].id;
  const sourceLabel = source === 'demo' ? (active ? 'Demonstration feed' : 'Demo paused') : 'Sample preview';
  const startDemo = () => { setFrameIndex(0); setElapsed(0); setSource('demo'); setActive(true); };
  const reset = () => { setActive(false); setSource('sample'); setFrameIndex(0); setElapsed(0); };
  const printReport = () => {
    const previousTitle = document.title;
    document.title = `VoiceMatrix-${config.filePrefix}-${cover.report_id}`;
    const restore = () => { document.title = previousTitle; window.removeEventListener('afterprint', restore); };
    window.addEventListener('afterprint', restore);
    window.print();
  };
  const navSections = [{ id: overviewId, index: '00', title: 'Overview' }, ...sections];
  return <div className="app-shell career-shell career-app universal-report-app">
    <header className="topbar"><a className="brand" href={`#${overviewId}`} aria-label={`VoiceMatrix ${config.label} report overview`}><span className="brand-mark"><AudioWaveform size={23} strokeWidth={1.8} /></span><span><strong>VoiceMatrix</strong><small>Report Studio</small></span></a>
      <nav className="top-nav" aria-label="Primary navigation"><a href={`#${overviewId}`}>Analysis</a><a href={`#${analysisId}`}>Frequency report</a><a href={`#${priorityId}`}>Priority actions</a><a href={`#${planId}`}>90-day plan</a></nav>
      <div className="topbar-actions"><span className={`live-pill ${active ? 'active' : ''}`}><i />{active ? 'Live demo analysis' : sourceLabel}</span><button type="button" className="button button-primary" onClick={printReport}><Download size={16} />Save PDF</button></div>
    </header>
    <div className="workspace"><aside className="sidebar" aria-label={`${config.label} report sections`}><div className="sidebar-label">{sections.length}-section navigator</div><nav>{navSections.map((section) => <a href={`#${section.id}`} key={section.id}><span>{section.index}</span>{section.title}<ChevronRight size={13} /></a>)}</nav>
      <div className="integrity-card"><div><ShieldCheck size={18} /><strong>Report integrity</strong></div><ul><li><Check size={13} />{sections.length} of {sections.length} generated sections</li><li><Check size={13} />{points.length} {config.pointLabel.toLowerCase()} readings</li><li><Check size={13} />Shared premium template</li><li><Check size={13} />3D + static visualisations</li></ul></div>
      <p className="sidebar-note">Voice-based reflection for development planning. Preventive content is not a medical, financial, or professional guarantee.</p></aside>
      <main className="main-content"><ReportSwitcher current={type} /><div className="mobile-section-select"><label htmlFor={`${type}-section-select`}>Jump to report section</label><select id={`${type}-section-select`} onChange={(event) => scrollToSection(event.target.value)} defaultValue={overviewId}>{navSections.map((section) => <option value={section.id} key={section.id}>{section.index} · {section.title}</option>)}</select></div>
        <section id={overviewId} className="overview-section"><div className="report-heading"><div><div className="eyebrow"><span>VoiceMatrix AI</span><i /><span>{config.label} destiny series</span></div><h1>{config.title}<br /><em>{config.accent}</em></h1><p>{config.subtitle}</p></div><div className="report-heading-actions"><button type="button" className="button button-secondary" onClick={() => downloadReportJson(type, report)}><FileJson size={16} />Download data</button><a className="button button-quiet" href={`/assets/VoiceMatrix-${config.filePrefix}-Sample-Report.pdf`} download><Download size={16} />Verified sample</a></div></div>
          <div className="report-meta-bar"><div><span>Client</span><strong>{cover.client_name}</strong></div><div><span>Scan date</span><strong>{cover.scan_date}</strong></div><div><span>Report ID</span><strong>{cover.report_id}</strong></div><div><span>Coverage</span><strong>{points.length} {config.pointLabel} · {sections.length} sections</strong></div></div>
          <div className="analysis-grid"><section className="panel score-panel" aria-labelledby={`${type}-score-title`}><div className="panel-heading"><div><span className="panel-kicker">Composite reading</span><h2 id={`${type}-score-title`}>{config.scoreLabel}</h2></div><Activity size={18} /></div><div className="career-score-ring"><ScoreRing value={analysis.overall_score} label="score" size={190} /><span className={`career-live-label ${active ? 'active' : ''}`}>{active ? 'Demo updating' : 'Overall score'}</span></div><StatusDonut breakdown={analysis.status_breakdown} /></section>
            <section className="panel spectrum-panel" aria-labelledby={`${type}-spectrum-title`}><div className="panel-heading"><div><span className="panel-kicker">Interactive visualisation</span><h2 id={`${type}-spectrum-title`}>{config.label} strength spectrum</h2></div><BarChart3 size={18} /></div><PlanetSpectrum3D planets={points} live={active} label={`3D ${config.label.toLowerCase()} field`} /></section>
            <section className="panel live-panel" aria-labelledby={`${type}-live-title`}><div className="panel-heading"><div><span className="panel-kicker">Real-time mode</span><h2 id={`${type}-live-title`}>Live demo monitor</h2></div><Radio size={18} /></div><div className={`monitor-display ${active ? 'active' : ''}`}><div className="monitor-orbit"><span /><span /><span /><AudioWaveform size={30} /></div><strong>{active ? 'Demo signal active' : source === 'demo' ? 'Demo signal paused' : 'Monitor ready'}</strong><span>{sourceLabel} · {formatElapsed(elapsed)}</span></div><div className="live-controls"><button type="button" className={`button ${active ? 'button-danger' : 'button-primary'}`} onClick={active ? () => setActive(false) : startDemo}>{active ? <CircleStop size={16} /> : <Play size={16} />}{active ? 'Pause demo' : source === 'demo' ? 'Restart demo' : 'Run live demo'}</button><button type="button" className="button button-quiet" onClick={reset}><RotateCcw size={15} />Reset sample</button></div><div className="privacy-note"><ShieldCheck size={15} /><p>Four deterministic sample frames update the score, 3D field, tables, and narrative. No audio or client data is captured.</p></div></section></div>
          <div className="secondary-chart-grid"><section className="panel"><div className="panel-heading"><div><span className="panel-kicker">Two-dimensional trace</span><h2>{config.label} signal distribution</h2></div><span className="unit-label">Relative strength · %</span></div><div className="chart-box"><Spectrum data={points.map((item) => ({ name: item.name, value: item.score }))} height={250} color="#FF9E40" /></div></section><section className="panel"><div className="panel-heading"><div><span className="panel-kicker">Category signature</span><h2>{config.label} balance</h2></div><span className="unit-label">0–100 scale</span></div><ReportCategoryRadar type={type} report={report} /></section></div>
          <div className="visual-dashboard-grid"><ReportVisualPanel eyebrow="CATEGORY INTELLIGENCE" title="Category balance"><ReportCategoryBars type={type} report={report} /></ReportVisualPanel><ReportVisualPanel eyebrow="STATUS COMPOSITION" title="Reading distribution"><ReportStatusComposition type={type} report={report} /></ReportVisualPanel><ReportVisualPanel eyebrow="ACTIVATION PRIORITIES" title="Current-to-target gaps"><ReportConcernGap type={type} report={report} /></ReportVisualPanel><ReportVisualPanel eyebrow="STRENGTH LADDER" title="Strongest available signals"><ReportStrengthLadder type={type} report={report} compact /></ReportVisualPanel><ReportVisualPanel eyebrow="SIGNAL MATRIX" title={`All ${config.pointLabel.toLowerCase()} readings`} className="visual-panel-wide"><ReportScoreMatrix type={type} report={report} /></ReportVisualPanel><ReportVisualPanel eyebrow="TARGET MODEL" title="Improvement trajectory" className="visual-panel-wide"><ReportTargetTrajectory type={type} report={report} /></ReportVisualPanel></div>
          <section className="panel body-systems-panel career-strength-panel"><div className="panel-heading"><div><span className="panel-kicker">Complete status breakdown</span><h2>{config.label} strength</h2></div><span className="unit-label">0–100 scale</span></div><StrengthBars rows={points} nameKey="name" /></section>
          <div className="demo-disclosure"><FlaskConical size={17} /><p><strong>Sample preview:</strong> all current values are demonstration data generated by the supplied Python engine. Live mode verifies real-time rendering; connect the production scan mapping for actual client readings.</p></div>
        </section>
        <div className="complete-report-heading"><div><span>Complete output</span><h2>Full {config.label.toLowerCase()} report</h2><p>Every generated section, nested list, mapping, protocol, and appendix entry.</p></div><div className="completion-seal"><strong>{sections.length} / {sections.length}</strong><span>section coverage</span></div></div>
        <ReportSections type={type} report={report} />
        <ReportActivation reportType={type} />
      </main></div>
    <footer className="site-footer"><span>VoiceMatrix Report Studio · {config.label} series</span><span>Shared premium template · interactive 3D · real-time demo</span></footer>
  </div>;
}
