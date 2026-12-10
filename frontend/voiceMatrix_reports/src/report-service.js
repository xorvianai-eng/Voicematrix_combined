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
  assert(report && typeof report === 'object', 'root must be an object');
  assert(report.schemaVersion === 1, 'schemaVersion must be 1');
<<<<<<< HEAD
=======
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
  text(profile.name, 'profile.name', 100);
  text(profile.ageGender, 'profile.ageGender', 40);

  assert(report.statusColors && typeof report.statusColors === 'object', 'statusColors is required');
  STATUS_KEYS.forEach((key) => color(report.statusColors[key], `statusColors.${key}`));

  const nakshatras = records(report.nakshatras, 12, 'nakshatras');
  nakshatras.forEach((item, index) => {
    const path = `nakshatras[${index}]`;
    text(item.name, `${path}.name`, 80);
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

  records(report.careers, 7, 'careers').forEach((item, index) => {
    text(item.name, `careers[${index}].name`, 120);
    text(item.field, `careers[${index}].field`, 80);
    score(item.match, `careers[${index}].match`);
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
  });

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

>>>>>>> f0a20879c066da70e68f59c99f0cc1606a7c0551
  return report;
}

function list(value, path, maximum = 100, allowEmpty = true) {
  assert(Array.isArray(value) && value.length <= maximum, `${path} must contain up to ${maximum} records`);
  return value;
}

function nullableScore(value, path) {
  if (value !== null) score(value, path);
}

function validateCommonReport(report, expectedId) {
<<<<<<< HEAD
  assert(report.schemaVersion === 2, 'schemaVersion must be 2');
=======
  assert(report.schemaVersion === 2, 'schemaVersion must be 1 or 2');
  const { meta, profile, presentation } = report;
  assert(meta && profile && presentation, 'meta, profile and presentation are required');
  ['title', 'date', 'scanDate', 'source', 'overallBasis', 'disclaimer'].forEach((key) => text(meta[key], `meta.${key}`, key === 'disclaimer' ? 1200 : 240));
  nullableScore(meta.overall, 'meta.overall');
  integer(meta.mapped, 'meta.mapped', 1, 100);
  text(profile.reportId, 'profile.reportId', 64);
  if (expectedId) assert(profile.reportId === expectedId, 'profile.reportId does not match the requested report');
  
  const signals = list(report.signals, 'signals', 100, false);
  signals.forEach((item, index) => {
    const path = `signals[${index}]`;
    text(item.id, `${path}.id`, 100);
    text(item.name, `${path}.name`, 120);
    score(item.score, `${path}.score`);
    text(item.status, `${path}.status`, 40);
  });

  const statuses = list(report.statuses, 'statuses', 30, false);
  assert(statuses.reduce((sum, item) => sum + item.count, 0) === meta.mapped, 'status counts must sum to meta.mapped');

>>>>>>> f0a20879c066da70e68f59c99f0cc1606a7c0551
  return {
    ...report,
    nakshatras: report.signals,
    categories: report.groups,
    careers: report.rankings.map((item) => ({ ...item, match: item.score })),
  };
}

export async function loadReport() {
  return new Promise((resolve) => {
    const container = document.createElement('div');
    container.style.cssText = 'position:fixed;top:0;left:0;width:100vw;height:100vh;background:#090d0c;display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:9999;font-family:sans-serif;color:white;';
    container.innerHTML = `
      <h1 style="font-family:serif;font-size:48px;margin-bottom:20px;color:#D4AF37;">VoiceMatrix AI</h1>
      <p style="margin-bottom:40px;color:#888;">Upload a 10-30 second vocal recording (steady 'aaah')</p>
      <input type="file" id="live-audio-upload" accept="audio/*" style="padding:20px;border:1px dashed #D4AF37;border-radius:8px;cursor:pointer;color:#D4AF37;background:#111;" />
      <p id="upload-status" style="margin-top:20px;color:#D4AF37;"></p>
    `;
    document.body.appendChild(container);

    document.getElementById('live-audio-upload').addEventListener('change', async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      
      const status = document.getElementById('upload-status');
      status.innerText = "Analyzing Voice... Please wait (this takes ~10s)";
      
      const formData = new FormData();
      formData.append('file', file);

      try {
<<<<<<< HEAD
        // UPDATED ROUTE HERE: /api/analyze_v2
        const response = await fetch('https://jvscan-recorder.emergent.host/api/analyze_v2', {
=======
        const response = await fetch('https://jvscan-recorder.emergent.host/api/analyze', {
>>>>>>> f0a20879c066da70e68f59c99f0cc1606a7c0551
          method: 'POST',
          body: formData
        });
        
        if (!response.ok) throw new Error("Backend analysis failed.");
        const data = await response.json();
        
        const mappedSignals = data.section4_analysis.status_map.map((n, i) => ({
<<<<<<< HEAD
          id: `sig-${i}`, name: n.nakshatra, categoryLabel: n.category || "Career",
          score: n.score, status: n.status, rawHits: n.hits || 0, displayValue: `${n.score}%`,
          archetype: n.archetype || "", expression: n.interpretation || ""
=======
          id: `sig-${i}`,
          name: n.nakshatra,
          categoryLabel: n.category || "Career",
          score: n.score,
          status: n.status,
          rawHits: n.hits || 0,
          displayValue: `${n.score}%`,
          archetype: n.archetype || "",
          expression: n.interpretation || ""
>>>>>>> f0a20879c066da70e68f59c99f0cc1606a7c0551
        }));

        const v2Report = {
          schemaVersion: 2,
          reportType: 'career',
          meta: { 
            title: "Career Frequency Analysis", date: new Date().toISOString().split('T')[0], 
            scanDate: new Date().toISOString().split('T')[0], source: "Live Emergent Scan", 
            overallBasis: "V3 Engine", disclaimer: "Wellness screening.", 
            overall: data.section4_analysis.overall_score || 0, mapped: 12, octave: 4 
          },
          profile: { reportId: "LIVE-SCAN", name: "Client", ageGender: "Unknown" },
          presentation: {
            eyebrow: "CAREER NAKSHATRA · FREQUENCY ANALYSIS", heroTitle: "Career frequency,", heroAccent: "made visible.",
            heroIntro: "Explore your live voice scan.", overallLabel: "OVERALL SCORE", signalName: "Nakshatra", signalPlural: "Nakshatras",
            groupName: "Category", groupPlural: "Categories", frequencyEyebrow: "THE FREQUENCY FIELD", frequencyTitle: "Twelve signals.",
            frequencyAccent: "One pattern.", frequencyIntro: "Live scan.", signalColumn: "Nakshatra", groupColumn: "Category",
            strengthTitle: "Strengths", opportunityTitle: "Opportunities", strengthLabel: "Strength", opportunityLabel: "Opportunity",
            frameworkLabel: "Framework", rankingEyebrow: "CAREER", rankingTitle: "Where signals meet", rankingAccent: "opportunity.",
            rankingIntro: "Ranked matches.", rankingNote: "Suggestions only.", timelineEyebrow: "90-DAY", timelineTitle: "Awareness to",
            timelineAccent: "integration.", timelineIntro: "Reflection plan.", milestoneLabel: "MILESTONE", sourceDetail: "Live Scan"
          },
          statusColors: { EXALTED: "#ef4444", NORMAL: "#10b981", WEAK: "#6b7280", MALEFIC: "#eab308", INACTIVE: "#1f2937" },
          signals: mappedSignals,
          groups: [{ id: "g1", name: "Career", short: "CAR", score: 50, sourceScore: 50, displayValue: "50%", color: "#D4AF37", interpretation: "General" }],
          statuses: [
            { key: "EXALTED", name: "Exalted", count: mappedSignals.filter(s => s.status === 'EXALTED').length },
            { key: "NORMAL", name: "Normal", count: mappedSignals.filter(s => s.status === 'NORMAL').length },
            { key: "WEAK", name: "Weak", count: mappedSignals.filter(s => s.status === 'WEAK').length },
            { key: "MALEFIC", name: "Malefic", count: mappedSignals.filter(s => s.status === 'MALEFIC').length },
            { key: "INACTIVE", name: "Inactive", count: mappedSignals.filter(s => s.status === 'INACTIVE').length }
          ],
          rankings: Array(7).fill({ name: "Career Match", field: "Field", score: 50, displayValue: "50%" }),
          timeline: Array(7).fill(0).map((_, i) => ({ range: `Phase ${i+1}`, start: i*10+1, end: (i+1)*10, title: "Phase", expectation: "Expand", milestone: "Growth" })),
          strengths: (data.section8_superpowers?.list || []).map(s => ({ name: s.nakshatra, score: s.score, status: s.status, text: s.golden_rule, source: "Live", displayValue: `${s.score}%` })).slice(0,3),
          opportunities: (data.section5_areas_of_concern?.priority_list || []).map(o => ({ name: o.nakshatra, score: o.current_score, status: o.status, text: o.impact, source: "Live", displayValue: `${o.current_score}%` })).slice(0,3),
          integrityIssues: [], disclosures: ["This is a live scan."]
        };

        while (v2Report.strengths.length < 3) v2Report.strengths.push({ name: "None", score: 0, status: "INACTIVE", text: "None", source: "Live", displayValue: "0%" });
        while (v2Report.opportunities.length < 3) v2Report.opportunities.push({ name: "None", score: 0, status: "INACTIVE", text: "None", source: "Live", displayValue: "0%" });

        container.remove(); 
        resolve(validateReport(v2Report, "LIVE-SCAN"));

      } catch (err) {
        status.innerText = "Error: " + err.message;
        status.style.color = "red";
      }
    });
  });
}

export function reportShareUrl(reportId) { return window.location.href; }

export function validateReport(report, expectedId) {
  if (report.schemaVersion === 1) return validateLegacyReport(report, expectedId);
  if (report.schemaVersion === 2) return validateCommonReport(report, expectedId);
  return assert(false, 'schemaVersion must be 1 or 2');
}
