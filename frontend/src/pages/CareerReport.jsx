import { useEffect, useMemo, useState } from 'react';
import { Activity, AudioWaveform, BarChart3, Check, ChevronRight, CircleStop, Download, FileJson, FlaskConical, Play, Radio, RotateCcw, ShieldCheck } from 'lucide-react';
import careerSample from '@/data/career-sample.json';
import careerFrameData from '@/data/career-demo-frames.json';
import { Spectrum, StrengthBars, ScoreRing } from '@/components/viz/ReportViz';
import { CareerCategoryChart, CareerStatusDistribution, CategoryBars, StatusCompositionPie, ScoreMatrixChart, ConcernGapChart, CareerFitChart, TargetTrajectory, VisualPanel } from '@/components/career/CareerCharts';
import { CareerSections } from '@/components/career/CareerSections';
import { PlanetSpectrum3D } from '@/components/career/PlanetSpectrum3D';
import { ReportSwitcher } from '@/components/career/ReportSwitcher';
import { careerCategoryPoints, careerPoints, downloadCareerJson } from '@/lib/career';
import '@/career.css';
import ReportActivation from '@/components/ReportActivation';
const demoFrames = careerFrameData;
const sections = [
    ['career-overview', 'Overview'], ['career-introduction', '01 · Introduction'],
    ['career-categories', '02 · Five categories'], ['career-states', '03 · Nakshatra states'],
    ['career-frequency', '04 · Frequency analysis'], ['career-category-analysis', '05 · Category analysis'],
    ['career-concerns', '06 · Areas of concern'], ['career-superpowers', '07 · Superpowers'],
    ['career-golden-rules', '08 · Golden rules'], ['career-recommendations', '09 · Recommendations'],
    ['career-dos-donts', '10 · Dos and don’ts'], ['career-root-cause', '11 · Root cause'],
    ['career-activation', '12 · Activation protocol'], ['career-daily-practices', '13 · Daily practices'],
    ['career-timeline', '14 · Timeline'], ['career-success', '15 · Success indicators'],
    ['career-conclusion', '16 · Conclusion'], ['career-appendix', '17 · Appendix'],
];
function scrollToSection(id) {
    document.getElementById(id)?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    window.history.replaceState(null, '', `#${id}`);
}
function formatElapsed(seconds) {
    return `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
}
export default function CareerReport() {
    const [active, setActive] = useState(false);
    const [source, setSource] = useState('sample');
    const [frameIndex, setFrameIndex] = useState(0);
    const [elapsed, setElapsed] = useState(0);
    useEffect(() => {
        if (!active)
            return;
        const timer = window.setInterval(() => setElapsed((value) => value + 1), 1000);
        return () => window.clearInterval(timer);
    }, [active]);
    useEffect(() => {
        if (!active)
            return;
        const timer = window.setInterval(() => setFrameIndex((value) => (value + 1) % demoFrames.length), 1600);
        return () => window.clearInterval(timer);
    }, [active]);
    const report = source === 'demo' ? demoFrames[frameIndex] : careerSample;
    const points = useMemo(() => careerPoints(report), [report]);
    const categories = useMemo(() => careerCategoryPoints(report), [report]);
    const spectrumData = points.map((item) => ({ name: item.planet, value: item.score }));
    const strengthRows = points.map((item) => ({ name: item.planet, score: item.score, status: item.status }));
    const sourceLabel = source === 'demo' ? (active ? 'Demonstration feed' : 'Demo paused') : 'Sample preview';
    const startDemo = () => {
        setFrameIndex(0);
        setElapsed(0);
        setSource('demo');
        setActive(true);
    };
    const reset = () => {
        setActive(false);
        setSource('sample');
        setFrameIndex(0);
        setElapsed(0);
    };
    const printReport = () => {
        const previousTitle = document.title;
        document.title = `VoiceMatrix-Career-${report.cover_page.report_id}`;
        const restore = () => { document.title = previousTitle; window.removeEventListener('afterprint', restore); };
        window.addEventListener('afterprint', restore);
        window.print();
    };
    return (<div className="app-shell career-shell career-app">
      <header className="topbar">
        <a className="brand" href="#career-overview" aria-label="VoiceMatrix career report overview">
          <span className="brand-mark"><AudioWaveform size={23} strokeWidth={1.8}/></span>
          <span><strong>VoiceMatrix</strong><small>Report Studio</small></span>
        </a>
        <nav className="top-nav" aria-label="Primary navigation">
          <a href="#career-overview">Analysis</a><a href="#career-frequency">Frequency report</a><a href="#career-recommendations">Career directions</a><a href="#career-activation">90-day plan</a>
        </nav>
        <div className="topbar-actions">
          <span className={`live-pill ${active ? 'active' : ''}`}><i />{active ? 'Live demo analysis' : sourceLabel}</span>
          <button type="button" className="button button-primary" onClick={printReport}><Download size={16}/>Save PDF</button>
        </div>
      </header>

      <div className="workspace">
        <aside className="sidebar" aria-label="Career report sections">
          <div className="sidebar-label">17-section navigator</div>
          <nav>{sections.map(([id, label], index) => <a href={`#${id}`} key={id}><span>{String(index).padStart(2, '0')}</span>{label.replace(/^\d+ · /, '')}<ChevronRight size={13}/></a>)}</nav>
          <div className="integrity-card">
            <div><ShieldCheck size={18}/><strong>Report integrity</strong></div>
            <ul>
              <li><Check size={13}/>17 of 17 generated sections</li>
              <li><Check size={13}/>12 Nakshatra readings</li>
              <li><Check size={13}/>5 category analyses</li>
              <li><Check size={13}/>3D + static visualisations</li>
            </ul>
          </div>
          <p className="sidebar-note">Voice-based career reflection for development planning, not a professional guarantee.</p>
        </aside>

        <main className="main-content">
          <ReportSwitcher current="career"/>
          <div className="mobile-section-select">
            <label htmlFor="career-section-select">Jump to report section</label>
            <select id="career-section-select" onChange={(event) => scrollToSection(event.target.value)} defaultValue="career-overview">{sections.map(([id, label]) => <option value={id} key={id}>{label}</option>)}</select>
          </div>

          <section id="career-overview" className="overview-section">
            <div className="report-heading">
              <div>
                <div className="eyebrow"><span>VoiceMatrix AI</span><i /><span>Career destiny series</span></div>
                <h1>Career Nakshatra<br /><em>Frequency Analysis</em></h1>
                <p>Your professional destiny blueprint — twelve Career Nakshatras across five categories.</p>
              </div>
              <div className="report-heading-actions">
                <button type="button" className="button button-secondary" onClick={() => downloadCareerJson(report)}><FileJson size={16}/>Download data</button>
                <a className="button button-quiet" href="/assets/VoiceMatrix-Career-Sample-Report.pdf" download><Download size={16}/>Verified sample</a>
              </div>
            </div>

            <div className="report-meta-bar">
              <div><span>Client</span><strong>{report.cover_page.client_name}</strong></div>
              <div><span>Scan date</span><strong>{report.cover_page.scan_date}</strong></div>
              <div><span>Report ID</span><strong>{report.cover_page.report_id}</strong></div>
              <div><span>Coverage</span><strong>12 Nakshatras · 17 sections</strong></div>
            </div>

            <div className="analysis-grid">
              <section className="panel score-panel" aria-labelledby="career-score-title">
                <div className="panel-heading"><div><span className="panel-kicker">Composite reading</span><h2 id="career-score-title">Overall career score</h2></div><Activity size={18}/></div>
                <div className="career-score-ring"><ScoreRing value={report.section4_analysis.overall_score} label="career score" size={190}/><span className={`career-live-label ${active ? 'active' : ''}`}>{active ? 'Demo updating' : 'Overall score'}</span></div>
                <CareerStatusDistribution summary={report.section4_analysis.status_breakdown}/>
              </section>

              <section className="panel spectrum-panel" aria-labelledby="career-spectrum-title">
                <div className="panel-heading"><div><span className="panel-kicker">Interactive visualisation</span><h2 id="career-spectrum-title">Nakshatra strength spectrum</h2></div><BarChart3 size={18}/></div>
                <PlanetSpectrum3D planets={points} live={active} label="3D career nakshatra field"/>
              </section>

              <section className="panel live-panel" aria-labelledby="career-live-title">
                <div className="panel-heading"><div><span className="panel-kicker">Real-time mode</span><h2 id="career-live-title">Live demo monitor</h2></div><Radio size={18}/></div>
                <div className={`monitor-display ${active ? 'active' : ''}`}>
                  <div className="monitor-orbit"><span /><span /><span /><AudioWaveform size={30}/></div>
                  <strong>{active ? 'Demo signal active' : source === 'demo' ? 'Demo signal paused' : 'Monitor ready'}</strong>
                  <span>{sourceLabel} · {formatElapsed(elapsed)}</span>
                </div>
                <div className="live-controls">
                  <button type="button" className={`button ${active ? 'button-danger' : 'button-primary'}`} onClick={active ? () => setActive(false) : startDemo}>
                    {active ? <CircleStop size={16}/> : <Play size={16}/>}{active ? 'Pause demo' : source === 'demo' ? 'Restart demo' : 'Run live demo'}
                  </button>
                  <button type="button" className="button button-quiet" onClick={reset}><RotateCcw size={15}/>Reset sample</button>
                </div>
                <div className="privacy-note"><ShieldCheck size={15}/><p>Eight deterministic sample frames update the score, 3D field, tables, and report narrative. No audio or client data is captured.</p></div>
              </section>
            </div>

            <div className="secondary-chart-grid">
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Two-dimensional trace</span><h2>Nakshatra signal distribution</h2></div><span className="unit-label">Relative strength · %</span></div>
                <div className="chart-box"><Spectrum data={spectrumData} height={250} color="#FBBF24"/></div>
              </section>
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Five-category average</span><h2>Career category balance</h2></div><span className="unit-label">0–100 scale</span></div>
                <CareerCategoryChart data={categories}/>
              </section>
            </div>

            <div className="visual-dashboard-grid">
              <VisualPanel eyebrow="CATEGORY INTELLIGENCE" title="Five-category balance"><CategoryBars report={report}/></VisualPanel>
              <VisualPanel eyebrow="STATUS COMPOSITION" title="Reading distribution"><StatusCompositionPie report={report}/></VisualPanel>
              <VisualPanel eyebrow="ACTIVATION PRIORITIES" title="Current-to-target gaps"><ConcernGapChart report={report}/></VisualPanel>
              <VisualPanel eyebrow="PROFESSIONAL ALIGNMENT" title="Top five career directions"><CareerFitChart report={report}/></VisualPanel>
              <VisualPanel eyebrow="SIGNAL MATRIX" title="Twelve Nakshatra readings" className="visual-panel-wide"><ScoreMatrixChart report={report}/></VisualPanel>
              <VisualPanel eyebrow="TARGET MODEL" title="Improvement trajectory" className="visual-panel-wide"><TargetTrajectory report={report}/></VisualPanel>
            </div>

            <section className="panel body-systems-panel career-strength-panel">
              <div className="panel-heading"><div><span className="panel-kicker">Twelve-point status breakdown</span><h2>Career Nakshatra strength</h2></div><span className="unit-label">0–100 scale</span></div>
              <StrengthBars rows={strengthRows} nameKey="name"/>
            </section>

            <div className="demo-disclosure"><FlaskConical size={17}/><p><strong>Sample preview:</strong> all current values are demonstration data generated by your supplied Python engine. Live mode verifies real-time rendering; connect the production V3 career-scan mapping for actual client readings.</p></div>
          </section>

          <div className="complete-report-heading">
            <div><span>Complete output</span><h2>Full career report</h2><p>Every generated section, nested list, profession, protocol, and appendix entry.</p></div>
            <div className="completion-seal"><strong>17 / 17</strong><span>section coverage</span></div>
          </div>

          <CareerSections report={report}/>
          <ReportActivation reportType="career" />
        </main>
      </div>
      <footer className="site-footer"><span>VoiceMatrix Report Studio · Career series</span><span>Interactive 3D · real-time demo · complete PDF layout</span></footer>
    </div>);
}
