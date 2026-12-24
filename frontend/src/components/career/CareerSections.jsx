import { Award, BookOpen, BriefcaseBusiness, CalendarDays, ClipboardCheck, Compass, Crown, Flag, Gem, ListChecks, ShieldAlert, Sparkles, Target, TrendingUp } from 'lucide-react';
import { StatusPill, vizColor } from '@/components/viz/ReportViz';
import { CareerSectionVisual } from '@/components/career/CareerCharts';

function SectionTitle({ index, title, subtitle, icon }) {
  return (
    <div className="report-section-title">
      <div className="section-index">{icon ?? index}</div>
      <div><span>{index}</span><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>
    </div>
  );
}

function StatusBadge({ status }) {
  return <StatusPill status={status} />;
}

function DataTable({ headers, children }) {
  return <div className="table-wrap"><table><thead><tr>{headers.map((header) => <th key={header}>{header}</th>)}</tr></thead><tbody>{children}</tbody></table></div>;
}

function ListBlock({ title, items, ordered = false }) {
    const List = ordered ? 'ol' : 'ul';
    return <div className="practice-block"><h3>{title}</h3><List>{items.map((item) => <li key={item}>{item}</li>)}</List></div>;
}
export function CareerSections({ report }) {
    const introduction = report.section1_introduction;
    const states = report.section3_status_definitions;
    const analysis = report.section4_analysis;
    const recommendations = report.section9_career_recommendations;
    const conclusion = report.section16_conclusion;
    return (<div className="full-report career-full-report">
      <section id="career-introduction" className="report-section">
        <SectionTitle index="01" title="Introduction" subtitle="Career Nakshatras and the voice as a professional instrument" icon={<BookOpen size={20}/>}/>
        <div className="reading-column">
          <p className="report-lead">{introduction.what_are_career_nakshatras}</p>
          <p>{introduction.voice_as_instrument}</p>
          <p>{introduction.how_transforms}</p>
        </div>
        <h3>The five career energies</h3>
        <DataTable headers={['Category', 'Core energy', 'Career Nakshatras']}>
          {introduction.five_categories_table.map((item) => <tr key={item.category}><td className="table-primary">{item.category}</td><td>{item.core_energy}</td><td>{item.nakshatras}</td></tr>)}
        </DataTable>
      </section>

      <section id="career-categories" className="report-section">
        <SectionTitle index="02" title="Five Career Categories" subtitle="The complete professional archetype framework" icon={<Compass size={20}/>}/>
        <CareerSectionVisual section="categories" report={report}/>
        <div className="career-category-grid">
          {report.section2_categories.map((category, index) => (<article className="career-category-card" key={category.key}>
              <span className="category-number">0{index + 1} · {category.key}</span>
              <h3>{category.name}</h3>
              <p>{category.narrative}</p>
              <dl><div><dt>Core energy</dt><dd>{category.core_energy}</dd></div><div><dt>Best suited to</dt><dd>{category.best_for}</dd></div></dl>
              <div className="tag-list">{category.nakshatras.map((item) => <span key={item}>{item}</span>)}</div>
            </article>))}
        </div>
      </section>

      <section id="career-states" className="report-section">
        <SectionTitle index="03" title="Career Nakshatra States" subtitle="Status definitions, thresholds, and the twelve-point reference" icon={<ClipboardCheck size={20}/>}/>
        <CareerSectionVisual section="states" report={report}/>
        <DataTable headers={['State', 'Score range', 'Description', 'Career meaning']}>
          {Object.entries(states.status_definitions).map(([status, definition]) => <tr key={status}><td><StatusBadge status={status}/></td><td>{states.score_ranges[status] ?? 'No detected signal'}</td><td>{definition.description}</td><td>{definition.meaning}</td></tr>)}
        </DataTable>
        <h3>Twelve Career Nakshatra reference</h3>
        <DataTable headers={['Nakshatra', 'Category', 'Ruling planet', 'Archetype']}>
          {states.nakshatra_reference.map((item) => <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.category}</td><td>{item.planet}</td><td>{item.archetype}</td></tr>)}
        </DataTable>
      </section>

      <section id="career-frequency" className="report-section">
        <SectionTitle index="04" title="Frequency Analysis" subtitle="Twelve scores, five category averages, and every generated interpretation" icon={<TrendingUp size={20}/>}/>
        <div className="summary-strip">
          <div><span>Overall career score</span><strong>{analysis.overall_score.toFixed(1)}<small>/100</small></strong></div>
          <div><span>Exalted</span><strong>{analysis.status_breakdown.EXALTED}</strong></div>
          <div><span>Normal</span><strong>{analysis.status_breakdown.NORMAL}</strong></div>
          <div><span>Needs activation</span><strong>{analysis.status_breakdown.WEAK + analysis.status_breakdown.MALEFIC + analysis.status_breakdown.INACTIVE}</strong></div>
        </div>
        <CareerSectionVisual section="frequency" report={report}/>
        <h3>Nakshatra status map</h3>
        <DataTable headers={['Nakshatra', 'Category', 'Planet', 'Archetype', 'Score', 'Status']}>
          {analysis.status_map.map((item) => <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.category}</td><td>{item.planet}</td><td>{item.archetype}</td><td>{item.score.toFixed(1)}%</td><td><StatusBadge status={item.status}/></td></tr>)}
        </DataTable>
        <h3>Category score calculation</h3>
        <DataTable headers={['Category', 'Included Nakshatras', 'Average score']}>
          {Object.entries(analysis.category_breakdown).map(([key, item]) => <tr key={key}><td className="table-primary">{key}</td><td>{item.nakshatras.join(', ')}</td><td>{item.score.toFixed(1)}%</td></tr>)}
        </DataTable>
        <h3>Detailed Nakshatra readings</h3>
        <div className="planet-detail-list">
          {report.detailed_analysis.map((item, index) => (<article className="planet-detail" key={item.nakshatra}>
              <header className="planet-detail-header">
                <div className="planet-number">{String(index + 1).padStart(2, '0')}</div>
                <div><h3>{item.nakshatra}</h3><p>{item.archetype} · {item.category} · {item.planet}</p></div>
                <div className="planet-detail-score"><strong>{item.score.toFixed(1)}%</strong><StatusBadge status={item.status}/></div>
              </header>
              <div className="mini-score-track"><i style={{ width: `${item.score}%`, background: vizColor(item.status), boxShadow: `0 0 14px ${vizColor(item.status)}55` }}/><span>{item.score.toFixed(1)}%</span></div>
              <div className="interpretation-block"><h4>Career interpretation</h4><p>{item.interpretation}</p></div>
              <div className="reading-grid">
                <div><h4>Career expression</h4><p>{item.career_expression}</p></div>
                <div><h4>Golden rule</h4><p>{item.golden_rule}</p></div>
                <div><h4>When honored</h4><p>{item.when_honored}</p></div>
                <div><h4>When violated</h4><p>{item.when_violated}</p></div>
              </div>
              <div className="recommendation-block"><h4>Anti-patterns to avoid</h4><ul className="report-list">{item.anti_patterns.map((pattern) => <li key={pattern}>{pattern}</li>)}</ul></div>
            </article>))}
        </div>
      </section>

      <section id="career-category-analysis" className="report-section">
        <SectionTitle index="05" title="Career Category Analysis" subtitle="Complete category narratives, member readings, and profession lists" icon={<BriefcaseBusiness size={20}/>}/>
        <div className="career-analysis-list">
          {report.section5_category_analysis.categories.map((category) => (<article className="career-analysis-category" key={category.category_key}>
              <header><div><span>{category.category_key}</span><h3>{category.category_name}</h3></div><strong>{category.score.toFixed(1)}%</strong></header>
              <div className="mini-score-track category-score-track"><i style={{ width: `${category.score}%` }}/><span>{category.score.toFixed(1)}%</span></div>
              <p className="report-lead">{category.what_this_means}</p>
              <DataTable headers={['Nakshatra', 'Score', 'Status', 'Career expression']}>
                {category.nakshatra_rows.map((item) => <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.score.toFixed(1)}%</td><td><StatusBadge status={item.status}/></td><td>{item.career_expression}</td></tr>)}
              </DataTable>
              <h4>Ideal career directions</h4>
              <div className="profession-grid">{category.ideal_careers.map((career) => <div key={career.title}><strong>{career.title}</strong><p>{career.description}</p></div>)}</div>
            </article>))}
        </div>
      </section>

      <section id="career-concerns" className="report-section">
        <SectionTitle index="06" title="Areas of Concern" subtitle="Prioritised activation areas and their combined professional impact" icon={<ShieldAlert size={20}/>}/>
        <CareerSectionVisual section="concerns" report={report}/>
        {report.section6_areas_of_concern.priority_list.length ? <DataTable headers={['Priority', 'Nakshatra', 'Category', 'Status', 'Current', 'Target', 'Impact']}>
          {report.section6_areas_of_concern.priority_list.map((item) => <tr key={item.nakshatra}><td>{item.priority}</td><td className="table-primary">{item.nakshatra}</td><td>{item.category}</td><td><StatusBadge status={item.status}/></td><td>{item.current_score.toFixed(1)}%</td><td>{item.target_score}%</td><td>{item.impact}</td></tr>)}
        </DataTable> : <p>No concern-priority items were generated for this scan.</p>}
        <div className="interpretation-block"><h4>Combined impact</h4><p>{report.section6_areas_of_concern.combined_impact}</p></div>
      </section>

      <section id="career-superpowers" className="report-section">
        <SectionTitle index="07" title="Career Superpowers" subtitle="Exalted strengths and the conditions that bring them forward" icon={<Crown size={20}/>}/>
        {report.section7_superpowers.list.length ? <div className="superpower-grid">{report.section7_superpowers.list.map((item) => (<article className="superpower-item" key={item.nakshatra}>
            <header><div><span>{item.category} · {item.planet}</span><h3>{item.nakshatra}</h3><p>{item.archetype}</p></div><strong>{item.score.toFixed(1)}%</strong></header>
            <p>{item.interpretation}</p>
            <dl><div><dt>Golden rule</dt><dd>{item.golden_rule}</dd></div><div><dt>Career expression</dt><dd>{item.career_expression}</dd></div><div><dt>When honored</dt><dd>{item.when_honored}</dd></div><div><dt>When violated</dt><dd>{item.when_violated}</dd></div></dl>
            <ul className="report-list">{item.anti_patterns.map((pattern) => <li key={pattern}>{pattern}</li>)}</ul>
          </article>))}</div> : <p>No Nakshatra crosses the Exalted threshold in this scan. The category analysis identifies the strongest available directions.</p>}
        <div className="interpretation-block"><h4>How to leverage these strengths</h4><p>{report.section7_superpowers.how_to_leverage}</p></div>
      </section>

      <section id="career-golden-rules" className="report-section">
        <SectionTitle index="08" title="Golden Rules" subtitle="The operating principle for every Career Nakshatra" icon={<Gem size={20}/>}/>
        <DataTable headers={['Nakshatra', 'Core requirement', 'When honored', 'When violated']}>
          {report.section8_golden_rules.map((item) => <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.core_requirement}</td><td>{item.when_honored}</td><td>{item.when_violated}</td></tr>)}
        </DataTable>
      </section>

      <section id="career-recommendations" className="report-section">
        <SectionTitle index="09" title="Career Recommendations" subtitle="Natural direction, secondary strengths, growth areas, and ranked professions" icon={<Award size={20}/>}/>
        <CareerSectionVisual section="recommendations" report={report}/>
        <div className="summary-strip career-direction-strip">
          <div><span>Natural direction</span><strong className="direction-value">{recommendations.natural_direction}</strong></div>
          <div><span>Growth direction</span><strong className="direction-value">{recommendations.growth_direction}</strong></div>
        </div>
        {[recommendations.primary, recommendations.secondary].map((direction, index) => (<article className="career-direction" key={direction.category_key}>
            <header><div><span>{index === 0 ? 'Primary direction' : 'Secondary direction'}</span><h3>{direction.category}</h3></div><strong>{direction.score.toFixed(1)}%</strong></header>
            <p>{direction.why_fits}</p>
            <div className="tag-list">{direction.top_nakshatras.map((item) => <span key={item.nakshatra}>{item.nakshatra} · {item.score.toFixed(1)}% · {item.status}</span>)}</div>
            <div className="profession-grid">{direction.careers.map((career) => <div key={career.title}><strong>{career.title}</strong><p>{career.description}</p></div>)}</div>
          </article>))}
        <h3>Top five ranked careers</h3>
        <DataTable headers={['Rank', 'Career', 'Description', 'Source category', 'Category score']}>
          {recommendations.top_5_careers.map((item, index) => <tr key={item.career}><td>{index + 1}</td><td className="table-primary">{item.career}</td><td>{item.description}</td><td>{item.from_category}</td><td>{item.category_score.toFixed(1)}%</td></tr>)}
        </DataTable>
        <h3>Categories requiring conscious activation</h3>
        {recommendations.caution_categories.length ? recommendations.caution_categories.map((item) => <div className="reflection-row" key={item.category_key}><strong>{item.category} · {item.score.toFixed(1)}%</strong><p>{item.reason}</p></div>) : <p>No category is flagged for caution in this scan.</p>}
      </section>

      <section id="career-dos-donts" className="report-section">
        <SectionTitle index="10" title="Dos and Don’ts" subtitle="Practical expressions to encourage and patterns to interrupt" icon={<ListChecks size={20}/>}/>
        <div className="two-column-report dos-donts-grid">
          <ListBlock title="Do" items={report.section10_dos_donts.dos}/>
          <ListBlock title="Don’t" items={report.section10_dos_donts.donts}/>
        </div>
      </section>

      <section id="career-root-cause" className="report-section">
        <SectionTitle index="11" title="Root Cause Analysis" subtitle="How blocked and weak readings combine within each category" icon={<Target size={20}/>}/>
        <CareerSectionVisual section="rootCause" report={report}/>
        {report.section11_root_cause.category_analysis.length ? report.section11_root_cause.category_analysis.map((category) => (<article className="root-cause-item" key={category.category}>
            <header><h3>{category.category}</h3><strong>{category.category_score.toFixed(1)}%</strong></header>
            <p>{category.root_cause}</p>
            <div className="two-column-report">
              <div><h4>Blocked Nakshatras</h4>{category.blocked_nakshatras.length ? <div className="tag-list">{category.blocked_nakshatras.map((item) => <span key={item.nakshatra}>{item.nakshatra} · {item.score.toFixed(1)}% · {item.status}</span>)}</div> : <p>No blocked members.</p>}</div>
              <div><h4>Weak Nakshatras</h4>{category.weak_nakshatras.length ? <div className="tag-list">{category.weak_nakshatras.map((item) => <span key={item.nakshatra}>{item.nakshatra} · {item.score.toFixed(1)}% · {item.status}</span>)}</div> : <p>No weak members.</p>}</div>
            </div>
          </article>)) : <p>No category-level root-cause pattern was generated for this scan.</p>}
        <div className="interpretation-block"><h4>Complete pattern cycle</h4><p>{report.section11_root_cause.complete_cycle}</p></div>
      </section>

      <section id="career-activation" className="report-section">
        <SectionTitle index="12" title="Activation Protocol" subtitle="The complete three-month sequence, focus areas, and commitments" icon={<CalendarDays size={20}/>}/>
        <CareerSectionVisual section="activation" report={report}/>
        <div className="activation-list">
          {Object.entries(report.section12_activation_plan).map(([month, plan], index) => (<article className="activation-month" key={month}>
              <span>Month {index + 1}</span><h3>{plan.focus}</h3>
              <p><strong>Focus Nakshatras:</strong> {plan.focus_nakshatras.length ? plan.focus_nakshatras.join(', ') : 'All protocol areas listed below'}</p>
              <DataTable headers={['Area', 'Protocol', 'Commitment']}>
                {plan.protocol.map((item) => <tr key={`${item.area}-${item.protocol}`}><td className="table-primary">{item.area}</td><td>{item.protocol}</td><td>{item.commitment}</td></tr>)}
              </DataTable>
            </article>))}
        </div>
      </section>

      <section id="career-daily-practices" className="report-section">
        <SectionTitle index="13" title="Daily Practices" subtitle="Morning, workday, evening, and weekly integration" icon={<Sparkles size={20}/>}/>
        <CareerSectionVisual section="practices" report={report}/>
        <div className="practice-grid">
          <ListBlock title="Morning ritual" items={report.section13_daily_practices.morning_ritual} ordered/>
          <ListBlock title="Workday integration" items={report.section13_daily_practices.workday_integration} ordered/>
          <ListBlock title="Evening review" items={report.section13_daily_practices.evening_review}/>
          <ListBlock title="Weekly review" items={report.section13_daily_practices.weekly_review}/>
        </div>
      </section>

      <section id="career-timeline" className="report-section">
        <SectionTitle index="14" title="Transformation Timeline" subtitle="Seven stages from first awareness to sustained professional expression" icon={<Flag size={20}/>}/>
        <CareerSectionVisual section="timeline" report={report}/>
        <DataTable headers={['Timeline', 'Expected shift', 'Milestone']}>
          {report.section14_transformation_timeline.map((item) => <tr key={item.timeline}><td className="table-primary">{item.timeline}</td><td>{item.expectation}</td><td>{item.milestone}</td></tr>)}
        </DataTable>
      </section>

      <section id="career-success" className="report-section">
        <SectionTitle index="15" title="Success Indicators" subtitle="A measured baseline and practical signs of progress" icon={<TrendingUp size={20}/>}/>
        <CareerSectionVisual section="success" report={report}/>
        <div className="success-grid">
          {Object.entries(report.section15_success_indicators).map(([stage, items]) => <ListBlock key={stage} title={stage === 'baseline' ? 'Measured baseline' : `Month ${stage.slice(-1)}`} items={items}/>)}
        </div>
      </section>

      <section id="career-conclusion" className="report-section">
        <SectionTitle index="16" title="Conclusion" subtitle="Your immediate professional focus and next actions" icon={<ClipboardCheck size={20}/>}/>
        <div className="summary-strip">
          <div><span>Overall score</span><strong>{conclusion.overall_score.toFixed(1)}<small>/100</small></strong></div>
          <div><span>Natural category</span><strong className="direction-value">{conclusion.natural_category}</strong></div>
          <div><span>Growth category</span><strong className="direction-value">{conclusion.growth_category}</strong></div>
          <div><span>Protocol</span><strong>90<small>days</small></strong></div>
        </div>
        <div className="interpretation-block"><h4>Recurring pattern</h4><p>{conclusion.recurring_pattern}</p></div>
        <ListBlock title="Immediate actions" items={conclusion.immediate_actions} ordered/>
        <blockquote>{conclusion.invitation}</blockquote>
      </section>

      <section id="career-appendix" className="report-section">
        <SectionTitle index="17" title="Appendix" subtitle="Complete mapping, glossary, calculation method, and use disclaimer" icon={<BookOpen size={20}/>}/>
        <h3>Complete Career Nakshatra mapping</h3>
        <DataTable headers={['Nakshatra', 'Category', 'Planet', 'Element', 'Chakra', 'Deity', 'Archetype', 'Golden rule']}>
          {report.section17_appendix.complete_mapping.map((item) => <tr key={item.nakshatra}><td className="table-primary">{item.nakshatra}</td><td>{item.category}</td><td>{item.planet}</td><td>{item.element}</td><td>{item.chakra}</td><td>{item.deity}</td><td>{item.archetype}</td><td>{item.golden_rule}</td></tr>)}
        </DataTable>
        <h3>Glossary</h3>
        <DataTable headers={['Term', 'Definition']}>
          {report.section17_appendix.glossary.map((item) => <tr key={item.term}><td className="table-primary">{item.term}</td><td>{item.definition}</td></tr>)}
        </DataTable>
        <h3>Calculation method</h3>
        <pre>{report.section17_appendix.calculation_method}</pre>
        <div className="report-disclaimer">
          <strong>Career reflection disclaimer</strong>
          <p>This report is a reflective career-development tool based on the supplied VoiceMatrix scoring model. It does not guarantee employment, income, promotion, business success, or suitability for a profession. Use it alongside your experience, qualifications, circumstances, and independent professional advice.</p>
          <span>VoiceMatrix · {report.cover_page.report_id} · {report.cover_page.scan_date}</span>
        </div>
      </section>
    </div>);
}
