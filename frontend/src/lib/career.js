export const CAREER_CATEGORY_LABELS = {
    pioneer: 'Pioneer',
    creator: 'Creator',
    leader: 'Leader',
    communicator: 'Communicator',
    achiever: 'Achiever',
};
export function careerPoints(report) {
    return report.section4_analysis.status_map.map((item) => ({
        planet: item.nakshatra,
        score: item.score,
        status: item.status,
    }));
}
export function careerCategoryPoints(report) {
    return Object.entries(report.section4_analysis.category_breakdown).map(([key, value]) => ({
        key,
        label: CAREER_CATEGORY_LABELS[key] ?? key,
        score: value.score,
        nakshatras: value.nakshatras,
    }));
}
export function downloadCareerJson(report) {
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `VoiceMatrix-Career-${report.cover_page.report_id}.json`;
    link.click();
    URL.revokeObjectURL(url);
}
