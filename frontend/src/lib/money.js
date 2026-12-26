export function moneyPoints(report) {
  const map = report?.section3_analysis?.status_map || [];
  return map.map((item) => ({
    planet: item.nakshatra,
    nakshatra: item.nakshatra,
    score: item.score,
    status: item.status,
    archetype: item.archetype,
    ruler: item.planet,
  }));
}

export function moneyElementPoints(report) {
  const mapping = report?.appendix?.complete_mapping || [];
  const elemOf = Object.fromEntries(mapping.map((m) => [m.nakshatra, m.element || 'Earth']));
  const buckets = {};
  (report?.section3_analysis?.status_map || []).forEach((item) => {
    const el = elemOf[item.nakshatra] || 'Earth';
    if (!buckets[el]) buckets[el] = [];
    buckets[el].push(item.score);
  });
  return Object.entries(buckets).map(([label, scores]) => ({
    label,
    score: scores.reduce((a, b) => a + b, 0) / scores.length,
  }));
}

export function downloadMoneyJson(report) {
  const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `voicematrix-money-${report?.cover?.report_id || report?.cover_page?.report_id || 'report'}.json`;
  a.click();
  URL.revokeObjectURL(url);
}