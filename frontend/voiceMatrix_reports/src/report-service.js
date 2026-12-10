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
  assert(report.schemaVersion === 2, 'schemaVersion must be 2');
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
        // UPDATED ROUTE HERE: /api/analyze_v2
        const response = await fetch('https://jvscan-recorder.emergent.host/api/analyze_v2', {
          method: 'POST',
          body: formData
        });
        
        if (!response.ok) throw new Error("Backend analysis failed.");
        const data = await response.json();
        
        const mappedSignals = data.section4_analysis.status_map.map((n, i) => ({
          id: `sig-${i}`, name: n.nakshatra, categoryLabel: n.category || "Career",
          score: n.score, status: n.status, rawHits: n.hits || 0, displayValue: `${n.score}%`,
          archetype: n.archetype || "", expression: n.interpretation || ""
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
