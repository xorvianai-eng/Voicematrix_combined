import { useMemo } from 'react';
import { Activity, AudioWaveform, BarChart3, ChevronRight, Download, FileJson, ShieldCheck } from 'lucide-react';
import nakshatraSample from '@/data/nakshatra-sample.json';
import { ScoreRing, Spectrum, CategoryRadar, StatusDonut, StrengthBars, Panel } from '@/components/viz/ReportViz';
import { PlanetSpectrum3D } from '@/components/career/PlanetSpectrum3D';
import { NakshatraSections } from '@/components/nakshatra/NakshatraSections';
import { ElementBars, ChakraBars, PlanetarySummaryBars, StatusPie, VisualPanel } from '@/components/nakshatra/NakshatraCharts';
import { nakshatraPoints, nakshatraChakraPoints, nakshatraBreakdown, downloadNakshatraJson } from '@/lib/nakshatra';
import '@/career.css';
import ReportActivation from '@/components/ReportActivation';

const sections = [
  ['nakshatra-overview', 'Overview'],
  ['nakshatra-introduction', '01 · Introduction'],
  ['nakshatra-voice_reveals', '02 · Voice reveals'],
  ['nakshatra-executive_summary', '03 · Executive summary'],
  ['nakshatra-profile_at_a_glance', '04 · Profile at a glance'],
  ['nakshatra-detailed_nakshatras', '05 · Detailed Nakshatras'],
  ['nakshatra-planetary_summary', '06 · Planetary summary'],
  ['nakshatra-emotional_mapping', '07 · Emotional mapping'],
  ['nakshatra-chakra_balance', '08 · Chakra balance'],
  ['nakshatra-elements_balance', '09 · Elements balance'],
  ['nakshatra-areas_of_concern', '10 · Areas of concern'],
  ['nakshatra-soundscape', '11 · Soundscape'],
  ['nakshatra-activation_plan', '12 · Activation plan'],
  ['nakshatra-transformation_roadmap', '13 · Transformation roadmap'],
  ['nakshatra-conclusion', '14 · Conclusion'],
  ['nakshatra-appendix', '15 · Appendix'],
];

function scrollToSection(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  window.history.replaceState(null, '', `#${id}`);
}

export default function NakshatraReport() {
  const report = nakshatraSample;
  const cover = report.cover || report.cover_page || {};
  const exec = report.executive_summary || {};
  const breakdown = useMemo(() => nakshatraBreakdown(report), [report]);
  const points = useMemo(() => nakshatraPoints(report), [report]);
  const chakra = useMemo(() => nakshatraChakraPoints(report), [report]);
  const spectrumData = points.map((p) => ({ name: p.nakshatra, value: p.score }));

  const printReport = () => {
    const prev = document.title;
    document.title = `VoiceMatrix-Nakshatra-${cover.report_id || 'report'}`;
    const restore = () => { document.title = prev; window.removeEventListener('afterprint', restore); };
    window.addEventListener('afterprint', restore);
    window.print();
  };

  return (
    <div className="app-shell career-shell career-app">
      <header className="topbar">
        <a className="brand" href="#nakshatra-overview" aria-label="VoiceMatrix nakshatra report">
          <span className="brand-mark"><AudioWaveform size={23} strokeWidth={1.8} /></span>
          <span><strong>VoiceMatrix</strong><small>Report Studio</small></span>
        </a>
        <nav className="top-nav"><a href="#nakshatra-overview">Analysis</a><a href="#nakshatra-detailed_nakshatras">27 Nakshatras</a><a href="#nakshatra-chakra_balance">Chakra</a><a href="#nakshatra-activation_plan">Activation</a></nav>
        <div className="topbar-actions">
          <span className="live-pill"><i />Sample preview</span>
          <button type="button" className="button button-primary" onClick={printReport}><Download size={16} />Save PDF</button>
        </div>
      </header>

      <div className="workspace">
        <aside className="sidebar" aria-label="Nakshatra report sections">
          <div className="sidebar-label">15-section navigator</div>
          <nav>{sections.map(([id, label], i) => (
            <a href={`#${id}`} key={id}><span>{String(i).padStart(2, '0')}</span>{label.replace(/^\d+ · /, '')}<ChevronRight size={13} /></a>
          ))}</nav>
          <div className="integrity-card">
            <div><ShieldCheck size={18} /><strong>Report integrity</strong></div>
            <ul>
              <li>15 of 15 generated sections</li>
              <li>27 Nakshatra readings</li>
              <li>7 chakras · 5 elements · 9 planets</li>
              <li>3D + static visualisations</li>
            </ul>
          </div>
          <p className="sidebar-note">Voice-based nakshatra reflection for personal development, not a professional guarantee.</p>
        </aside>

        <main className="main-content">
          <div className="mobile-section-select">
            <label htmlFor="nakshatra-section-select">Jump to report section</label>
            <select id="nakshatra-section-select" onChange={(e) => scrollToSection(e.target.value)} defaultValue="nakshatra-overview">
              {sections.map(([id, label]) => <option value={id} key={id}>{label}</option>)}
            </select>
          </div>

          <section id="nakshatra-overview" className="overview-section">
            <div className="report-heading">
              <div>
                <div className="eyebrow"><span>VoiceMatrix AI</span><i /><span>Full nakshatra series</span></div>
                <h1>Full Nakshatra<br /><em>Frequency Analysis</em></h1>
                <p>Your complete cosmic blueprint — 27 Nakshatras across 7 chakras and 5 elements.</p>
              </div>
              <div className="report-heading-actions">
                <button type="button" className="button button-secondary" onClick={() => downloadNakshatraJson(report)}><FileJson size={16} />Download data</button>
              </div>
            </div>

            <div className="report-meta-bar">
              <div><span>Client</span><strong>{cover.client_name}</strong></div>
              <div><span>Scan date</span><strong>{cover.scan_date}</strong></div>
              <div><span>Report ID</span><strong>{cover.report_id}</strong></div>
              <div><span>Coverage</span><strong>27 Nakshatras · 15 sections</strong></div>
            </div>

            <div className="analysis-grid">
              <section className="panel score-panel">
                <div className="panel-heading"><div><span className="panel-kicker">Composite reading</span><h2>Overall nakshatra score</h2></div><Activity size={18} /></div>
                <div className="career-score-ring"><ScoreRing value={Number(exec.overall_score || 0)} label="nakshatra score" size={190} /><span className="career-live-label">Overall score</span></div>
                <div className="career-status-donut"><StatusDonut breakdown={breakdown} /></div>
              </section>
              <section className="panel spectrum-panel">
                <div className="panel-heading"><div><span className="panel-kicker">Interactive visualisation</span><h2>Nakshatra strength spectrum</h2></div><BarChart3 size={18} /></div>
                <PlanetSpectrum3D planets={points} live={false} label="3D nakshatra field" />
              </section>
            </div>

            <div className="secondary-chart-grid">
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Two-dimensional trace</span><h2>Nakshatra signal distribution</h2></div><span className="unit-label">Relative strength · %</span></div>
                <div className="chart-box"><Spectrum data={spectrumData} height={250} color="#FBBF24" /></div>
              </section>
              <section className="panel">
                <div className="panel-heading"><div><span className="panel-kicker">Seven-axis profile</span><h2>Chakra balance</h2></div><span className="unit-label">0–100 scale</span></div>
                <div className="chart-box"><CategoryRadar data={chakra.map((c) => ({ name: c.label, score: c.score }))} color="#FF9E40" /></div>
              </section>
            </div>

            <div className="visual-dashboard-grid">
              <VisualPanel eyebrow="ELEMENT BALANCE" title="Five-element scores"><ElementBars report={report} /></VisualPanel>
              <VisualPanel eyebrow="CHAKRA BALANCE" title="Seven-chakra scores"><ChakraBars report={report} /></VisualPanel>
              <VisualPanel eyebrow="PLANETARY SUMMARY" title="Avg score per ruling planet"><PlanetarySummaryBars report={report} /></VisualPanel>
              <VisualPanel eyebrow="STATUS COMPOSITION" title="27-reading distribution"><StatusPie report={report} /></VisualPanel>
            </div>

            <section className="panel body-systems-panel career-strength-panel">
              <div className="panel-heading"><div><span className="panel-kicker">Twenty-seven-point status breakdown</span><h2>Nakshatra strength</h2></div><span className="unit-label">0–100 scale</span></div>
              <StrengthBars rows={points.map((p) => ({ name: p.nakshatra, score: p.score, status: p.status }))} nameKey="name" />
            </section>
          </section>

          <div className="complete-report-heading">
            <div><span>Complete output</span><h2>Full nakshatra report</h2><p>Every generated section, 27 detailed readings, chakra and element balances, soundscape, activation plan, appendix.</p></div>
            <div className="completion-seal"><strong>15 / 15</strong><span>section coverage</span></div>
          </div>

          <NakshatraSections report={report} />
          <ReportActivation reportType="nakshatra" />
        </main>
      </div>
      <footer className="site-footer"><span>VoiceMatrix Report Studio · Full nakshatra series</span><span>Interactive 3D · complete PDF layout</span></footer>
    </div>
  );
}