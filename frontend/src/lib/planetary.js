export function planetaryPoints(report) {
  const profile = report?.profile_at_a_glance || [];
  const detailed = report?.detailed_planets || [];
  const archOf = Object.fromEntries(detailed.map((d) => [d.planet, d.archetype || '']));
  return profile.map((p) => ({
    planet: p.planet,
    nakshatra: p.planet,
    name: p.planet,
    score: p.score,
    status: p.status,
    archetype: archOf[p.planet] || '',
    ruler: p.planet,
  }));
}

export function planetaryElementPoints(report) {
  const detailed = report?.detailed_planets || [];
  const elemOf = Object.fromEntries(detailed.map((d) => [d.planet, d.element || 'Space']));
  const profile = report?.profile_at_a_glance || [];
  const buckets = {};
  profile.forEach((p) => {
    const el = elemOf[p.planet] || 'Space';
    if (!buckets[el]) buckets[el] = [];
    buckets[el].push(p.score);
  });
  return Object.entries(buckets).map(([label, scores]) => ({
    label,
    score: scores.reduce((a, b) => a + b, 0) / scores.length,
  }));
}

export function planetaryBreakdown(report) {
  const s = report?.executive_summary?.planetary_health_summary || {};
  return {
    EXALTED: s.exalted || 0,
    NORMAL: s.normal || 0,
    AFFLICTED: s.afflicted || 0,
    WEAK: s.weak || 0,
    DEPLETED: s.depleted || 0,
  };
}

export function downloadPlanetaryJson(report) {
  const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `voicematrix-planetary-${report?.cover?.report_id || 'report'}.json`;
  a.click();
  URL.revokeObjectURL(url);
}