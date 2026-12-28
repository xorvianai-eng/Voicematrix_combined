export function nakshatraPoints(report) {
  const profile = report?.profile_at_a_glance || [];
  const detailed = report?.detailed_nakshatras || [];
  const archOf = Object.fromEntries(detailed.map((d) => [d.nakshatra, d.archetype || d.key_trait || '']));
  return profile.map((p) => ({
    planet: p.nakshatra,
    nakshatra: p.nakshatra,
    name: p.nakshatra,
    score: Number(p.score || 0),
    status: p.status || 'INACTIVE',
    archetype: archOf[p.nakshatra] || p.key_trait || '',
    ruler: p.planet,
    rulingPlanet: p.planet,
  }));
}
export function nakshatraChakraPoints(report) {
  return (report?.chakra_balance || []).map((c) => ({ label: c.chakra, score: Number(c.score || 0), status: c.status || '' }));
}
export function nakshatraBreakdown(report) {
  const b = report?.executive_summary?.breakdown || {};
  return { EXALTED: b.exalted || 0, NORMAL: b.normal || 0, MALEFIC: b.malefic || 0, INACTIVE: b.inactive || 0 };
}
export function downloadNakshatraJson(report) {
  const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `voicematrix-nakshatra-${report?.cover?.report_id || 'report'}.json`;
  a.click();
  URL.revokeObjectURL(url);
}