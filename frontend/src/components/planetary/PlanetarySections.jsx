import { Award, BookOpen, CalendarDays, ClipboardCheck, Crown, FlaskConical, Gem, HeartPulse, ListChecks, ShieldAlert, Sparkles, Target, TrendingUp } from 'lucide-react';
import { StatusPill, vizColor } from '@/components/viz/ReportViz';
import { PlanetarySectionVisual } from '@/components/planetary/PlanetaryCharts';

function SectionTitle({ index, title, subtitle, icon }) {
  return (
    <div className="report-section-title">
      <div className="section-index">{icon ?? index}</div>
      <div><span>{index}</span><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>
    </div>
  );
}
function StatusBadge({ status }) { return <StatusPill status={status} />; }
function DataTable({ headers, children }) {
  return <div className="table-wrap"><table><thead><tr>{headers.map((h) => <th key={h}>{h}</th>)}</tr></thead><tbody>{children}</tbody></table></div>;
}
function ListBlock({ title, items, ordered = false }) {
  const List = ordered ? 'ol' : 'ul';
  return <div className="practice-block"><h3>{title}</h3><List>{(items || []).map((item, i) => <li key={i}>{item}</li>)}</List></div>;
}

export function PlanetarySections({ report }) {
  const intro = report.introduction || {};
  const vr = report.voice_reveals || {};
  const exec = report.executive_summary || {};
  const profile = report.profile_at_a_glance || [];
  const detailed = report.detailed_planets || [];
  const strength = report.strength_summary || {};
  const health = report.health_mapping || {};
  const disease = report.disease_predispositions || {};
  const karmic = report.karmic_patterns || {};
  const remedies = report.remedies || [];
  const balancing = report.balancing_plan || {};
  const conclusion = report.conclusion || {};
  const appendix = report.appendix || {};
  const cover = report.cover || report.cover_page || {};

  return (<div className="full-report career-full-report">
      {/* 01 Introduction */}
      <section id="planetary-introduction" className="report-section">
        <SectionTitle index="01" title="Introduction" subtitle="Planetary energies and physical expression" icon={<BookOpen size={20} />} />
        <div className="reading-column">
          <p className="report-lead">Your voice reveals the current state of your nine planetary energies. Status values describe relative signal patterns in this recording and are offered for reflection, not diagnosis.</p>
        </div>
        <h3>Planet health examples</h3>
        <DataTable headers={['Planet', 'Traditional body-area associations']}>
          {(intro.planet_health_examples || []).map((ex) => (
            <tr key={ex.planet}><td className="table-primary">{ex.planet}</td><td>{ex.body_areas}</td></tr>
          ))}
        </DataTable>
      </section>

      {/* 02 What Your Voice Reveals */}
      <section id="planetary-voice-reveals" className="report-section">
        <SectionTitle index="02" title="What Your Voice Reveals" subtitle="Planetary readings and frequency states" icon={<Sparkles size={20} />} />
        <PlanetarySectionVisual section="voiceReveals" report={report} />
        <h3>Frequency states</h3>
        <DataTable headers={['State', 'Condition', 'Meaning']}>
          {(vr.frequency_states || []).map((s) => (
            <tr key={s.status}><td><StatusBadge status={s.status} /></td><td>{s.condition}</td><td>{s.meaning}</td></tr>
          ))}
        </DataTable>
        <h3>Planet frequencies</h3>
        <DataTable headers={['Planet', 'Ruled body areas']}>
          {(vr.planet_frequencies || []).map((p) => (
            <tr key={p.planet}><td className="table-primary">{p.planet}</td><td>{p.ruled_body_areas}</td></tr>
          ))}
        </DataTable>
      </section>

      {/* 03 Executive Summary */}
      <section id="planetary-executive-summary" className="report-section">
        <SectionTitle index="03" title="Executive Summary" subtitle="Composite vitality and priority patterns" icon={<TrendingUp size={20} />} />
        <div className="summary-strip">
          <div><span>Overall vitality</span><strong>{Number(exec.overall_score || 0).toFixed(1)}<small>/100</small></strong></div>
          <div><span>Exalted</span><strong>{exec.planetary_health_summary?.exalted || 0}</strong></div>
          <div><span>Normal</span><strong>{exec.planetary_health_summary?.normal || 0}</strong></div>
          <div><span>Needs attention</span><strong>{(exec.planetary_health_summary?.afflicted || 0) + (exec.planetary_health_summary?.weak || 0) + (exec.planetary_health_summary?.depleted || 0)}</strong></div>
        </div>
        {exec.strongest_planets?.length > 0 && (
          <>
            <h3>Strongest planets</h3>
            <DataTable headers={['Planet', 'Score', 'Body areas']}>
              {exec.strongest_planets.map((s) => (
                <tr key={s.planet}><td className="table-primary">{s.planet}</td><td>{Number(s.score).toFixed(1)}%</td><td>{s.body_areas}</td></tr>
              ))}
            </DataTable>
          </>
        )}
        {exec.most_afflicted_planets?.length > 0 && (
          <>
            <h3>Most afflicted planets</h3>
            <DataTable headers={['Planet', 'Score', 'Body areas', 'Key risk']}>
              {exec.most_afflicted_planets.map((w) => (
                <tr key={w.planet}><td className="table-primary">{w.planet}</td><td>{Number(w.score).toFixed(1)}%</td><td>{w.body_areas}</td><td>{w.key_risk}</td></tr>
              ))}
            </DataTable>
          </>
        )}
      </section>

      {/* 04 Profile at a Glance */}
      <section id="planetary-profile" className="report-section">
        <SectionTitle index="04" title="Profile at a Glance" subtitle="Nine-planet status matrix" icon={<ClipboardCheck size={20} />} />
        <PlanetarySectionVisual section="profile" report={report} />
        <DataTable headers={['Planet', 'Status', 'Score', 'Key body areas']}>
          {profile.map((p) => (
            <tr key={p.planet}><td className="table-primary">{p.planet}</td><td><StatusBadge status={p.status} /></td><td>{Number(p.score).toFixed(1)}%</td><td>{p.key_body_areas}</td></tr>
          ))}
        </DataTable>
      </section>

      {/* 05 Detailed Planetary Analysis */}
      <section id="planetary-detailed" className="report-section">
        <SectionTitle index="05" title="Detailed Planetary Analysis" subtitle="All nine profiles, interpretations, reflections, and recommendations" icon={<Award size={20} />} />
        <div className="planet-detail-list">
          {detailed.map((item, index) => (
            <article className="planet-detail" key={item.planet}>
              <header className="planet-detail-header">
                <div className="planet-number">{String(index + 1).padStart(2, '0')}</div>
                <div><h3>{item.planet}</h3><p>{item.archetype} · Element: {item.element} · {item.temperament}</p></div>
                <div className="planet-detail-score"><strong>{Number(item.score).toFixed(1)}%</strong><StatusBadge status={item.status} /></div>
              </header>
              <div className="mini-score-track"><i style={{ width: `${item.score}%`, background: vizColor(item.status), boxShadow: `0 0 14px ${vizColor(item.status)}55` }} /><span>{Number(item.score).toFixed(1)}%</span></div>
              {item.description && <p className="report-lead">{item.description}</p>}
              <div className="interpretation-block"><h4>Interpretation</h4><p>{item.interpretation}</p></div>
              <div className="reading-grid">
                {item.positive_traits?.length > 0 && <div><h4>Supportive traits</h4><p>{item.positive_traits.join(', ')}</p></div>}
                {item.negative_traits?.length > 0 && <div><h4>Traits to balance</h4><p>{item.negative_traits.join(', ')}</p></div>}
                {item.element && <div><h4>Element</h4><p>{item.element}</p></div>}
                {item.temperament && <div><h4>Temperament</h4><p>{item.temperament}</p></div>}
              </div>
              {item.ruled_nakshatras?.length > 0 && (
                <>
                  <h4>Ruled nakshatras</h4>
                  <DataTable headers={['Nakshatra', 'Reflection theme']}>
                    {item.ruled_nakshatras.map((nk) => (
                      <tr key={nk.name}><td className="table-primary">{nk.name}</td><td>{nk.note}</td></tr>
                    ))}
                  </DataTable>
                </>
              )}
              {item.body_parts_governed?.length > 0 && (
                <>
                  <h4>Body areas traditionally governed</h4>
                  <div className="tag-list">{item.body_parts_governed.map((bp) => <span key={bp}>{bp}</span>)}</div>
                </>
              )}
              {item.preventive_recommendations?.length > 0 && (
                <div className="recommendation-block"><h4>Preventive and supportive recommendations</h4>
                  <ul className="report-list">{item.preventive_recommendations.map((r) => <li key={r}>{r}</li>)}</ul>
                </div>
              )}
            </article>
          ))}
        </div>
      </section>

      {/* 06 Strength Summary */}
      <section id="planetary-strength" className="report-section">
        <SectionTitle index="06" title="Strength Summary" subtitle="Strongest and most vulnerable planetary signals" icon={<Crown size={20} />} />
        <PlanetarySectionVisual section="strength" report={report} />
        {strength.strongest_planets?.length > 0 && (
          <>
            <h3>Strongest planets</h3>
            <DataTable headers={['Planet', 'Score', 'Key strength']}>
              {strength.strongest_planets.map((s) => (
                <tr key={s.planet}><td className="table-primary">{s.planet}</td><td>{Number(s.score).toFixed(1)}%</td><td>{s.key_strength}</td></tr>
              ))}
            </DataTable>
          </>
        )}
        {strength.weakest_planets?.length > 0 && (
          <>
            <h3>Weakest planets</h3>
            <DataTable headers={['Planet', 'Score', 'Key vulnerability']}>
              {strength.weakest_planets.map((w) => (
                <tr key={w.planet}><td className="table-primary">{w.planet}</td><td>{Number(w.score).toFixed(1)}%</td><td>{w.key_vulnerability}</td></tr>
              ))}
            </DataTable>
          </>
        )}
      </section>

      {/* 07 Health Mapping */}
      <section id="planetary-health" className="report-section">
        <SectionTitle index="07" title="Health Mapping" subtitle="Body systems, strengths, and vulnerability areas" icon={<HeartPulse size={20} />} />
        <PlanetarySectionVisual section="health" report={report} />
        {(health.body_systems || []).length > 0 && (
          <>
            <h3>Body system scores</h3>
            <DataTable headers={['System', 'Planets', 'Score']}>
              {health.body_systems.map((s) => (
                <tr key={s.system}><td className="table-primary">{s.system}</td><td>{(s.planets || []).join(', ')}</td><td>{Number(s.score).toFixed(1)}</td></tr>
              ))}
            </DataTable>
          </>
        )}
        {(health.body_blueprint?.strength_areas || []).length > 0 && (
          <div className="interpretation-block"><h4>Strength areas</h4><div className="tag-list">{health.body_blueprint.strength_areas.map((s) => <span key={s}>{s}</span>)}</div></div>
        )}
        {(health.body_blueprint?.vulnerability_areas || []).length > 0 && (
          <div className="interpretation-block"><h4>Vulnerability areas</h4><div className="tag-list">{health.body_blueprint.vulnerability_areas.map((s) => <span key={s}>{s}</span>)}</div></div>
        )}
      </section>

      {/* 08 Preventive Priorities */}
      <section id="planetary-disease" className="report-section">
        <SectionTitle index="08" title="Preventive Priorities" subtitle="Generated risks and recommended checkups" icon={<ShieldAlert size={20} />} />
        <PlanetarySectionVisual section="disease" report={report} />
        {(disease.high_priority || []).length > 0 && (
          <>
            <h3>High-priority planets</h3>
            <DataTable headers={['Planet', 'Risk areas', 'Preventive actions']}>
              {disease.high_priority.map((h) => (
                <tr key={h.planet}><td className="table-primary">{h.planet}</td><td>{h.risk_areas}</td><td>{(h.preventive_actions || []).join(' · ')}</td></tr>
              ))}
            </DataTable>
          </>
        )}
        {(disease.recommended_checkups || []).length > 0 && (
          <>
            <h3>Recommended checkups</h3>
            <DataTable headers={['Checkup', 'Frequency']}>
              {disease.recommended_checkups.map((c) => (
                <tr key={c.checkup}><td className="table-primary">{c.checkup}</td><td>{c.frequency}</td></tr>
              ))}
            </DataTable>
          </>
        )}
      </section>

      {/* 09 Karmic Patterns */}
      <section id="planetary-karmic" className="report-section">
        <SectionTitle index="09" title="Karmic Patterns" subtitle="Dosha analysis and generated life lessons" icon={<Gem size={20} />} />
        <PlanetarySectionVisual section="karmic" report={report} />
        {(karmic.dosha_analysis || []).length > 0 && (
          <>
            <h3>Dosha analysis</h3>
            <DataTable headers={['Dosha type', 'Planets', 'Karmic implication']}>
              {karmic.dosha_analysis.map((d, i) => (
                <tr key={i}><td className="table-primary">{d.dosha_type}</td><td>{(d.affected_planets || []).join(', ')}</td><td>{d.karmic_implication}</td></tr>
              ))}
            </DataTable>
          </>
        )}
        {(karmic.karmic_life_lessons || []).length > 0 && (
          <>
            <h3>Karmic life lessons</h3>
            <ul className="report-list">{karmic.karmic_life_lessons.map((l, i) => <li key={i}><strong>{l.planet}:</strong> {l.lesson}</li>)}</ul>
          </>
        )}
      </section>

      {/* 10 Remedies */}
      <section id="planetary-remedies" className="report-section">
        <SectionTitle index="10" title="Remedies" subtitle="Complete planetary remediation output" icon={<FlaskConical size={20} />} />
        <PlanetarySectionVisual section="remedies" report={report} />
        {remedies.map((r) => (
          <article className="planet-detail" key={r.planet}>
            <header className="planet-detail-header">
              <div className="planet-number">Rx</div>
              <div><h3>{r.planet}</h3><p>{r.status}</p></div>
            </header>
            {r.sound_therapy && (
              <div className="reading-grid">
                <div><h4>Sound therapy</h4><p>{(r.sound_therapy.frequency_sound || '') + ' · ' + (r.sound_therapy.beej_mantra || '') + ' · ' + (r.sound_therapy.planetary_mantra || '')}</p></div>
              </div>
            )}
            {r.gemstone_therapy && (
              <div className="reading-grid">
                <div><h4>Gemstone</h4><p>{r.gemstone_therapy.gemstone} — {r.gemstone_therapy.usage}</p></div>
              </div>
            )}
            {r.dietary && (
              <div className="reading-grid">
                <div><h4>Foods to favor</h4><p>{(r.dietary.foods_to_favor || []).join(', ')}</p></div>
                <div><h4>Foods to avoid</h4><p>{(r.dietary.foods_to_avoid || []).join(', ')}</p></div>
              </div>
            )}
            {r.lifestyle && (
              <div className="reading-grid">
                <div><h4>Yoga asanas</h4><p>{r.lifestyle.yoga_asanas}</p></div>
                <div><h4>Daily routine</h4><p>{r.lifestyle.daily_routine}</p></div>
              </div>
            )}
            {r.color_aroma && (
              <div className="reading-grid">
                <div><h4>Color</h4><p>{r.color_aroma.color}</p></div>
                <div><h4>Essential oil</h4><p>{r.color_aroma.essential_oil}</p></div>
              </div>
            )}
          </article>
        ))}
      </section>

      {/* 11 Balancing Plan */}
      <section id="planetary-balancing" className="report-section">
        <SectionTitle index="11" title="Balancing Plan" subtitle="Generated daily and longer-term integration" icon={<CalendarDays size={20} />} />
        <PlanetarySectionVisual section="balancing" report={report} />
        {Object.entries(balancing).map(([monthKey, plan], idx) => (
          <article className="activation-month" key={monthKey}>
            <span>Month {idx + 1}</span><h3>{plan.goal}</h3>
            {Array.isArray(plan.focus_planets) ? (
              <p><strong>Focus planets:</strong> {plan.focus_planets.join(', ') || '—'}</p>
            ) : plan.focus ? (
              <p><strong>Focus:</strong> {plan.focus}</p>
            ) : null}
            {plan.daily_protocol && (
              <DataTable headers={['Time', 'Protocol']}>
                {Object.entries(plan.daily_protocol).map(([k, v]) => (
                  <tr key={k}><td className="table-primary">{k.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())}</td><td>{v}</td></tr>
                ))}
              </DataTable>
            )}
          </article>
        ))}
      </section>

      {/* 12 Conclusion */}
      <section id="planetary-conclusion" className="report-section">
        <SectionTitle index="12" title="Conclusion" subtitle="Priority actions and closing guidance" icon={<Target size={20} />} />
        <PlanetarySectionVisual section="conclusion" report={report} />
        <div className="summary-strip">
          <div><span>Overall vitality</span><strong>{Number(exec.overall_score || 0).toFixed(1)}<small>/100</small></strong></div>
          <div><span>Strongest</span><strong className="direction-value">{(exec.strongest_planets || []).slice(0, 2).map((p) => p.planet).join(', ') || '—'}</strong></div>
          <div><span>Weakest</span><strong className="direction-value">{(exec.most_afflicted_planets || []).slice(0, 2).map((p) => p.planet).join(', ') || '—'}</strong></div>
          <div><span>Protocol</span><strong>90<small>days</small></strong></div>
        </div>
        {conclusion.karmic_focus && (
          <div className="interpretation-block"><h4>Karmic focus</h4><p>{conclusion.karmic_focus}</p></div>
        )}
        {conclusion.invitation && <blockquote>{conclusion.invitation}</blockquote>}
        {conclusion.quote && <p className="report-lead">{conclusion.quote}</p>}
      </section>

      {/* 13 Appendix */}
      <section id="planetary-appendix" className="report-section">
        <SectionTitle index="13" title="Appendix" subtitle="Complete mapping, glossary, and calculation method" icon={<BookOpen size={20} />} />
        <h3>Complete health mapping</h3>
        <DataTable headers={['Planet', 'Body parts', 'Diseases']}>
          {(appendix.complete_health_mapping || []).map((h) => (
            <tr key={h.planet}><td className="table-primary">{h.planet}</td><td>{h.body_parts}</td><td>{h.diseases}</td></tr>
          ))}
        </DataTable>
        <h3>Glossary</h3>
        <DataTable headers={['Term', 'Definition']}>
          {(appendix.glossary || []).map((g) => (
            <tr key={g.term}><td className="table-primary">{g.term}</td><td>{g.definition}</td></tr>
          ))}
        </DataTable>
        <h3>Calculation method</h3>
        <pre>{appendix.calculation_method}</pre>
        <div className="report-disclaimer">
          <strong>Planetary reflection disclaimer</strong>
          <p>This report is a reflective wellness and development tool based on the supplied VoiceMatrix scoring model. It is not a medical diagnosis or a guarantee of health outcomes. Use qualified professional advice for health decisions.</p>
          <span>VoiceMatrix · {cover.report_id} · {cover.scan_date}</span>
        </div>
      </section>
    </div>
  );
}