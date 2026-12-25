import { NavLink } from 'react-router-dom';
export function ReportSwitcher({ current }) {
    return (<nav className="report-switcher" aria-label="Report type">
      <span>Report series</span>
      <NavLink to="/planetary" className={current === 'planetary' ? 'active' : ''} aria-current={current === 'planetary' ? 'page' : undefined}>Planetary</NavLink>
      <NavLink to="/career" className={current === 'career' ? 'active' : ''} aria-current={current === 'career' ? 'page' : undefined}>Career</NavLink>
      <NavLink to="/money" className={current === 'money' ? 'active' : ''} aria-current={current === 'money' ? 'page' : undefined}>Money</NavLink>
      <NavLink to="/relationship" className={current === 'relationship' ? 'active' : ''} aria-current={current === 'relationship' ? 'page' : undefined}>Relationship</NavLink>
    </nav>);
}
