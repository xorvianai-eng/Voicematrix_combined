import { useEffect, useMemo, useState } from 'react';
import { Activity, AudioWaveform, BarChart3, Check, ChevronRight, CircleStop, Download, FileJson, FlaskConical, Play, Radio, RotateCcw, ShieldCheck } from 'lucide-react';
import moneySample from '@/data/money-sample.json';
import moneyFrameData from '@/data/money-demo-frames.json';
import { Spectrum, StrengthBars, ScoreRing } from '@/components/viz/ReportViz';
import { MoneyStatusDistribution, MoneyElementChart, ElementBars, StatusCompositionPie, ScoreMatrixChart, ConcernGapChart, ArchetypeRankingChart, TargetTrajectory, VisualPanel } from '@/components/money/MoneyCharts';
import { MoneySections } from '@/components/money/MoneySections';
import { PlanetSpectrum3D } from '@/components/career/PlanetSpectrum3D';
import { ReportSwitcher } from '@/components/career/ReportSwitcher';
import { moneyPoints, moneyElementPoints, downloadMoneyJson } from '@/lib/money';
import '@/career.css';
import ReportActivation from '@/components/ReportActivation';

const demoFrames = moneyFrameData;

const sections = [
  ['money-overview', 'Overview'],
  ['money-introduction', '01 · Introduction'],
  ['money-states', '02 · Nakshatra states'],
  ['money-frequency', '03 · Frequency analysis'],
  ['money-concerns', '04 · Areas of concern'],
  ['money-golden-rules', '05 · Golden rules'],
  ['money-detailed', '06 · Detailed readings'],
  ['money-dosha', '07 · Dosha analysis'],
  ['money-remediation', '08 · Remediation protocol'],
  ['money-practices', '09 · Daily practices'],
  ['money-timeline', '10 · Timeline'],
  ['money-success', '11 · Success indicators'],
  ['money-conclusion', '12 · Conclusion'],
  ['money-appendix', '13 · Appendix'],
];

function scrollToSection(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  window.history.replaceState(null, '', `#${id}`);
}
function formatElapsed(seconds) {
  return `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
}

export default function MoneyReport() {
  const [active, setActive] = useState(false);
  const [source, setSource] = useState('sample');
  const [frameIndex, setFrameIndex] = useState(0);
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    if (!active) return;
    const timer = window.setInterval(() => setElapsed((v) => v + 1), 1000);
    return () => window.clearInterval(timer);
  }, [active]);

  useEffect(() => {
    if (!active) return;
    const timer = window.setInterval(() => setFrameIndex((v) => (v + 1) % demoFrames.length), 1600);
    return () => window.clearInterval(timer);
  }, [active]);

  const report = source === 'demo' ? demoFrames[frameIndex] : moneySample;
  const cover = report.cover || report.cover_page || {};
  const analysis = report.section3_analysis || {};
  const points = useMemo(() => moneyPoints(report), [report]);
  const elements = useMemo(() => moneyElementPoints(report), [report]);
  const spectrumData = points.map((item) => ({ name: item.planet, value: item.score }));
  const strengthRows = points.map((item) => ({ name: item.planet, score: item.score, status: item.status }));
  const sourceLabel = source === 'demo' ? (active ? 'Demonstration feed' : 'Demo paused') : 'Sample preview';

  const startDemo = () => { setFrameIndex(0); setElapsed(0); setSource('demo'); setActive(true); };
  const reset = () => { setActive(false); setSource('sample'); setFrameIndex(0); setElapsed(0); };

  const printReport = () => {
    const previousTitle = document.title;
    document.title = `VoiceMatrix-Money-${cover.report_id || 'report'}`;
    const restore = () => { document.title = previousTitle; window.removeEventListener('afterprint', restore); };
    window.addEventListener('afterprint', restore);
    window.print();
  };

  return (
    <div className="app-shell career-shell career-app">
      <header className="topbar">
        <a className="brand" href="#money-overview" aria-label="VoiceMatrix money report overview">
          <span className="brand-mark"><AudioWaveform size={23} strokeWidth={1.8} /></span>
          <span><strong>VoiceMatrix</strong><small>Report Studio</small></span>
        </a>
        <nav className="top-nav" aria-label="Primary navigation">
          <a href="#money-overview">Analysis</a><a href="#money-frequency">Frequency report</a><a href="#money-concerns">Concerns</a><a href="#money-remediation">90-day plan</a>
        </nav>
        <div className="topbar-actions">
          <span className={`live-pill ${active ? 'active' : ''}`}><i />{active ? 'Live demo analysis' : sourceLabel}</span>
          <button type="button" className="button button-primary" onClick={printReport}><Download size={16} />Save PDF</button>
        </div>
      </header>

      <div className="workspace">
        <aside className="sidebar" aria-label="Money report sections">
          <div className="sidebar-label">13-section navigator</div>
          <nav>{sections.map(([id, label], index) => (
            <a href={`#${id}`} key={id}><span>{String(index).padStart(2, '0')}</span>{label.replace(/^\d+ · /, '')}<ChevronRight size={13} /></a>
          ))}</nav>
          <div className="integrity-card">
            <div><ShieldCheck size={18} /><strong>Report integrity</strong></div>
            <ul>
              <li><Check size={13} />13 of 13 generated sections</li>
              <li><Check size={13} />8 Nakshatra readings</li>
              <li><Check size={13} />4 element analyses</li>
              <li><Check size={13} />3D + static visualisations</li>
            </ul>
          </div>
          <p className="sidebar-note">Voice-based money reflection for development planning, not a professional guarantee.</p>
        </aside>

        <main className="main-content">
          <ReportSwitcher current="money" />
          <div className="mobile-section-select">
            <label htmlFor="money-section-select">Jump to report section</label>
            <select id="money-section-select" onChange={(e) => scrollToSection(e.target.value)} defaultValue="money-overview">
              {sections.map(([id, label]) => <option value={id} key={id}>{label}</option>)}
            </select>
          </div>

          <section id="money-overview" className="overview-section">
            <div className="report-heading">
              <div>
                <div className="eyebrow"><span>VoiceMatrix AI</span><i /><span>Money destiny series</span></div>
                <h1>Money Nakshatra<br /><em>Frequency Analysis</em></h1>
                <p>Your wealth and abundance blueprint — eight Money Nakshatras across four elements.</p>
              </div>
              <div className="report-heading-actions">
                <button type="button" className="button button-secondary" onClick={() => downloadMoneyJson(report)}><FileJson size={16} />Download data</button>
                <a className="button button-quiet" href="/assets/VoiceMatrix-Money-Sample-Report.pdf" download><Download size={16} />Verified sample</a>
              </div>
            </div>

            <div className="report-meta-bar">
              <div><span>Client</span><strong>{cover.client_name}</strong></div>
              <div><span>Scan date</span><strong>{cover.scan_date}</strong></div>
              <div><span>Report ID</span><strong>{cover.report_id}</strong></div>
              <div><span>Coverage</span><strong>8 Nakshatras · 13 sections</strong></div>
            </div>

            <div className="analysis-grid">
              <section className="panel score-panel" aria-labelledby="money-score-title">
                <div className="panel-heading"><div><span className="panel-kicker">Composite reading</span><h2 id="money-score-title">Overall money score</h2></div><Activity size={18} /></div>
                <div className="career-score-ring"><ScoreRing value={analysis.overall_score} label="money score" size={190} /><span className={`career-live-label ${active ? 'active' : ''}`}>{active ? 'Demo updating' : 'Overall score'}</span></div>
                <MoneyStatusDistribution summary={analysis.status_breakdown} />
              </section>

              <section className="panel spectrum-panel" aria-labelledby="money-spectrum-title">
                <div className="panel-heading"><div><span className="panel-kicker">Interactive visualisation</span><h2 id="money-spectrum-title">Nakshatra strength spectrum</h2></div><BarChart3 size={18} /></div>
                <PlanetSpectrum3D planets={points} live={active} label="3D money nakshatra field" />
              </section>

              <section className="panel live-panel" aria-labelledby="money-live-title">
                <div className="panel-heading"><div><span className="panel-kicker">Real-time mode</span><h2 id="money-live-title">Live demo monitor</h2></div><Radio size={18} /></div>
                <div className={`monitor-display ${active ? 'active' : ''}`}>
                  <div className="monitor-orbit"><span /><span /><span /><AudioWaveform size={30} /></div>
                  <strong>{active ? 'Demo signal active' : source === 'demo' ? 'Demo signal paused' : 'Monitor ready'}</strong>
                  <span>{sourceLabel} · {formatElapsed(elapsed)}</span>
                </div>
                <div className="live-controls">
                  <button type="button" className={`button ${active ? 'button-danger' : 'button-primary'}`} onClick={active ? () => setActive(false) : startDemo}>
                    {active ? <CircleStop size={16} /> : <Play size={16} />}{active ? 'Pause demo' : source === 'demo' ? 'Restart demo' : 'Run live demo'}
                  </button>
                  <button type="button" className="button button-quiet" onClick={reset}><RotateCcw size={15} />Reset sample</button>
                </div>
                <div className="privacy-note"><ShieldCheck size={15} /><p>Eight deterministic sample frames update the score, 3D field, tables, and report narrative. No audio or client data is captured.</p></div>
              </section>
            </div>

            <div className="secondary-chart-grid">
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Two-dimensional trace</span><h2>Nakshatra signal distribution</h2></div><span className="unit-label">Relative strength · %</span></div>
                <div className="chart-box"><Spectrum data={spectrumData} height={250} color="#FBBF24" /></div>
              </section>
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Four-element average</span><h2>Money element balance</h2></div><span className="unit-label">0–100 scale</span></div>
                <MoneyElementChart data={elements} />
              </section>
            </div>

            <div className="visual-dashboard-grid">
              <VisualPanel eyebrow="ELEMENT INTELLIGENCE" title="Four-element balance"><ElementBars report={report} /></VisualPanel>
              <VisualPanel eyebrow="STATUS COMPOSITION" title="Reading distribution"><StatusCompositionPie report={report} /></VisualPanel>
              <VisualPanel eyebrow="ACTIVATION PRIORITIES" title="Current-to-target gaps"><ConcernGapChart report={report} /></VisualPanel>
              <VisualPanel eyebrow="WEALTH ARCHETYPES" title="Archetype ranking"><ArchetypeRankingChart report={report} /></VisualPanel>
              <VisualPanel eyebrow="SIGNAL MATRIX" title="Eight Nakshatra readings" className="visual-panel-wide"><ScoreMatrixChart report={report} /></VisualPanel>
              <VisualPanel eyebrow="TARGET MODEL" title="Improvement trajectory" className="visual-panel-wide"><TargetTrajectory report={report} /></VisualPanel>
            </div>

            <section className="panel body-systems-panel career-strength-panel">
              <div className="panel-heading"><div><span className="panel-kicker">Eight-point status breakdown</span><h2>Money Nakshatra strength</h2></div><span className="unit-label">0–100 scale</span></div>
              <StrengthBars rows={strengthRows} nameKey="name" />
            </section>

            <div className="demo-disclosure"><FlaskConical size={17} /><p><strong>Sample preview:</strong> all current values are demonstration data generated by your supplied Python engine. Live mode verifies real-time rendering; connect the production V3 money-scan mapping for actual client readings.</p></div>
          </section>

          <div className="complete-report-heading">
            <div><span>Complete output</span><h2>Full money report</h2><p>Every generated section, nested list, protocol, and appendix entry.</p></div>
            <div className="completion-seal"><strong>13 / 13</strong><span>section coverage</span></div>
          </div>

          <MoneySections report={report} />
          <ReportActivation reportType="money" />
        </main>
      </div>
      <footer className="site-footer"><span>VoiceMatrix Report Studio · Money series</span><span>Interactive 3D · real-time demo · complete PDF layout</span></footer>
    </div>
  );
}