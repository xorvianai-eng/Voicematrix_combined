import { CategoryRadar, StatusDonut } from '@/components/viz/ReportViz';

export function CareerStatusDistribution({ summary }) {
  return (
    <div className="career-status-donut" aria-label="Career Nakshatra status distribution">
      <StatusDonut breakdown={summary} />
    </div>
  );
}

export function CareerCategoryChart({ data }) {
  const radarData = data.map((item) => ({ name: item.label, score: item.score }));
  return (
    <div className="chart-box" aria-label="Five career category scores">
      <CategoryRadar data={radarData} color="#FBBF24" />
    </div>
  );
}
