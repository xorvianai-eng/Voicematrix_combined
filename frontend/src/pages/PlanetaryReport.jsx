import { useEffect, useMemo, useState } from 'react';
import { Activity, AudioWaveform, BarChart3, Check, ChevronRight, CircleStop, Download, FileJson, FlaskConical, Play, Radio, RotateCcw, ShieldCheck } from 'lucide-react';
import planetarySample from '@/data/planetary-sample.json';
import planetaryFrameData from '@/data/planetary-demo-frames.json';
import { Spectrum, StrengthBars, ScoreRing } from '@/components/viz/ReportViz';
import { PlanetaryStatusDistribution, PlanetaryElementChart, ElementBars, StatusCompositionPie, ScoreMatrixChart, ConcernGapChart, BodySystemsChart, ArchetypeRankingChart, TargetTrajectory, VisualPanel } from '@/components/planetary/PlanetaryCharts';
import { PlanetarySections } from '@/components/planetary/PlanetarySections';
import { PlanetSpectrum3D } from '@/components/career/PlanetSpectrum3D';
import { ReportSwitcher } from '@/components/career/ReportSwitcher';
import { planetaryPoints, planetaryElementPoints, planetaryBreakdown, downloadPlanetaryJson } from '@/lib/planetary';
import '@/career.css';
import ReportActivation from '@/components/ReportActivation';

const demoFrames = planetaryFrameData;

const sections = [
  ['planetary-overview', 'Overview'],
  ['planetary-introduction', '01 · Introduction'],
  ['planetary-voice-reveals', '02 · What your voice reveals'],
  ['planetary-executive-summary', '03 · Executive summary'],
  ['planetary-profile', '04 · Profile at a glance'],
  ['planetary-detailed', '05 · Detailed planets'],
  ['planetary-strength', '06 · Strength summary'],
  ['planetary-health', '07 · Health mapping'],
  ['planetary-disease', '08 · Preventive priorities'],
  ['planetary-karmic', '09 · Karmic patterns'],
  ['planetary-remedies', '10 · Remedies'],
  ['planetary-balancing', '11 · Balancing plan'],
  ['planetary-conclusion', '12 · Conclusion'],
  ['planetary-appendix', '13 · Appendix'],
];

function scrollToSection(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  window.history.replaceState(null, '', `#${id}`);
}
function formatElapsed(seconds) {
  return `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
}

export default function PlanetaryReport() {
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

  const report = source === 'demo' ? demoFrames[frameIndex] : planetarySample;
  const cover = report.cover || report.cover_page || {};
  const exec = report.executive_summary || {};
  const breakdown = useMemo(() => planetaryBreakdown(report), [report]);
  const points = useMemo(() => planetaryPoints(report), [report]);
  const elements = useMemo(() => planetaryElementPoints(report), [report]);
  const spectrumData = points.map((item) => ({ name: item.planet, value: item.score }));
  const strengthRows = points.map((item) => ({ name: item.planet, score: item.score, status: item.status }));
  const sourceLabel = source === 'demo' ? (active ? 'Demonstration feed' : 'Demo paused') : 'Sample preview';

  const startDemo = () => { setFrameIndex(0); setElapsed(0); setSource('demo'); setActive(true); };
  const reset = () => { setActive(false); setSource('sample'); setFrameIndex(0); setElapsed(0); };

  const printReport = () => {
    const previousTitle = document.title;
    document.title = `VoiceMatrix-Planetary-${cover.report_id || 'report'}`;
    const restore = () => { document.title = previousTitle; window.removeEventListener('afterprint', restore); };
    window.addEventListener('afterprint', restore);
    window.print();
  };

  return (
    <div className="app-shell career-shell career-app">
      <header className="topbar">
        <a className="brand" href="#planetary-overview" aria-label="VoiceMatrix planetary report overview">
          <span className="brand-mark"><AudioWaveform size={23} strokeWidth={1.8} /></span>
          <span><strong>VoiceMatrix</strong><small>Report Studio</small></span>
        </a>
        <nav className="top-nav" aria-label="Primary navigation">
          <a href="#planetary-overview">Analysis</a><a href="#planetary-profile">Profile</a><a href="#planetary-health">Health</a><a href="#planetary-balancing">Balancing plan</a>
        </nav>
        <div className="topbar-actions">
          <span className={`live-pill ${active ? 'active' : ''}`}><i />{active ? 'Live demo analysis' : sourceLabel}</span>
          <button type="button" className="button button-primary" onClick={printReport}><Download size={16} />Save PDF</button>
        </div>
      </header>

      <div className="workspace">
        <aside className="sidebar" aria-label="Planetary report sections">
          <div className="sidebar-label">13-section navigator</div>
          <nav>{sections.map(([id, label], index) => (
            <a href={`#${id}`} key={id}><span>{String(index).padStart(2, '0')}</span>{label.replace(/^\d+ · /, '')}<ChevronRight size={13} /></a>
          ))}</nav>
          <div className="integrity-card">
            <div><ShieldCheck size={18} /><strong>Report integrity</strong></div>
            <ul>
              <li><Check size={13} />13 of 13 generated sections</li>
              <li><Check size={13} />9 planetary readings</li>
              <li><Check size={13} />11 body systems</li>
              <li><Check size={13} />3D + static visualisations</li>
            </ul>
          </div>
          <p className="sidebar-note">Voice-based planetary reflection for wellness planning, not a medical diagnosis.</p>
        </aside>

        <main className="main-content">
          <ReportSwitcher current="planetary" />
          <div className="mobile-section-select">
            <label htmlFor="planetary-section-select">Jump to report section</label>
            <select id="planetary-section-select" onChange={(e) => scrollToSection(e.target.value)} defaultValue="planetary-overview">
              {sections.map(([id, label]) => <option value={id} key={id}>{label}</option>)}
            </select>
          </div>

          <section id="planetary-overview" className="overview-section">
            <div className="report-heading">
              <div>
                <div className="eyebrow"><span>VoiceMatrix AI</span><i /><span>Astro planetary series</span></div>
                <h1>Astro Planetary<br /><em>Frequency Analysis</em></h1>
                <p>Your complete physical and karmic blueprint — nine planets across five elements.</p>
              </div>
              <div className="report-heading-actions">
                <button type="button" className="button button-secondary" onClick={() => downloadPlanetaryJson(report)}><FileJson size={16} />Download data</button>
                <a className="button button-quiet" href="/assets/VoiceMatrix-Planetary-Sample-Report.pdf" download><Download size={16} />Verified sample</a>
              </div>
            </div>

            <div className="report-meta-bar">
              <div><span>Client</span><strong>{cover.client_name}</strong></div>
              <div><span>Scan date</span><strong>{cover.scan_date}</strong></div>
              <div><span>Report ID</span><strong>{cover.report_id}</strong></div>
              <div><span>Coverage</span><strong>9 planets · 13 sections</strong></div>
            </div>

            <div className="analysis-grid">
              <section className="panel score-panel" aria-labelledby="planetary-score-title">
                <div className="panel-heading"><div><span className="panel-kicker">Composite reading</span><h2 id="planetary-score-title">Overall vitality</h2></div><Activity size={18} /></div>
                <div className="career-score-ring"><ScoreRing value={Number(exec.overall_score || 0)} label="vitality" size={190} /><span className={`career-live-label ${active ? 'active' : ''}`}>{active ? 'Demo updating' : 'Overall score'}</span></div>
                <PlanetaryStatusDistribution summary={breakdown} />
              </section>

              <section className="panel spectrum-panel" aria-labelledby="planetary-spectrum-title">
                <div className="panel-heading"><div><span className="panel-kicker">Interactive visualisation</span><h2 id="planetary-spectrum-title">Planetary strength spectrum</h2></div><BarChart3 size={18} /></div>
                <PlanetSpectrum3D planets={points} live={active} label="3D planetary field" />
              </section>

              <section className="panel live-panel" aria-labelledby="planetary-live-title">
                <div className="panel-heading"><div><span className="panel-kicker">Real-time mode</span><h2 id="planetary-live-title">Live demo monitor</h2></div><Radio size={18} /></div>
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
                <div className="privacy-note"><ShieldCheck size={15} /><p>Four deterministic sample frames update the score, 3D field, tables, and report narrative. No audio or client data is captured.</p></div>
              </section>
            </div>

            <div className="secondary-chart-grid">
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Two-dimensional trace</span><h2>Planetary signal distribution</h2></div><span className="unit-label">Relative strength · %</span></div>
                <div className="chart-box"><Spectrum data={spectrumData} height={250} color="#FBBF24" /></div>
              </section>
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Five-element average</span><h2>Planetary element balance</h2></div><span className="unit-label">0–100 scale</span></div>
                <PlanetaryElementChart data={elements} />
              </section>
            </div>

            <div className="visual-dashboard-grid">
              <VisualPanel eyebrow="ELEMENT INTELLIGENCE" title="Element balance"><ElementBars report={report} /></VisualPanel>
              <VisualPanel eyebrow="STATUS COMPOSITION" title="Reading distribution"><StatusCompositionPie report={report} /></VisualPanel>
              <VisualPanel eyebrow="AFFLICTED GAPS" title="Current vs NORMAL target"><ConcernGapChart report={report} /></VisualPanel>
              <VisualPanel eyebrow="ARCHETYPES" title="Planetary archetype ranking"><ArchetypeRankingChart report={report} /></VisualPanel>
              <VisualPanel eyebrow="SCORE MATRIX" title="Nine planetary readings" className="visual-panel-wide"><ScoreMatrixChart report={report} /></VisualPanel>
              <VisualPanel eyebrow="BODY SYSTEMS" title="Health mapping" className="visual-panel-wide"><BodySystemsChart report={report} /></VisualPanel>
              <VisualPanel eyebrow="TARGET MODEL" title="Improvement trajectory" className="visual-panel-wide"><TargetTrajectory report={report} /></VisualPanel>
            </div>

            <section className="panel body-systems-panel career-strength-panel">
              <div className="panel-heading"><div><span className="panel-kicker">Nine-point status breakdown</span><h2>Planetary strength</h2></div><span className="unit-label">0–100 scale</span></div>
              <StrengthBars rows={strengthRows} nameKey="name" />
            </section>

            <div className="demo-disclosure"><FlaskConical size={17} /><p><strong>Sample preview:</strong> all current values are demonstration data generated by your supplied Python engine. Live mode verifies real-time rendering; connect the production V3 planetary-scan mapping for actual client readings.</p></div>
          </section>

          <div className="complete-report-heading">
            <div><span>Complete output</span><h2>Full planetary report</h2><p>Every generated section, nested list, remedy, protocol, and appendix entry.</p></div>
            <div className="completion-seal"><strong>13 / 13</strong><span>section coverage</span></div>
          </div>

          <PlanetarySections report={report} />
          <ReportActivation reportType="planetary" />
        </main>
      </div>
      <footer className="site-footer"><span>VoiceMatrix Report Studio · Astro planetary series</span><span>Interactive 3D · real-time demo · complete PDF layout</span></footer>
    </div>
  );
}