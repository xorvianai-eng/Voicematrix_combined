import { loadReport, escapeHTML, reportShareUrl, validateReport } from './report-service.js';

const $ = (id) => document.getElementById(id);
const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
const hasTimeProbe = new URLSearchParams(location.search).has('t');
let motionPaused = hasTimeProbe || motionPreference.matches;
let sceneApi;

function setupNavigation() {
  const menuButton = $('menu-toggle');
  const navLinks = $('nav-links');
  const closeMenu = () => {
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.setAttribute('aria-label', 'Open navigation');
    navLinks.classList.remove('open');
  };
  menuButton.addEventListener('click', () => {
    const open = menuButton.getAttribute('aria-expanded') !== 'true';
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    navLinks.classList.toggle('open', open);
  });
  navLinks.querySelectorAll('a').forEach((link) => link.addEventListener('click', closeMenu));
  document.addEventListener('keydown', (event) => { if (event.key === 'Escape') closeMenu(); });
  document.addEventListener('click', (event) => { if (!event.target.closest('.nav')) closeMenu(); });
}

function updateMotion() {
  $('motion-toggle').setAttribute('aria-pressed', String(motionPaused));
  $('motion-label').textContent = motionPaused ? 'Play motion' : 'Pause motion';
  sceneApi?.setPaused(motionPaused);
}

function displayValue(report, item) {
  return report.schemaVersion === 2 ? item.displayValue : `${item.score}%`;
}

function valueMarkup(report, item) {
  if (report.schemaVersion === 1) return `${item.score}<small>%</small>`;
  const value = String(item.displayValue);
  const match = value.match(/^(-?\d+(?:\.\d+)?)(.*)$/);
  return match ? `${match[1]}<small>${escapeHTML(match[2])}</small>` : escapeHTML(value);
}

function setHeading(id, title, accent) {
  $(id).innerHTML = `${escapeHTML(title)}<br><em>${escapeHTML(accent)}</em>`;
}

function show(id, visible) {
  $(id).hidden = !visible;
}

function renderInsightList(id, items, isCommon) {
  $(id).innerHTML = items.map((item) => {
    const value = isCommon ? item.displayValue : `${item.score}%`;
    return `<div class="insight-item"><div><strong>${escapeHTML(item.name)}</strong><span>${escapeHTML(value)} · ${escapeHTML(item.status)}</span></div>
    <p>${escapeHTML(item.text)}</p><small>${escapeHTML(item.source)}</small></div>`;
  }).join('');
}

function applyCommonPresentation(report) {
  const p = report.presentation;
  const signalPlural = p.signalPlural.toLowerCase();
  document.querySelector('meta[name="description"]').content = `An interactive three-dimensional review of ${report.meta.title}.`;
  document.querySelector('.brand').setAttribute('aria-label', `VoiceMatrix ${report.reportType} report home`);
  $('hero-eyebrow').textContent = p.eyebrow;
  setHeading('report-title', p.heroTitle, p.heroAccent);
  $('hero-intro').textContent = p.heroIntro;
  $('overall-label').textContent = p.overallLabel;
  $('observatory').setAttribute('aria-label', `Interactive ${report.reportType} frequency visualization`);
  $('mode-nakshatras').textContent = p.signalPlural;
  $('mode-categories').textContent = p.groupPlural.replace(/^./, (letter) => letter.toUpperCase());
  $('frequency-eyebrow').textContent = p.frequencyEyebrow;
  setHeading('frequency-title', p.frequencyTitle, p.frequencyAccent);
  $('frequency-intro').textContent = p.frequencyIntro;
  $('signal-column').textContent = p.signalColumn;
  $('group-column').textContent = p.groupColumn;
  $('value-column').textContent = 'Source value';
  $('signal-table').setAttribute('aria-label', `${report.meta.mapped} ${p.signalPlural} source values`);
  $('category-bars').setAttribute('aria-label', `${p.groupPlural} source values`);
  $('strength-title').textContent = p.strengthTitle;
  $('opportunity-title').textContent = p.opportunityTitle;
  $('strength-label').textContent = p.strengthLabel;
  $('opportunity-label').textContent = p.opportunityLabel;
  $('ranking-eyebrow').textContent = p.rankingEyebrow;
  setHeading('career-title', p.rankingTitle, p.rankingAccent);
  $('ranking-intro').textContent = p.rankingIntro;
  $('ranking-note').textContent = p.rankingNote;
  $('nav-rankings').textContent = 'Rankings';
  $('timeline-eyebrow').textContent = p.timelineEyebrow;
  setHeading('progress-title', p.timelineTitle, p.timelineAccent);
  $('timeline-intro').textContent = p.timelineIntro;
  $('milestone-label').textContent = p.milestoneLabel;
  $('nav-progress').textContent = 'Timeline';
  $('mapped-summary').innerHTML = `<span id="mapped-count">${report.meta.mapped}</span> mapped ${escapeHTML(signalPlural)}<br><span id="category-count">${report.groups.length}</span> ${escapeHTML(p.groupPlural)}`;
  $('source-basis').textContent = `This experience visualizes static values from ${report.meta.source}. It is not connected to a live scan, API or user account.`;
  $('integrity-note').textContent = report.integrityIssues.length
    ? 'The supplied source remains authoritative. Listed discrepancies have not been silently reconciled.'
    : 'No integrity issues were supplied to this adapter. This is not a claim that the source has been independently audited.';
  const disclosures = [...new Set([report.meta.disclaimer, ...report.disclosures])];
  $('methodology-grid').innerHTML = disclosures.map((disclosure, index) => `<p><strong>${index === 0 ? escapeHTML(p.frameworkLabel) : 'REPORT BASIS'}</strong>${escapeHTML(disclosure)}</p>`).join('');
  $('source-title').textContent = report.meta.title;
  $('source-detail').textContent = p.sourceDetail;
  $('footer-report-type').textContent = p.eyebrow;
  // A common JSON document does not imply that its offline PDF has been generated.
  // Print remains available; deployment can enable a direct PDF URL after export.
  $('download-pdf').hidden = true;
}

async function initializeReport(report) {
  const NAKSHATRAS = report.nakshatras;
  const CATEGORIES = report.categories;
  const STATUSES = report.statuses;
  const CAREERS = report.careers;
  const TIMELINE = report.timeline;
  const STATUS_COLORS = report.statusColors;
  const reportId = report.profile.reportId;
  const isCommon = report.schemaVersion === 2;
  const highest = NAKSHATRAS.reduce((a, b) => a.score >= b.score ? a : b);
  const lowest = NAKSHATRAS.reduce((a, b) => a.score <= b.score ? a : b);

  document.title = `${report.meta.title} — ${report.profile.name} — VoiceMatrix`;
  $('profile-name').textContent = report.profile.name;
  $('profile-detail').textContent = report.profile.ageGender;
  $('profile-report-id').textContent = `Report ID · ${reportId}`;
  $('print-report-id').textContent = `${report.profile.name} · ${reportId} · ${report.meta.date}`;
  $('report-edition').innerHTML = '<i></i> PERSONAL REPORT · REVIEW';
  if (isCommon) applyCommonPresentation(report);

  const hasOverall = report.meta.overall !== null && report.meta.overall !== undefined;
  $('overall-score').textContent = hasOverall ? String(report.meta.overall) : 'N/A';
  $('overall-percent').textContent = hasOverall ? '%' : '';
  $('overall-progress').style.strokeDasharray = `${hasOverall ? report.meta.overall : 0} 100`;
  $('overall-basis').textContent = isCommon ? report.meta.overallBasis : 'AS PRINTED IN REPORT';
  $('overall-orbit').setAttribute('aria-label', hasOverall
    ? `${isCommon ? report.presentation.overallLabel : 'Overall career score'} ${report.meta.overall} percent. ${isCommon ? report.meta.overallBasis : 'As printed in the source report'}`
    : `No overall score supplied. ${report.meta.overallBasis}`);
  $('mapped-count').textContent = String(report.meta.mapped);
  $('category-count').textContent = String(CATEGORIES.length);
  $('report-date').textContent = report.meta.date;
  if (!isCommon) {
    $('download-pdf').href = `${import.meta.env.BASE_URL || './'}reports/${encodeURIComponent(reportId)}.pdf`;
    $('download-pdf').setAttribute('download', `VoiceMatrix-${reportId}.pdf`);
  }

  show('category-bars', CATEGORIES.length > 0);
  $('category-bars').style.setProperty('--category-count', Math.max(1, CATEGORIES.length));
  show('mode-categories', CATEGORIES.length > 0);
  show('careers', CAREERS.length > 0);
  show('nav-rankings', CAREERS.length > 0);
  show('progress', TIMELINE.length > 0);
  show('nav-progress', TIMELINE.length > 0);
  show('strength-panel', report.strengths.length > 0);
  show('opportunity-panel', report.opportunities.length > 0);
  show('insight-grid', report.strengths.length > 0 || report.opportunities.length > 0);

  $('category-bars').innerHTML = CATEGORIES.map((category) => `
    <button class="category-item" type="button" data-category="${escapeHTML(category.short)}" aria-label="Inspect ${escapeHTML(category.name)}, ${escapeHTML(displayValue(report, category))}"><div><span>${escapeHTML(category.name)}</span><strong>${valueMarkup(report, category)}</strong></div>
    <div class="category-track"><i style="--score:${category.score}%;--bar-color:${category.color}"></i></div></button>`).join('');

  $('nakshatra-list').innerHTML = NAKSHATRAS.map((item, index) => `
    <button class="nakshatra-row" type="button" data-index="${index}" data-name="${escapeHTML(item.name)}" aria-pressed="${item.name === highest.name}" aria-label="Select ${escapeHTML(item.name)}, ${escapeHTML(displayValue(report, item))}, ${escapeHTML(item.status)}" style="--status-color:${STATUS_COLORS[item.status]}">
      <span class="nakshatra-name"><strong>${escapeHTML(item.name)}</strong><small>${escapeHTML(item.archetype)}${item.planet ? ` · ${escapeHTML(item.planet)}` : ''}</small></span>
      <span class="nakshatra-category">${escapeHTML(isCommon ? item.categoryLabel : item.category)}</span>
      <span class="nakshatra-score"><span><i style="--score:${item.score}%"></i></span><strong>${escapeHTML(displayValue(report, item))}</strong></span>
      <span class="status-pill">${escapeHTML(item.status)}</span>
    </button>`).join('');

  $('career-ranking').innerHTML = CAREERS.map((career, index) => `
    <div class="career-row"><span class="career-rank">${String(index + 1).padStart(2, '0')}</span>
    <span class="career-name"><strong>${escapeHTML(career.name)}</strong><small>${escapeHTML(career.field)}</small></span>
    <span class="career-track"><i style="--match:${career.match}%"></i></span><strong class="career-match">${isCommon ? escapeHTML(career.displayValue) : `${career.match}<small>%</small>`}</strong></div>`).join('');

  $('status-legend').innerHTML = STATUSES.map((status) => `<span style="--status-color:${STATUS_COLORS[status.key]}"><i></i>${escapeHTML(status.name)} <b>${status.count}</b></span>`).join('');
  renderInsightList('strength-list', report.strengths, isCommon);
  renderInsightList('opportunity-list', report.opportunities, isCommon);

  const ranked = [...NAKSHATRAS].sort((a, b) => b.score - a.score);
  if (isCommon) {
    setHeading('pattern-title', `${highest.name} leads.`, `${lowest.name} needs review.`);
    const leaders = ranked.slice(0, 3).map((item) => `${item.name} at ${displayValue(report, item)}`).join(', ');
    $('pattern-summary').textContent = `The strongest visualized signals are ${leaders}. ${lowest.name} has the lowest visual bar at ${displayValue(report, lowest)}. Bar scaling does not replace source values.`;
  } else {
    document.querySelector('.pattern-note h3').innerHTML = `${escapeHTML(highest.name)} leads.<br>${escapeHTML(lowest.name)} needs review.`;
    document.querySelector('.pattern-note > p').textContent = `The strongest mapped signals are ${ranked[0].name} at ${ranked[0].score}%, ${ranked[1].name} at ${ranked[1].score}% and ${ranked[2].name} at ${ranked[2].score}%. ${lowest.name} is the lowest mapped signal at ${lowest.score}%.`;
  }
  $('pattern-lowest').innerHTML = `${escapeHTML(displayValue(report, lowest))}<small>LOWEST</small>`;
  $('pattern-highest').innerHTML = `${escapeHTML(displayValue(report, highest))}<small>HIGHEST</small>`;

  $('integrity-list').innerHTML = report.integrityIssues.map((issue, index) => `
    <article class="integrity-item"><span>ISSUE ${String(index + 1).padStart(2, '0')} · ${escapeHTML(issue.item)}</span>
    <dl><div><dt>Original value</dt><dd>${escapeHTML(issue.original)}</dd></div><div><dt>Actual source location</dt><dd>${escapeHTML(issue.source)}</dd></div>
    <div><dt>Conflicting value / behavior</dt><dd>${escapeHTML(issue.conflict)}</dd></div><div><dt>Required clarification</dt><dd>${escapeHTML(issue.clarification)}</dd></div></dl></article>`).join('');

  function updateRowSelection(name) {
    document.querySelectorAll('.nakshatra-row').forEach((row) => row.setAttribute('aria-pressed', String(row.dataset.name === name)));
  }

  function renderSelection({ kind, item }) {
    if (!item) return;
    if (kind === 'nakshatra') {
      const group = isCommon ? item.categoryLabel : item.category;
      $('selection-kicker').textContent = `${group.toUpperCase()} · ${item.status}`;
      $('selection-kicker').style.color = STATUS_COLORS[item.status];
      $('selection-name').textContent = item.name;
      $('selection-description').textContent = `${item.archetype}${item.planet ? ` · ${item.planet}` : ''}`;
      $('selection-value').innerHTML = valueMarkup(report, item);
      $('selection-expression').textContent = item.expression;
      updateRowSelection(item.name);
    } else if (kind === 'category') {
      $('selection-kicker').textContent = isCommon ? `${report.presentation.groupName.toUpperCase()} · SOURCE GROUP` : 'CAREER CATEGORY · CALCULATED SCORE';
      $('selection-kicker').style.color = item.color;
      $('selection-name').textContent = item.name;
      $('selection-description').textContent = isCommon ? report.presentation.groupPlural : 'Professional category activation';
      $('selection-value').innerHTML = valueMarkup(report, item);
      $('selection-expression').textContent = item.interpretation;
    } else {
      const signalName = isCommon ? report.presentation.signalPlural.toLowerCase() : 'Nakshatra frequencies';
      $('selection-kicker').textContent = `STATUS DISTRIBUTION · ${report.meta.mapped} MAPPED SIGNALS`;
      $('selection-kicker').style.color = STATUS_COLORS[item.key];
      $('selection-name').textContent = item.name;
      $('selection-description').textContent = `${item.count} of ${report.meta.mapped} mapped ${signalName}`;
      $('selection-value').innerHTML = `${item.count}<small> / ${report.meta.mapped}</small>`;
      $('selection-expression').textContent = isCommon ? report.meta.disclaimer : 'Status is part of the report’s astrological interpretation; it is not a scientific aptitude classification.';
    }
  }

  try {
    const { initReportScene } = await import('./scene.js');
    sceneApi = initReportScene({ report, onSelect: renderSelection });
  } catch (error) {
    document.body.classList.add('scene-unavailable');
    $('stage-loading').textContent = '3D view unavailable · All report values remain accessible below';
    console.warn('The interactive 3D report could not be initialized.', error);
  }

  const defaultStatus = isCommon ? (STATUSES.find((status) => status.count > 0) || STATUSES[0]) : (STATUSES[1] || STATUSES[0]);
  const modeDefaults = {
    nakshatras: { counter: `${NAKSHATRAS.length} ${isCommon ? report.presentation.signalPlural.toUpperCase() : 'NAKSHATRAS'}`, selection: { kind: 'nakshatra', item: highest } },
    categories: { counter: `${CATEGORIES.length} ${isCommon ? report.presentation.groupPlural.toUpperCase() : 'CATEGORIES'}`, selection: { kind: 'category', item: CATEGORIES[0] } },
    status: { counter: `${STATUSES.length} STATUS GROUPS`, selection: { kind: 'status', item: defaultStatus } }
  };

  function setMode(mode) {
    if (!modeDefaults[mode] || (mode === 'categories' && !CATEGORIES.length)) return;
    document.querySelectorAll('[data-mode]').forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.mode === mode)));
    $('view-counter').textContent = modeDefaults[mode].counter;
    sceneApi?.setMode(mode);
    renderSelection(modeDefaults[mode].selection);
  }

  document.querySelectorAll('[data-mode]').forEach((button) => button.addEventListener('click', () => setMode(button.dataset.mode)));
  document.querySelectorAll('.nakshatra-row').forEach((row) => row.addEventListener('click', () => {
    const item = NAKSHATRAS[Number(row.dataset.index)];
    setMode('nakshatras');
    sceneApi?.selectNakshatra(item.name);
    renderSelection({ kind: 'nakshatra', item });
  }));
  document.querySelectorAll('.category-item').forEach((button) => button.addEventListener('click', () => {
    const item = CATEGORIES.find((entry) => entry.short === button.dataset.category);
    setMode('categories');
    sceneApi?.selectCategory(item.short);
    renderSelection({ kind: 'category', item });
    $('top').scrollIntoView({ behavior: motionPreference.matches ? 'auto' : 'smooth' });
  }));

  $('show-status').addEventListener('click', () => { setMode('status'); $('top').scrollIntoView({ behavior: motionPreference.matches ? 'auto' : 'smooth' }); });
  $('reset-view').addEventListener('click', () => sceneApi?.resetView());
  $('motion-toggle').addEventListener('click', () => { motionPaused = !motionPaused; updateMotion(); });
  motionPreference.addEventListener('change', (event) => { motionPaused = event.matches; updateMotion(); });
  updateMotion();
  if (isCommon) setMode('nakshatras');
  $('open-notes').addEventListener('click', () => { $('notes-disclosure').open = true; $('data-notes').scrollIntoView({ behavior: motionPreference.matches ? 'auto' : 'smooth' }); });

  if (TIMELINE.length) {
    const maximumDay = TIMELINE.at(-1).end;
    $('day-slider').max = String(maximumDay);
    $('day-slider').setAttribute('aria-label', `Review a day in the ${maximumDay}-day suggested timeline`);
    $('day-total').textContent = String(maximumDay);
    if (isCommon) {
      const tickCount = Math.min(7, maximumDay);
      const ticks = Array.from({ length: tickCount }, (_, index) => tickCount === 1 ? 1 : Math.round(1 + index * (maximumDay - 1) / (tickCount - 1)));
      $('range-ticks').innerHTML = [...new Set(ticks)].map((day) => `<span>${String(day).padStart(2, '0')}</span>`).join('');
    }
    $('timeline-phases').innerHTML = TIMELINE.map((phase, index) => `<button type="button" data-day="${phase.start}" aria-pressed="${index === 0}"><span>${escapeHTML(phase.range.toUpperCase())}</span>${escapeHTML(phase.title)}</button>`).join('');
    function updateTimeline(day) {
      const value = Math.max(1, Math.min(maximumDay, Number(day)));
      const foundIndex = TIMELINE.findIndex((phase) => value >= phase.start && value <= phase.end);
      const index = foundIndex < 0 ? 0 : foundIndex;
      const phase = TIMELINE[index];
      $('day-slider').value = String(value);
      $('day-slider').style.setProperty('--progress', `${(value - 1) / Math.max(1, maximumDay - 1) * 100}%`);
      $('day-number').textContent = String(value);
      $('day-range').textContent = phase.range.toUpperCase();
      $('phase-number').textContent = `PHASE ${String(index + 1).padStart(2, '0')} / ${String(TIMELINE.length).padStart(2, '0')}`;
      $('phase-title').textContent = phase.title;
      $('phase-expectation').textContent = phase.expectation;
      $('phase-milestone').textContent = phase.milestone;
      document.querySelectorAll('[data-day]').forEach((button, buttonIndex) => button.setAttribute('aria-pressed', String(buttonIndex === index)));
    }
    $('day-slider').addEventListener('input', (event) => updateTimeline(event.target.value));
    document.querySelectorAll('[data-day]').forEach((button) => button.addEventListener('click', () => updateTimeline(button.dataset.day)));
    updateTimeline(1);
  }

  $('print-report').addEventListener('click', () => window.print());
  const shareDialog = $('share-dialog');
  $('share-report').addEventListener('click', () => {
    $('share-url').value = reportShareUrl(reportId);
    $('copy-status').textContent = '';
    if (typeof shareDialog.showModal === 'function') shareDialog.showModal();
    else shareDialog.setAttribute('open', '');
  });
  $('copy-share-url').addEventListener('click', async () => {
    const input = $('share-url');
    try {
      await navigator.clipboard.writeText(input.value);
      $('copy-status').textContent = 'Report URL copied.';
    } catch {
      input.focus(); input.select();
      $('copy-status').textContent = 'Select and copy the highlighted URL.';
    }
  });

  window.__selectNakshatra = (name) => {
    const item = NAKSHATRAS.find((entry) => entry.name === name);
    if (!item) return false;
    setMode('nakshatras');
    sceneApi?.selectNakshatra(name);
    renderSelection({ kind: 'nakshatra', item });
    return true;
  };
  window.__REPORT_DATA__ = { ...report, NAKSHATRAS, CATEGORIES, STATUSES, CAREERS, TIMELINE };
  window.__REPORT_ID__ = reportId;
  window.__VALIDATE_REPORT__ = (candidate) => validateReport(candidate);
  window.__REPORT_READY__ = true;
}

setupNavigation();
loadReport().then(initializeReport).catch((error) => {
  console.error(error);
  $('report-error').hidden = false;
  $('report-error').textContent = `This report could not be loaded. Check the report ID or contact the report administrator. ${error.message}`;
  $('stage-loading').textContent = 'Report unavailable';
});
