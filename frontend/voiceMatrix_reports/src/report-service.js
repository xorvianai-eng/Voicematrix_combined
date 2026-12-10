const REPORT_ID_PATTERN = /^[A-Za-z0-9][A-Za-z0-9_-]{5,63}$/;
const STATUS_KEYS = ['EXALTED', 'NORMAL', 'WEAK', 'MALEFIC', 'INACTIVE'];

export function escapeHTML(value) {
  return String(value).replace(/[&<>'"]/g, (character) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;'
  })[character]);
}

function assert(condition, message) {
  if (!condition) throw new Error(`Report validation: ${message}`);
}

function text(value, path, max = 500) {
  assert(typeof value === 'string' && value.length > 0 && value.length <= max, `${path} must be a non-empty string of at most ${max} characters`);
  assert(!/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/.test(value), `${path} contains unsupported control characters`);
  return value;
}

function score(value, path) {
  assert(typeof value === 'number' && Number.isFinite(value) && value >= 0 && value <= 100, `${path} must be a number from 0 to 100`);
}

function integer(value, path, min, max) {
  assert(Number.isInteger(value) && value >= min && value <= max, `${path} must be an integer from ${min} to ${max}`);
}

function color(value, path) {
  assert(typeof value === 'string' && /^#[0-9a-fA-F]{6}$/.test(value), `${path} must be a six-digit hex color`);
}

function records(array, count, path) {
  assert(Array.isArray(array) && array.length === count, `${path} must contain exactly ${count} records`);
  return array;
}

function validateLegacyReport(report, expectedId) {
  assert(report && typeof report === 'object' && !Array.isArray(report), 'root must be an object');
  assert(report.schemaVersion === 1, 'schemaVersion must be 1');
  const { meta, profile } = report;
  assert(meta && profile, 'meta and profile are required');
  text(meta.title, 'meta.title', 160);
  text(meta.date, 'meta.date', 40);
  text(meta.scanDate, 'meta.scanDate', 40);
  score(meta.overall, 'meta.overall');
  text(meta.source, 'meta.source', 200);
  integer(meta.mapped, 'meta.mapped', 1, 100);
  text(profile.reportId, 'profile.reportId', 64);
  assert(REPORT_ID_PATTERN.test(profile.reportId), 'profile.reportId has an invalid format');
  if (expectedId) assert(profile.reportId === expectedId, 'profile.reportId does not match the requested report');
  text(profile.name, 'profile.name', 100);
  text(profile.ageGender, 'profile.ageGender', 40);

  assert(report.statusColors && typeof report.statusColors === 'object', 'statusColors is required');
  STATUS_KEYS.forEach((key) => color(report.statusColors[key], `statusColors.${key}`));

  const nakshatras = records(report.nakshatras, 12, 'nakshatras');
  const names = new Set();
  nakshatras.forEach((item, index) => {
    const path = `nakshatras[${index}]`;
    text(item.name, `${path}.name`, 80);
    assert(!names.has(item.name), `${path}.name must be unique`);
    names.add(item.name);
    text(item.category, `${path}.category`, 40);
    text(item.planet, `${path}.planet`, 40);
    score(item.score, `${path}.score`);
    assert(STATUS_KEYS.includes(item.status), `${path}.status is invalid`);
    text(item.archetype, `${path}.archetype`, 120);
    text(item.expression, `${path}.expression`, 500);
  });

  records(report.categories, 5, 'categories').forEach((item, index) => {
    const path = `categories[${index}]`;
    text(item.name, `${path}.name`, 100);
    text(item.short, `${path}.short`, 40);
    score(item.score, `${path}.score`);
    color(item.color, `${path}.color`);
    text(item.interpretation, `${path}.interpretation`, 700);
  });

  const statuses = records(report.statuses, 5, 'statuses');
  statuses.forEach((item, index) => {
    const path = `statuses[${index}]`;
    assert(item.key === STATUS_KEYS[index], `${path}.key is out of sequence`);
    text(item.name, `${path}.name`, 40);
    integer(item.count, `${path}.count`, 0, meta.mapped);
  });
  assert(statuses.reduce((sum, item) => sum + item.count, 0) === meta.mapped, 'status counts must sum to meta.mapped');

  records(report.careers, 7, 'careers').forEach((item, index) => {
    const path = `careers[${index}]`;
    text(item.name, `${path}.name`, 120);
    text(item.field, `${path}.field`, 80);
    score(item.match, `${path}.match`);
  });

  const timeline = records(report.timeline, 7, 'timeline');
  timeline.forEach((item, index) => {
    const path = `timeline[${index}]`;
    text(item.range, `${path}.range`, 40);
    integer(item.start, `${path}.start`, 1, 90);
    integer(item.end, `${path}.end`, item.start, 90);
    text(item.title, `${path}.title`, 80);
    text(item.expectation, `${path}.expectation`, 300);
    text(item.milestone, `${path}.milestone`, 300);
    if (index === 0) assert(item.start === 1, 'timeline must start on day 1');
    else assert(item.start === timeline[index - 1].end + 1, `${path} must be contiguous with the previous phase`);
  });
  assert(timeline.at(-1).end === 90, 'timeline must end on day 90');

  ['strengths', 'opportunities'].forEach((key) => {
    records(report[key], 3, key).forEach((item, index) => {
      const path = `${key}[${index}]`;
      text(item.name, `${path}.name`, 80);
      score(item.score, `${path}.score`);
      assert(STATUS_KEYS.includes(item.status), `${path}.status is invalid`);
      text(item.text, `${path}.text`, 700);
      text(item.source, `${path}.source`, 250);
    });
  });

  assert(Array.isArray(report.integrityIssues), 'integrityIssues must be an array');
  report.integrityIssues.forEach((item, index) => {
    ['item', 'original', 'source', 'conflict', 'clarification'].forEach((key) => text(item[key], `integrityIssues[${index}].${key}`, 1200));
  });
  return report;
}

export function requestedReportId(search = location.search) {
  const id = new URLSearchParams(search).get('report') || 'NS260307130540704B';
  assert(REPORT_ID_PATTERN.test(id), 'the requested report ID has an invalid format');
  return id;
}

export async function loadReport() {
  const reportId = requestedReportId();
  const base = import.meta.env.BASE_URL || './';
  const response = await fetch(`${base}reports/${encodeURIComponent(reportId)}.json`, {
    credentials: 'same-origin',
    headers: { Accept: 'application/json' }
  });
  assert(response.ok, `report ${reportId} could not be loaded (${response.status})`);
  const report = await response.json();
  return validateReport(report, reportId);
}

export function reportShareUrl(reportId) {
  const url = new URL(location.href);
  url.searchParams.set('report', reportId);
  url.searchParams.delete('t');
  url.hash = '';
  return url.toString();
}


const COMMON_REPORT_TYPES = ['career', 'money', 'relationship', 'planetary', 'emotional', 'physical', 'biomarker'];
const PRESENTATION_KEYS = [
  'eyebrow', 'heroTitle', 'heroAccent', 'heroIntro', 'overallLabel', 'signalName', 'signalPlural',
  'groupName', 'groupPlural', 'frequencyEyebrow', 'frequencyTitle', 'frequencyAccent', 'frequencyIntro',
  'signalColumn', 'groupColumn', 'strengthTitle', 'opportunityTitle', 'strengthLabel', 'opportunityLabel',
  'frameworkLabel', 'rankingEyebrow', 'rankingTitle', 'rankingAccent', 'rankingIntro', 'rankingNote',
  'timelineEyebrow', 'timelineTitle', 'timelineAccent', 'timelineIntro', 'milestoneLabel', 'sourceDetail'
];

function list(value, path, maximum = 100, allowEmpty = true) {
  assert(Array.isArray(value) && value.length <= maximum && (allowEmpty || value.length > 0),
    `${path} must contain ${allowEmpty ? '0' : '1'} to ${maximum} records`);
  return value;
}

function nullableScore(value, path) {
  if (value !== null) score(value, path);
}

function validateCommonReport(report, expectedId) {
  assert(report.schemaVersion === 2, 'schemaVersion must be 1 or 2');
  assert(COMMON_REPORT_TYPES.includes(report.reportType), 'reportType is unsupported');
  const { meta, profile, presentation } = report;
  assert(meta && profile && presentation, 'meta, profile and presentation are required');
  ['title', 'date', 'scanDate', 'source', 'overallBasis', 'disclaimer'].forEach((key) => text(meta[key], `meta.${key}`, key === 'disclaimer' ? 1200 : 240));
  nullableScore(meta.overall, 'meta.overall');
  integer(meta.mapped, 'meta.mapped', 1, 100);
  if (meta.octave !== null && meta.octave !== undefined) integer(meta.octave, 'meta.octave', 1, 10);
  text(profile.reportId, 'profile.reportId', 64);
  assert(REPORT_ID_PATTERN.test(profile.reportId), 'profile.reportId has an invalid format');
  if (expectedId) assert(profile.reportId === expectedId, 'profile.reportId does not match the requested report');
  text(profile.name, 'profile.name', 100);
  text(profile.ageGender, 'profile.ageGender', 40);
  PRESENTATION_KEYS.forEach((key) => text(presentation[key], `presentation.${key}`, 700));

  assert(report.statusColors && typeof report.statusColors === 'object' && !Array.isArray(report.statusColors), 'statusColors is required');
  Object.entries(report.statusColors).forEach(([key, value]) => {
    text(key, 'statusColors key', 40); color(value, `statusColors.${key}`);
  });

  const signals = list(report.signals, 'signals', 100, false);
  assert(signals.length === meta.mapped, 'signals length must match meta.mapped');
  const ids = new Set();
  signals.forEach((item, index) => {
    const path = `signals[${index}]`;
    text(item.id, `${path}.id`, 100);
    assert(!ids.has(item.id), `${path}.id must be unique`); ids.add(item.id);
    text(item.name, `${path}.name`, 120);
    text(item.categoryLabel, `${path}.categoryLabel`, 120);
    if (item.category) text(item.category, `${path}.category`, 120);
    if (item.planet) text(item.planet, `${path}.planet`, 100);
    score(item.score, `${path}.score`);
    nullableScore(item.sourceScore, `${path}.sourceScore`);
    if (item.rawHits !== null && item.rawHits !== undefined) {
      assert(typeof item.rawHits === 'number' && Number.isFinite(item.rawHits) && item.rawHits >= 0, `${path}.rawHits must be non-negative`);
    }
    text(item.displayValue, `${path}.displayValue`, 100);
    text(item.status, `${path}.status`, 40);
    color(report.statusColors[item.status], `${path}.status color`);
    text(item.archetype, `${path}.archetype`, 180);
    text(item.expression, `${path}.expression`, 1200);
  });

  const groupIds = new Set();
  list(report.groups, 'groups').forEach((item, index) => {
    const path = `groups[${index}]`;
    text(item.id, `${path}.id`, 120); text(item.name, `${path}.name`, 140); text(item.short, `${path}.short`, 120);
    assert(!groupIds.has(item.short), `${path}.short must be unique`); groupIds.add(item.short);
    score(item.score, `${path}.score`); nullableScore(item.sourceScore, `${path}.sourceScore`);
    text(item.displayValue, `${path}.displayValue`, 100); color(item.color, `${path}.color`);
    text(item.interpretation, `${path}.interpretation`, 1200);
  });

  const statusKeys = new Set();
  const statuses = list(report.statuses, 'statuses', 30, false);
  statuses.forEach((item, index) => {
    const path = `statuses[${index}]`;
    text(item.key, `${path}.key`, 40); text(item.name, `${path}.name`, 80);
    assert(!statusKeys.has(item.key), `${path}.key must be unique`); statusKeys.add(item.key);
    integer(item.count, `${path}.count`, 0, meta.mapped); color(report.statusColors[item.key], `${path}.status color`);
  });
  assert(statuses.reduce((sum, item) => sum + item.count, 0) === meta.mapped, 'status counts must sum to meta.mapped');
  signals.forEach((item) => assert(statusKeys.has(item.status), `signal ${item.id} has no matching status row`));

  list(report.rankings, 'rankings').forEach((item, index) => {
    const path = `rankings[${index}]`;
    text(item.name, `${path}.name`, 140); text(item.field, `${path}.field`, 160);
    score(item.score, `${path}.score`); text(item.displayValue, `${path}.displayValue`, 100);
  });

  let previousEnd = 0;
  list(report.timeline, 'timeline', 30).forEach((item, index) => {
    const path = `timeline[${index}]`;
    text(item.range, `${path}.range`, 60); integer(item.start, `${path}.start`, previousEnd + 1, 3650);
    assert(item.start === previousEnd + 1, `${path} must be contiguous with the previous phase`);
    integer(item.end, `${path}.end`, item.start, 3650); previousEnd = item.end;
    text(item.title, `${path}.title`, 120); text(item.expectation, `${path}.expectation`, 700); text(item.milestone, `${path}.milestone`, 700);
  });

  ['strengths', 'opportunities'].forEach((key) => list(report[key], key).forEach((item, index) => {
    const path = `${key}[${index}]`;
    text(item.name, `${path}.name`, 140); nullableScore(item.score, `${path}.score`);
    text(item.status, `${path}.status`, 40); color(report.statusColors[item.status], `${path}.status color`);
    text(item.text, `${path}.text`, 1400); text(item.source, `${path}.source`, 400); text(item.displayValue, `${path}.displayValue`, 120);
  }));

  list(report.integrityIssues, 'integrityIssues', 100).forEach((item, index) => {
    ['item', 'original', 'source', 'conflict', 'clarification'].forEach((key) => text(item[key], `integrityIssues[${index}].${key}`, 1600));
  });
  list(report.disclosures, 'disclosures', 20, false).forEach((item, index) => text(item, `disclosures[${index}]`, 1600));

  return {
    ...report,
    nakshatras: report.signals,
    categories: report.groups,
    careers: report.rankings.map((item) => ({ ...item, match: item.score })),
  };
}

export function validateReport(report, expectedId) {
  assert(report && typeof report === 'object' && !Array.isArray(report), 'root must be an object');
  if (report.schemaVersion === 1) return validateLegacyReport(report, expectedId);
  if (report.schemaVersion === 2) return validateCommonReport(report, expectedId);
  return assert(false, 'schemaVersion must be 1 or 2');
}
