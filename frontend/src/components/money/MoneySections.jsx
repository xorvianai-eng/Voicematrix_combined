import { Award, BookOpen, CalendarDays, ClipboardCheck, Crown, Flag, Gem, ListChecks, ShieldAlert, Sparkles, Target, TrendingUp, Wallet } from 'lucide-react';
import { StatusPill, vizColor } from '@/components/viz/ReportViz';
import { MoneySectionVisual } from '@/components/money/MoneyCharts';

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
  return <div className="practice-block"><h3>{title}</h3><List>{items.map((item) => <li key={item}>{item}</li>)}</List></div>;
}

export function MoneySections({ report }) {
  const intro = report.section1_introduction || {};
  const states = report.section2_status_definitions || {};
  const analysis = report.section3_analysis || {};
  const concerns = report.section4_areas_of_concern || {};
  const goldenRules = report.section5_golden_rules || [];
  const detailed = report.section6_detailed_analysis || [];
  const dosha = report.section7_dosha_analysis || {};
  const remediation = report.section8_remediation || {};
  const practices = report.section9_daily_practices || {};
  const timeline = report.section10_transformation_timeline || [];
  const success = report.section11_success_indicators || {};
  const conclusion = report.section12_conclusion || {};
  const appendix = report.appendix || {};
  const cover = report.cover || report.cover_page || {};

  return (<div className="full-report career-full-report">
      {/* 01 Introduction */}
      <section id="money-introduction" className="report-section">
        <SectionTitle index="01" title="Introduction" subtitle="Money Nakshatras and the voice as a wealth instrument" icon={<BookOpen size={20} />} />
        <div className="reading-column">
          <p className="report-lead">{intro.what_are_money_nakshatras}</p>
          <p>{intro.how_voice_reveals}</p>
          <p>{intro.cosmic_connection}</p>
        </div>
        <h3>The eight primary Money Nakshatras</h3>
        <div className="tag-list">{(intro.primary_nakshatras || []).map((n) => <span key={n}>{n}</span>)}</div>
      </section>

      {/* 02 Nakshatra States */}
      <section id="money-states" className="report-section">
        <SectionTitle index="02" title="Nakshatra States" subtitle="Status thresholds and financial meanings" icon={<ClipboardCheck size={20} />} />
        <MoneySectionVisual section="states" report={report} />
        <DataTable headers={['State', 'Threshold', 'Description', 'Meaning']}>
          {Object.entries(states).map(([status, def]) => (
            <tr key={status}><td><StatusBadge status={status} /></td><td>{def.threshold}</td><td>{def.description}</td><td>{def.meaning}</td></tr>
          ))}
        </DataTable>
      </section>

      {/* 03 Frequency Analysis */}
      <section id="money-frequency" className="report-section">
        <SectionTitle index="03" title="Frequency Analysis" subtitle="Eight readings, element averages, and classification" icon={<TrendingUp size={20} />} />
        <div className="summary-strip">
          <div><span>Overall money score</span><strong>{Number(analysis.overall_score || 0).toFixed(1)}<small>/100</small></strong></div>
          <div><span>Exalted</span><strong>{(analysis.status_breakdown || {}).EXALTED || 0}</strong></div>
          <div><span>Normal</span><strong>{(analysis.status_breakdown || {}).NORMAL || 0}</strong></div>
          <div><span>Needs activation</span><strong>{((analysis.status_breakdown || {}).WEAK || 0) + ((analysis.status_breakdown || {}).MALEFIC || 0) + ((analysis.status_breakdown || {}).INACTIVE || 0)}</strong></div>
        </div>
        <MoneySectionVisual section="frequency" report={report} />
        <h3>Nakshatra status map</h3>
        <DataTable headers={['Nakshatra', 'Ruling planet', 'Archetype', 'Score', 'Status']}>
          {(analysis.status_map || []).map((item) => (
            <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.planet}</td><td>{item.archetype}</td><td>{Number(item.score).toFixed(1)}%</td><td><StatusBadge status={item.status} /></td></tr>
          ))}
        </DataTable>
      </section>

      {/* 04 Areas of Concern */}
      <section id="money-concerns" className="report-section">
        <SectionTitle index="04" title="Areas of Concern" subtitle="Prioritised financial activation areas" icon={<ShieldAlert size={20} />} />
        <MoneySectionVisual section="concerns" report={report} />
        {(concerns.priority_list || []).length ? (
          <DataTable headers={['Priority', 'Nakshatra', 'Status', 'Current', 'Target', 'Impact']}>
            {concerns.priority_list.map((item) => (
              <tr key={item.nakshatra}><td>{item.priority}</td><td className="table-primary">{item.nakshatra}</td><td><StatusBadge status={item.status} /></td><td>{Number(item.current_score).toFixed(1)}%</td><td>{item.target_score}%</td><td>{item.impact}</td></tr>
            ))}
          </DataTable>
        ) : <p>No concern-priority items were generated for this scan.</p>}
        <div className="interpretation-block"><h4>Combined impact</h4><p>{concerns.combined_impact}</p></div>
      </section>

      {/* 05 Golden Rules */}
      <section id="money-golden-rules" className="report-section">
        <SectionTitle index="05" title="Golden Rules" subtitle="The operating principle for every Money Nakshatra" icon={<Gem size={20} />} />
        <MoneySectionVisual section="goldenRules" report={report} />
        <DataTable headers={['Nakshatra', 'Core requirement', 'When honored', 'When violated']}>
          {goldenRules.map((item) => (
            <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.core_requirement}</td><td>{item.when_honored}</td><td>{item.when_violated}</td></tr>
          ))}
        </DataTable>
      </section>

      {/* 06 Detailed Nakshatra Readings */}
      <section id="money-detailed" className="report-section">
        <SectionTitle index="06" title="Detailed Nakshatra Readings" subtitle="Complete generated interpretation for every reading" icon={<Wallet size={20} />} />
        <div className="planet-detail-list">
          {detailed.map((item, index) => (
            <article className="planet-detail" key={item.nakshatra}>
              <header className="planet-detail-header">
                <div className="planet-number">{String(index + 1).padStart(2, '0')}</div>
                <div><h3>{item.nakshatra}</h3><p>{item.archetype} · {item.planet}</p></div>
                <div className="planet-detail-score"><strong>{Number(item.score).toFixed(1)}%</strong><StatusBadge status={item.status} /></div>
              </header>
              <div className="mini-score-track"><i style={{ width: `${item.score}%`, background: vizColor(item.status), boxShadow: `0 0 14px ${vizColor(item.status)}55` }} /><span>{Number(item.score).toFixed(1)}%</span></div>
              <div className="interpretation-block"><h4>Money interpretation</h4><p>{item.interpretation}</p></div>
              <div className="reading-grid">
                <div><h4>Golden rule</h4><p>{item.golden_rule}</p></div>
                <div><h4>When honored</h4><p>{item.when_honored}</p></div>
                <div><h4>When violated</h4><p>{item.when_violated}</p></div>
              </div>
              <div className="recommendation-block"><h4>Anti-patterns to avoid</h4><ul className="report-list">{(item.anti_patterns || []).map((pattern) => <li key={pattern}>{pattern}</li>)}</ul></div>
            </article>
          ))}
        </div>
      </section>

      {/* 07 Dosha Analysis */}
      <section id="money-dosha" className="report-section">
        <SectionTitle index="07" title="Dosha Analysis" subtitle="Violated rules, patterns, and financial consequences" icon={<Target size={20} />} />
        <MoneySectionVisual section="dosha" report={report} />
        {(dosha.dosha_nakshatras || []).length ? (
          <DataTable headers={['Nakshatra', 'Violated rule', 'Financial consequence']}>
            {dosha.dosha_nakshatras.map((d) => (
              <tr key={d.nakshatra}><td className="table-primary">{d.nakshatra}</td><td>{d.violated_rule}</td><td>{d.financial_consequence}</td></tr>
            ))}
          </DataTable>
        ) : <p>No active dosha readings in this scan.</p>}
        <div className="root-cause-list">
          {[['Violated rules', 'violated_rules'], ['Psychological patterns', 'psychological_patterns'], ['Emotional blocks', 'emotional_blocks'], ['Karmic lessons', 'karmic_lessons']].map(([label, key]) => {
            const items = (dosha.root_causes || {})[key] || [];
            if (!items.length) return null;
            return <article className="root-cause-item" key={key}><header><h3>{label}</h3></header><ul className="report-list">{items.map((x) => <li key={x}>{x}</li>)}</ul></article>;
          })}
        </div>
        {(dosha.cost_of_violation || []).length ? (
          <div className="interpretation-block"><h4>The cost of violation</h4><ul className="report-list">{dosha.cost_of_violation.map((x) => <li key={x}>{x}</li>)}</ul></div>
        ) : null}
      </section>

      {/* 08 Remediation Protocol */}
      <section id="money-remediation" className="report-section">
        <SectionTitle index="08" title="Remediation Protocol" subtitle="First principles and three-month activation sequence" icon={<CalendarDays size={20} />} />
        <MoneySectionVisual section="remediation" report={report} />
        {(remediation.first_principles || []).length ? (
          <>
            <h3>First principles</h3>
            <DataTable headers={['Nakshatra', 'Stop', 'Start']}>
              {remediation.first_principles.map((f) => (
                <tr key={f.nakshatra}><td className="table-primary">{f.nakshatra}</td><td>{f.stop}</td><td>{f.start}</td></tr>
              ))}
            </DataTable>
          </>
        ) : null}
        <div className="activation-list">
          {Object.entries(remediation.activation_plan || {}).map(([monthKey, mp], idx) => (
            <article className="activation-month" key={monthKey}>
              <span>Month {idx + 1}</span><h3>{mp.title}</h3>
              <p><strong>Goal:</strong> {mp.goal}</p>
              <DataTable headers={['Area', 'Protocol', 'Commitment']}>
                {(mp.focus_areas || []).map((a) => <tr key={`${a.area}-${a.protocol}`}><td className="table-primary">{a.area}</td><td>{a.protocol}</td><td>{a.commitment}</td></tr>)}
              </DataTable>
            </article>
          ))}
        </div>
      </section>

      {/* 09 Daily Practices */}
      <section id="money-practices" className="report-section">
        <SectionTitle index="09" title="Daily Practices" subtitle="Morning, workday, evening, and weekly integration" icon={<Sparkles size={20} />} />
        <MoneySectionVisual section="practices" report={report} />
        <div className="practice-grid">
          <ListBlock title="Morning ritual" items={practices.morning_ritual || []} ordered />
          <ListBlock title="Workday integration" items={practices.workday_integration || []} ordered />
          <ListBlock title="Evening practice" items={practices.evening_practice || []} />
          <ListBlock title="Weekly review" items={practices.weekly_review || []} />
        </div>
      </section>

      {/* 10 Transformation Timeline */}
      <section id="money-timeline" className="report-section">
        <SectionTitle index="10" title="Transformation Timeline" subtitle="Generated milestones and expectations" icon={<Flag size={20} />} />
        <MoneySectionVisual section="timeline" report={report} />
        <DataTable headers={['Timeline', 'Expected shift', 'Milestone']}>
          {timeline.map((item) => (
            <tr key={item.timeline}><td className="table-primary">{item.timeline}</td><td>{item.expectation}</td><td>{item.milestone}</td></tr>
          ))}
        </DataTable>
      </section>

      {/* 11 Success Indicators */}
      <section id="money-success" className="report-section">
        <SectionTitle index="11" title="Success Indicators" subtitle="Measured baseline and progress markers" icon={<TrendingUp size={20} />} />
        <MoneySectionVisual section="success" report={report} />
        <div className="success-grid">
          {Object.entries(success).map(([stage, items]) => {
            const label = { baseline: 'Measured baseline', month1_check_in: 'Month 1', month2_check_in: 'Month 2', month3_check_in: 'Month 3' }[stage] || stage;
            return <ListBlock key={stage} title={label} items={items || []} />;
          })}
        </div>
      </section>

      {/* 12 Conclusion */}
      <section id="money-conclusion" className="report-section">
        <SectionTitle index="12" title="Conclusion" subtitle="Strengths, growth areas, and immediate actions" icon={<Crown size={20} />} />
        <div className="summary-strip">
          <div><span>Overall score</span><strong>{Number(conclusion.overall_score || 0).toFixed(1)}<small>/100</small></strong></div>
          <div><span>Wealth superpowers</span><strong className="direction-value">{(conclusion.wealth_superpowers || []).join(', ') || '—'}</strong></div>
          <div><span>Growth areas</span><strong className="direction-value">{(conclusion.growth_areas || []).join(', ') || '—'}</strong></div>
          <div><span>Protocol</span><strong>90<small>days</small></strong></div>
        </div>
        {conclusion.primary_golden_rule ? (
          <div className="interpretation-block"><h4>Primary golden rule</h4><p>{conclusion.primary_golden_rule}</p></div>
        ) : null}
        {(conclusion.price_of_violation || []).length ? (
          <div className="recommendation-block"><h4>Price of violation</h4><ul className="report-list">{conclusion.price_of_violation.map((x) => <li key={x}>{x}</li>)}</ul></div>
        ) : null}
        <ListBlock title="Immediate actions" items={conclusion.immediate_actions || []} ordered />
        {conclusion.follow_up ? (
          <div className="interpretation-block"><h4>Follow-up cadence</h4><ul className="report-list">{Object.entries(conclusion.follow_up).map(([k, v]) => <li key={k}><strong>{k.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase())}:</strong> {v}</li>)}</ul></div>
        ) : null}
      </section>

      {/* 13 Appendix */}
      <section id="money-appendix" className="report-section">
        <SectionTitle index="13" title="Appendix" subtitle="Complete mapping, glossary, calculation method, and use disclaimer" icon={<BookOpen size={20} />} />
        <h3>Complete Money Nakshatra mapping</h3>
        <DataTable headers={['Nakshatra', 'Planet', 'Element', 'Chakra', 'Deity', 'Symbol', 'Archetype', 'Golden rule']}>
          {(appendix.complete_mapping || []).map((item) => (
            <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.planet}</td><td>{item.element}</td><td>{item.chakra}</td><td>{item.deity}</td><td>{item.symbol}</td><td>{item.wealth_archetype}</td><td>{item.golden_rule}</td></tr>
          ))}
        </DataTable>
        <h3>Glossary</h3>
        <DataTable headers={['Term', 'Definition']}>
          {(appendix.glossary || []).map((item) => (
            <tr key={item.term}><td className="table-primary">{item.term}</td><td>{item.definition}</td></tr>
          ))}
        </DataTable>
        <h3>Calculation method</h3>
        <pre>{appendix.calculation_method}</pre>
        <div className="report-disclaimer">
          <strong>Money reflection disclaimer</strong>
          <p>This report is a reflective financial-development tool based on the supplied VoiceMatrix scoring model. It does not guarantee income, wealth, business success, or investment outcomes. Use independent qualified advice for financial decisions.</p>
          <span>VoiceMatrix · {cover.report_id} · {cover.scan_date}</span>
        </div>
      </section>
    </div>
  );
}