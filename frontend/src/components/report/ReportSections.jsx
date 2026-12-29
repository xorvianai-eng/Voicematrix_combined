import { StatusPill, vizColor } from '@/components/viz/ReportViz';
import { ReportSectionVisual } from '@/components/report/ReportCharts';
import { reportSections } from '@/lib/report';

function humanize(key) {
  return String(key).replace(/^(section\d+_)/, '').replace(/_/g, ' ').replace(/\b\w/g, (letter) => letter.toUpperCase());
}
function isScalar(value) { return value == null || ['string', 'number', 'boolean'].includes(typeof value); }
function display(value) { return typeof value === 'boolean' ? (value ? 'Yes' : 'No') : String(value ?? '—'); }
function itemTitle(item, index) {
  return item.nakshatra || item.planet || item.category || item.name || item.title || item.term || item.timeline || item.checkup || item.archetype || `Entry ${index + 1}`;
}

function DataTable({ rows }) {
  const headers = [...new Set(rows.flatMap((row) => Object.keys(row).filter((key) => isScalar(row[key]))))];
  return <div className="table-wrap"><table><thead><tr>{headers.map((key) => <th key={key}>{humanize(key)}</th>)}</tr></thead><tbody>{rows.map((row, index) => <tr key={index}>{headers.map((key) => <td key={key} className={key === headers[0] ? 'table-primary' : ''}>{key === 'status' ? <StatusPill status={row[key]} /> : display(row[key])}</td>)}</tr>)}</tbody></table></div>;
}

const SKIP_KEYS = ['color', 'icon', 'threshold'];
function RenderValue({ value, label, depth = 0 }) {
  if (label && SKIP_KEYS.includes(String(label).toLowerCase())) return null;
  if (value == null || value === '') return null;
  if (isScalar(value)) return <div className="report-scalar-row">{label && <h4>{humanize(label)}</h4>}<p className={typeof value === 'string' && value.includes('\n') ? 'report-preline' : ''}>{display(value)}</p></div>;
  if (Array.isArray(value)) {
    if (!value.length) return null;
    if (value.every(isScalar)) return <div className="report-data-group">{label && <h4>{humanize(label)}</h4>}<ul className="report-list">{value.map((entry, index) => <li key={index}>{display(entry)}</li>)}</ul></div>;
    if (value.every((entry) => entry && typeof entry === 'object' && !Array.isArray(entry)) && value.every((entry) => Object.values(entry).every(isScalar))) {
      return <div className="report-data-group">{label && <h4>{humanize(label)}</h4>}<DataTable rows={value} /></div>;
    }
    return <div className="report-data-group">{label && <h4>{humanize(label)}</h4>}<div className="report-object-list">{value.map((entry, index) => <article className="report-object-row" key={index}>
      {entry && typeof entry === 'object' && !Array.isArray(entry) ? <><h5>{itemTitle(entry, index)}</h5>{Object.entries(entry).filter(([key]) => !['nakshatra', 'planet', 'category', 'name', 'title', 'term', 'timeline', 'checkup', 'archetype'].includes(key)).map(([key, nested]) => <RenderValue key={key} label={key} value={nested} depth={depth + 1} />)}</> : <RenderValue value={entry} depth={depth + 1} />}
    </article>)}</div></div>;
  }
  const entries = Object.entries(value).filter(([, nested]) => nested != null && nested !== '');
  if (!entries.length) return null;
  return <div className={`report-data-group depth-${Math.min(depth, 2)}`}>{label && <h4>{humanize(label)}</h4>}<div className="report-object-list">{entries.map(([key, nested]) => <RenderValue key={key} label={key} value={nested} depth={depth + 1} />)}</div></div>;
}

function DetailedProfiles({ rows }) {
  return <div className="planet-detail-list">{rows.map((item, index) => {
    const name = item.nakshatra || item.planet;
    const description = item.interpretation || item.description;
    const omitted = ['nakshatra', 'planet', 'score', 'status', 'archetype', 'category', 'interpretation', 'description', 'note'];
    return <article className="planet-detail" key={name || index}><header className="planet-detail-header"><div className="planet-number">{String(index + 1).padStart(2, '0')}</div><div><h3>{name}</h3><p>{[item.archetype, item.category, item.planet && item.nakshatra ? item.planet : null].filter(Boolean).join(' · ')}</p></div><div className="planet-detail-score"><strong>{Number(item.score || 0).toFixed(1)}%</strong><StatusPill status={item.status} /></div></header>
      <div className="mini-score-track"><i style={{ width: `${item.score || 0}%`, background: vizColor(item.status), boxShadow: `0 0 14px ${vizColor(item.status)}55` }} /><span>{Number(item.score || 0).toFixed(1)}%</span></div>
      {description && <div className="interpretation-block"><h4>Generated interpretation</h4><p>{description}</p></div>}
      <div className="report-object-list">{Object.entries(item).filter(([key]) => !omitted.includes(key)).map(([key, value]) => <RenderValue key={key} label={key} value={value} />)}</div>
    </article>;
  })}</div>;
}

function AnalysisContent({ value }) {
  const statusRows = (value.status_map || []).map((item) => ({
    ...(item.nakshatra ? { nakshatra: item.nakshatra } : {}),
    ...(item.category ? { category: item.category } : {}),
    ...(item.planet ? { planet: item.planet } : {}),
    ...(item.archetype ? { archetype: item.archetype } : {}),
    score: `${Number(item.score || 0).toFixed(1)}%`, status: item.status,
  }));
  const categoryRows = Object.entries(value.category_breakdown || {}).map(([key, item]) => ({ category: humanize(key), nakshatras: (item.nakshatras || []).join(', ') || 'See detailed readings', score: `${Number(item.score || 0).toFixed(1)}%` }));
  return <>
    {statusRows.length > 0 && <><h3>Complete reading matrix</h3><DataTable rows={statusRows} /></>}
    {categoryRows.length > 0 && <><h3>Category score calculation</h3><DataTable rows={categoryRows} /></>}
    {Object.entries(value.classification || {}).map(([key, items]) => <div className="reflection-row" key={key}><strong>{humanize(key)}</strong><p>{items.length ? items.map((item) => `${item.nakshatra || item.planet} (${Number(item.score || 0).toFixed(1)}% · ${item.status})`).join(', ') : 'No readings in this classification.'}</p></div>)}
  </>;
}

function SectionContent({ sectionKey, value }) {
  if (['detailed_planets', 'detailed_nakshatras', 'section6_detailed_analysis', 'section7_detailed_analysis'].includes(sectionKey) && Array.isArray(value)) return <DetailedProfiles rows={value} />;
  if (['section3_analysis', 'section4_analysis'].includes(sectionKey) && value && typeof value === 'object') return <AnalysisContent value={value} />;
  const content = <RenderValue value={value} />;
  if (value == null || value === '' || (Array.isArray(value) && !value.length) || (typeof value === 'object' && !Array.isArray(value) && !Object.keys(value || {}).length)) {
    return <p className="visual-empty">No additional entries were generated for this section.</p>;
  }
  return content;
}

export function ReportSections({ type, report }) {
  return <div className="full-report career-full-report">{reportSections(type).map((section) => {
    let value = report[section.key];
    // Nakshatra client-facing cleanup: deep-strip scoring internals + musical notes
    if (type === 'nakshatra') {
      const STRIP_KEYS = ['note', 'hits', 'bar', 'base_score', 'calculation_method', 'avg_hits_calculation', 'layer3_note_music'];
      const strip = (o) => {
        if (Array.isArray(o)) return o.map(strip);
        if (o && typeof o === 'object') {
          const out = {};
          for (const [k, v] of Object.entries(o)) {
            if (STRIP_KEYS.includes(k)) continue;
            out[k] = strip(v);
          }
          return out;
        }
        return o;
      };
      value = strip(value);
    }
    return <section id={section.id} className="report-section" key={section.key}>
      <div className="report-section-title"><div className="section-index">{section.index}</div><div><h2>{section.title}</h2><p>{section.subtitle}</p></div></div>
      <ReportSectionVisual type={type} report={report} sectionKey={section.key} />
      <SectionContent sectionKey={section.key} value={value} />
    </section>;
  })}</div>;
}
