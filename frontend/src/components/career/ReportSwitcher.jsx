import { NavLink } from 'react-router-dom';
export function ReportSwitcher({ current }) {
    return (<nav className="report-switcher" aria-label="Report type">
      <span>Report series</span>
      <NavLink to="/app/astro" className={current === 'planetary' ? 'active' : ''} aria-current={current === 'planetary' ? 'page' : undefined}>Planetary</NavLink>
      <NavLink to="/career" className={current === 'career' ? 'active' : ''} aria-current={current === 'career' ? 'page' : undefined}>Career Nakshatra</NavLink>
    </nav>);
}
