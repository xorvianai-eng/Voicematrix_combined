export const REPORT_CONFIGS = {
  planetary: {
    label: 'Planetary', title: 'Astro Planetary', accent: 'Frequency Analysis',
    subtitle: 'Your complete physical and karmic blueprint across nine planets.',
    scoreLabel: 'Overall vitality', pointLabel: 'Planets', path: '/planetary', filePrefix: 'Planetary',
    sections: [
      ['introduction', 'Introduction', 'Planetary energies and physical expression'],
      ['voice_reveals', 'What Your Voice Reveals', 'Planetary readings and frequency states'],
      ['executive_summary', 'Executive Summary', 'Composite vitality and priority patterns'],
      ['profile_at_a_glance', 'Profile at a Glance', 'Nine-planet status matrix'],
      ['detailed_planets', 'Detailed Planetary Analysis', 'Complete generated interpretation for every planet'],
      ['strength_summary', 'Strength Summary', 'Strongest and most vulnerable planetary signals'],
      ['health_mapping', 'Health Mapping', 'Body systems, strengths, and vulnerability areas'],
      ['disease_predispositions', 'Preventive Priorities', 'Generated risks and recommended checkups'],
      ['karmic_patterns', 'Karmic Patterns', 'Dosha analysis and generated life lessons'],
      ['remedies', 'Remedies', 'Complete planetary remediation output'],
      ['balancing_plan', 'Balancing Plan', 'Generated daily and longer-term integration'],
      ['conclusion', 'Conclusion', 'Priority actions and closing guidance'],
      ['appendix', 'Appendix', 'Complete mapping, glossary, and calculation method'],
    ],
  },
  money: {
    label: 'Money', title: 'Money Nakshatra', accent: 'Frequency Analysis',
    subtitle: 'Your wealth and abundance blueprint across eight Money Nakshatras.',
    scoreLabel: 'Overall money score', pointLabel: 'Nakshatras', path: '/money', filePrefix: 'Money',
    sections: [
      ['section1_introduction', 'Introduction', 'Money Nakshatras and the voice as a wealth instrument'],
      ['section2_status_definitions', 'Nakshatra States', 'Status thresholds and financial meanings'],
      ['section3_analysis', 'Frequency Analysis', 'Eight readings and classification'],
      ['section4_areas_of_concern', 'Areas of Concern', 'Prioritised financial activation areas'],
      ['section5_golden_rules', 'Golden Rules', 'The operating principle for every Money Nakshatra'],
      ['section6_detailed_analysis', 'Detailed Nakshatra Readings', 'Complete generated interpretation for every reading'],
      ['section7_dosha_analysis', 'Dosha Analysis', 'Violated rules, patterns, and financial consequences'],
      ['section8_remediation', 'Remediation Protocol', 'First principles and activation sequence'],
      ['section9_daily_practices', 'Daily Practices', 'Morning, workday, evening, and weekly integration'],
      ['section10_transformation_timeline', 'Transformation Timeline', 'Generated milestones and expectations'],
      ['section11_success_indicators', 'Success Indicators', 'Measured baseline and progress markers'],
      ['section12_conclusion', 'Conclusion', 'Strengths, growth areas, and immediate actions'],
      ['appendix', 'Appendix', 'Complete mapping, glossary, and calculation method'],
    ],
  },
  relationship: {
    label: 'Relationship', title: 'Relationship Nakshatra', accent: 'Frequency Analysis',
    subtitle: 'Your blueprint for love, connection, and harmony across twelve Nakshatras.',
    scoreLabel: 'Overall relationship score', pointLabel: 'Nakshatras', path: '/relationship', filePrefix: 'Relationship',
    sections: [
      ['section1_introduction', 'Introduction', 'Relationship Nakshatras and the four connection categories'],
      ['section2_categories', 'Relationship Categories', 'The complete relational archetype framework'],
      ['section3_status_definitions', 'Nakshatra States', 'Status thresholds and relationship meanings'],
      ['section4_analysis', 'Frequency Analysis', 'Twelve readings and four category averages'],
      ['section5_areas_of_concern', 'Areas of Concern', 'Prioritised relationship activation areas'],
      ['section6_golden_rules', 'Golden Rules', 'The operating principle for every Relationship Nakshatra'],
      ['section7_detailed_analysis', 'Detailed Nakshatra Readings', 'Complete generated interpretation for every reading'],
      ['section8_root_cause', 'Root Cause Analysis', 'Category patterns and the complete relationship cycle'],
      ['section9_superpowers', 'Relationship Superpowers', 'Strongest signals and how to apply them'],
      ['section10_activation_plan', 'Activation Protocol', 'Generated three-month activation sequence'],
      ['section11_daily_practices', 'Daily Practices', 'Daily and weekly relationship integration'],
      ['section12_transformation_timeline', 'Transformation Timeline', 'Generated milestones and expectations'],
      ['section13_success_indicators', 'Success Indicators', 'Measured baseline and progress markers'],
      ['section14_couples_invitation', 'Couples Invitation', 'Generated shared-practice guidance'],
      ['section15_conclusion', 'Conclusion', 'Priority actions and closing guidance'],
      ['appendix', 'Appendix', 'Complete mapping, glossary, and calculation method'],
    ],
  },

  nakshatra: {
    label: 'Nakshatra', title: 'Full Nakshatra', accent: 'Frequency Analysis',
    subtitle: 'Your complete cosmic blueprint across 27 Nakshatras.',
    scoreLabel: 'Overall nakshatra score', pointLabel: 'Nakshatras', path: '/nakshatra', filePrefix: 'Nakshatra',
    sections: [
      ['introduction', 'Introduction', '27 Nakshatras and the voice as a cosmic instrument'],
      ['voice_reveals', 'What Your Voice Reveals', 'Four states and how each Nakshatra is measured'],
      ['executive_summary', 'Executive Summary', 'Overall score and status breakdown'],
      ['profile_at_a_glance', 'Profile at a Glance', '27-Nakshatra status matrix'],
      ['detailed_nakshatras', 'Detailed Nakshatra Analysis', 'Complete interpretation for each Nakshatra'],
      ['planetary_summary', 'Planetary Summary', 'Average score per ruling planet'],
      ['emotional_mapping', 'Emotional Mapping', 'Missing frequencies and emotional patterns'],
      ['chakra_balance', 'Chakra Balance', 'Seven-chakra scores'],
      ['elements_balance', 'Elements Balance', 'Five-element scores'],
      ['areas_of_concern', 'Areas of Concern', 'Priority Nakshatras for activation'],
      ['soundscape', 'Soundscape', 'Multi-layer sound remedy protocol'],
      ['activation_plan', 'Activation Plan', 'Three-month activation protocol'],
      ['transformation_roadmap', 'Transformation Roadmap', 'Seven milestones and success indicators'],
      ['conclusion', 'Conclusion', 'Strengths, growth edge, and immediate actions'],
      ['appendix', 'Appendix', 'Complete mapping, glossary, and calculation method'],
    ],
  },
};

export function reportCover(report) {
  return report.cover_page || report.cover || { client_name: 'Client', scan_date: '—', report_id: 'VMREPORT' };
}

export function reportPoints(type, report) {
  let rows = [];
  if (type === 'planetary') rows = report.profile_at_a_glance || [];
  if (type === 'money') rows = report.section3_analysis?.status_map || [];
  if (type === 'relationship') rows = report.section4_analysis?.status_map || [];
  if (type === 'nakshatra') rows = report.profile_at_a_glance || [];

  if (type === 'nakshatra') {
    const details = report.detailed_nakshatras || [];
    return rows.map((item) => {
      const name = item.nakshatra || item.planet || item.name;
      const detail = details.find((entry) => entry.nakshatra === name) || {};
      return {
        ...detail, ...item,
        name,
        nakshatra: name,
        planet: item.planet,
        rulingPlanet: item.planet,
        archetype: detail.archetype || item.key_trait || item.archetype || '',
        score: Number(item.score || 0),
        status: item.status || 'INACTIVE',
      };
    });
  }

  const details = type === 'planetary' ? report.detailed_planets || [] : [];
  return rows.map((item) => {
    const name = item.nakshatra || item.planet || item.name;
    const detail = details.find((entry) => entry.planet === name) || {};
    return { ...detail, ...item, name, planet: name, score: Number(item.score || 0), status: item.status || 'INACTIVE' };
  });
}

export function reportAnalysis(type, report) {
  if (type === 'planetary') {
    const summary = report.executive_summary || {};
    const counts = summary.planetary_health_summary || {};
    return {
      overall_score: Number(summary.overall_score || 0),
      status_breakdown: Object.fromEntries(Object.entries(counts).map(([key, value]) => [key.toUpperCase(), value])),
    };
  }
  if (type === 'nakshatra') {
    const summary = report.executive_summary || {};
    const counts = summary.breakdown || {};
    return {
      overall_score: Number(summary.overall_score || 0),
      status_breakdown: {
        EXALTED: counts.exalted || 0,
        NORMAL: counts.normal || 0,
        MALEFIC: counts.malefic || 0,
        INACTIVE: counts.inactive || 0,
      },
    };
  }
  const analysis = type === 'money' ? report.section3_analysis : report.section4_analysis;
  return { overall_score: Number(analysis?.overall_score || 0), status_breakdown: analysis?.status_breakdown || {} };
}

export function reportCategories(type, report) {
  const points = reportPoints(type, report);
  if (type === 'relationship') {
    return Object.entries(report.section4_analysis?.category_breakdown || {}).map(([key, value]) => ({
      key, label: key, score: Number(value.score || 0),
      members: points.filter((point) => point.category?.toLowerCase() === key).map((point) => point.name),
    }));
  }
  if (type === 'nakshatra') {
    const groups = {};
    points.forEach((point) => {
      const key = point.rulingPlanet || point.planet || 'Unknown';
      groups[key] ||= [];
      groups[key].push(point);
    });
    return Object.entries(groups).map(([key, members]) => ({
      key, label: key, members: members.map((p) => p.name),
      score: Number((members.reduce((sum, p) => sum + p.score, 0) / members.length).toFixed(1)),
    }));
  }
  const groupKey = type === 'planetary' ? 'element' : 'planet';
  const groups = {};
  points.forEach((point) => {
    const key = point[groupKey] || point.category;
    if (!key) return;
    groups[key] ||= [];
    groups[key].push(point);
  });
  return Object.entries(groups).map(([key, members]) => ({
    key, label: key, members: members.map((point) => point.name),
    score: Number((members.reduce((sum, point) => sum + point.score, 0) / members.length).toFixed(1)),
  }));
}

export function reportConcerns(type, report) {
  if (type === 'planetary') {
    return (report.executive_summary?.most_afflicted_planets || []).filter((item) => item.planet && item.planet !== 'None').map((item, index) => ({
      ...item, nakshatra: item.planet, priority: index + 1, current_score: item.score, target_score: 70,
      status: report.profile_at_a_glance?.find((point) => point.planet === item.planet)?.status || 'WEAK',
      impact: item.key_risk || item.body_areas || 'Priority balancing area',
    }));
  }
  if (type === 'nakshatra') {
    const list = report.areas_of_concern?.list || [];
    return list.map((item, index) => ({
      ...item,
      priority: index + 1,
      nakshatra: item.nakshatra,
      current_score: Number(item.score ?? item.current_score ?? 0),
      target_score: item.target_score ?? 70,
      status: item.status || 'MALEFIC',
      impact: item.impact || '',
    }));
  }
  const key = type === 'money' ? 'section4_areas_of_concern' : 'section5_areas_of_concern';
  return report[key]?.priority_list || [];
}

export function reportSections(type) {
  return REPORT_CONFIGS[type].sections.map(([key, title, subtitle], index) => ({
    key, title, subtitle, index: String(index + 1).padStart(2, '0'), id: `${type}-${key}`,
  }));
}

export function downloadReportJson(type, report) {
  const config = REPORT_CONFIGS[type];
  const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `VoiceMatrix-${config.filePrefix}-${reportCover(report).report_id}.json`;
  link.click();
  URL.revokeObjectURL(url);
}
