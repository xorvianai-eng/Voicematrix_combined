import {
  Panel, ScoreRing, StatusDonut, StrengthBars, CategoryRadar, StatusPill,
} from "@/components/viz/ReportViz";

const LABELS = {
  hyperactive: "Over-engaged",
  high: "Strong",
  normal: "Balanced",
  low: "Monitor",
  weak: "Needs support",
  missing: "Not detected",
  not_reached: "Not reached",
};

const EMOTIONAL_DOMAINS = {
  C: "Security & stability",
  "C#": "Creativity & flow",
  D: "Confidence & drive",
  "D#": "Boundaries",
  E: "Self-worth",
  F: "Compassion & love",
  "F#": "Expression",
  G: "Communication",
  "G#": "Intuition",
  A: "Clarity & focus",
  "A#": "Joy & enjoyment",
  B: "Calm & peace",
};
const domain = (note) => EMOTIONAL_DOMAINS[note] || note;

function StatusChips({ counts }) {
  return (
    <div className="flex flex-wrap gap-2">
      {Object.entries(LABELS).map(([key, label]) => {
        const v = counts?.[key];
        if (!v) return null;
        return (
          <span key={key} className="rounded-full border border-border bg-secondary px-3 py-1 text-xs text-secondary-foreground">
            {label}: {v}
          </span>
        );
      })}
    </div>
  );
}

function ScoreBadge({ score }) {
  if (!score) return null;
  return (
    <span className="rounded-full border border-primary/30 bg-primary/10 px-3 py-1 text-xs font-medium text-primary">
      {score}
    </span>
  );
}

export default function HealthReportV3({ report }) {
  const v3 = report?.v3 || {};
  const counts = v3.status_counts || {};
  const type = report?.type || v3.section;

  return (
    <div className="space-y-6" data-testid={`health-v3-${type}`}>
      <div>
        <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-2">Health Report</p>
        <h2 className="font-serif text-3xl sm:text-4xl tracking-tight">{report.title}</h2>
        <p className="mt-3 text-secondary-foreground leading-relaxed max-w-3xl">{report.summary}</p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Panel title="Overall balance" className="flex flex-col items-center justify-center gap-4">
          <ScoreRing value={report.balance_score ?? 0} label="balance" />
          <StatusDonut breakdown={counts} />
        </Panel>
        <div className="md:col-span-2">
          <Panel title="Status breakdown">
            <StatusChips counts={counts} />
            {v3.overall?.vbs_score !== undefined && (
              <p className="mt-3 text-xs text-muted-foreground">VBS composite: {v3.overall.vbs_score}%</p>
            )}
          </Panel>
        </div>
      </div>

      {type === "physical" && (
        <>
          <Panel title="Areas to support">
            {(v3.areas_to_support?.by_note || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">{v3.areas_to_support?.interpretation || "No areas flagged."}</p>
            ) : (
              <div className="space-y-2">
                {(v3.areas_to_support?.by_note || []).map((g, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-3 flex justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm font-medium">{(g.body_areas || []).join(", ") || g.label}</p>
                      <p className="text-xs text-muted-foreground mt-1">{g.label}</p>
                    </div>
                    <StatusPill status={g.status} />
                  </div>
                ))}
              </div>
            )}
          </Panel>

          <Panel title="Immunity support">
            <div className="flex items-center justify-between mb-3">
              <p className="text-sm text-secondary-foreground">
                {v3.immunity_support?.interpretation || "Immunity-linked notes were not reached by this vocal range."}
              </p>
              <ScoreBadge score={v3.immunity_support?.score} />
            </div>
            <StrengthBars
              rows={(v3.immunity_support?.areas || [])
                .filter((it) => it.state !== "not_reached")
                .map((it) => ({
                  name: it.area,
                  score: it.state === "supported" ? 100 : 40,
                  status: it.state === "supported" ? "normal" : "low",
                }))}
            />
          </Panel>

          {v3.pattern_progression && (
            <Panel title="Pattern progression">
              <div className="flex items-center justify-between mb-2">
                <div>
                  <p className="text-xs uppercase tracking-[0.18em] text-muted-foreground">Layer</p>
                  <p className="text-2xl font-serif">
                    {v3.pattern_progression.level === 0 ? "Baseline" : `Layer ${v3.pattern_progression.level}`}
                  </p>
                </div>
                <ScoreBadge score={v3.pattern_progression.score} />
              </div>
              <p className="text-sm text-secondary-foreground">{v3.pattern_progression.interpretation}</p>
              {v3.pattern_progression.recommendation && (
                <p className="text-xs text-muted-foreground border-t border-border pt-3 mt-3">
                  {v3.pattern_progression.recommendation}
                </p>
              )}
            </Panel>
          )}

          {v3.dna_health && (
            <Panel title="Deep structural markers">
              <div className="flex items-center justify-between mb-2">
                <div>
                  <p className="text-xs uppercase tracking-[0.18em] text-muted-foreground">Balance</p>
                  <p className="text-3xl font-serif">{v3.dna_health.score}%</p>
                </div>
              </div>
              <p className="text-sm text-secondary-foreground">{v3.dna_health.interpretation}</p>
              {v3.dna_health.recommendation && (
                <p className="text-xs text-muted-foreground border-t border-border pt-3 mt-3">
                  {v3.dna_health.recommendation}
                </p>
              )}
            </Panel>
          )}
        </>
      )}

      {type === "emotional" && (
        <>
          <Panel title="Positive traits">
            <div className="flex items-center justify-between mb-3">
              <p className="text-sm text-secondary-foreground">{v3.positive_traits?.interpretation}</p>
              <ScoreBadge score={v3.positive_traits?.score} />
            </div>
            {(v3.positive_traits?.traits || []).length > 0 && (
              <div className="flex flex-wrap gap-2">
                {(v3.positive_traits?.traits || []).map((t, i) => (
                  <span key={i} className="rounded-full border border-border bg-secondary px-3 py-1 text-xs">{t}</span>
                ))}
              </div>
            )}
          </Panel>

          <Panel title="Patterns to work on">
            <div className="flex items-center justify-between mb-3">
              <p className="text-sm text-secondary-foreground">{v3.patterns_to_work_on?.interpretation}</p>
              <ScoreBadge score={v3.patterns_to_work_on?.score} />
            </div>
            {(v3.patterns_to_work_on?.by_note || []).length > 0 && (
              <div className="space-y-2">
                {(v3.patterns_to_work_on?.by_note || []).map((g, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-3">
                    <div className="flex justify-between mb-1">
                      <span className="text-sm font-medium">{domain(g.note)}</span>
                      <StatusPill status={g.status} />
                    </div>
                    <p className="text-xs text-muted-foreground leading-relaxed">{(g.patterns || []).join(", ")}</p>
                  </div>
                ))}
              </div>
            )}
          </Panel>

          <Panel title="Coping Up">
            <p className="text-sm text-secondary-foreground leading-relaxed mb-3">
              {v3.coping?.how_it_works || v3.coping?.interpretation}
            </p>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <StatusPill status={v3.coping?.active ? "normal" : "weak"} />
                <span className="text-xs text-muted-foreground">{v3.coping?.label}</span>
              </div>
              <ScoreBadge score={v3.coping?.score} />
            </div>
            {(v3.coping?.pairs || []).filter((p) => p.state === "active").length > 0 && (
              <div className="space-y-2 mb-4">
                <p className="text-xs uppercase tracking-[0.16em] text-muted-foreground">Active compensation pairs</p>
                {(v3.coping?.pairs || []).filter((p) => p.state === "active").map((p, i) => (
                  <div key={i} className="rounded-xl border border-primary/25 bg-primary/5 p-3 text-sm">
                    <span className="font-medium">{domain(p.primary)}</span>
                    <span className="text-muted-foreground"> ({p.primary_label || "Over-engaged"}) is compensating for </span>
                    <span className="font-medium">{domain(p.balancing)}</span>
                    <span className="text-muted-foreground"> ({p.balancing_label || "Quiet"})</span>
                  </div>
                ))}
              </div>
            )}
            {(v3.coping?.over_engaged_by_note || []).length > 0 && (
              <div className="space-y-2">
                <p className="text-xs uppercase tracking-[0.16em] text-muted-foreground">Over-engaged expressions</p>
                {(v3.coping?.over_engaged_by_note || []).map((g, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-3">
                    <p className="text-sm font-medium mb-2">{domain(g.note)}</p>
                    <div className="flex flex-wrap gap-2">
                      {(g.patterns || []).map((p, j) => (
                        <span key={j} className="rounded-full border border-border bg-secondary px-3 py-1 text-xs">{p}</span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
            {v3.coping?.recommendation && (
              <p className="text-xs text-muted-foreground border-t border-border pt-3 mt-4">
                Recommendation: {v3.coping.recommendation}
              </p>
            )}
          </Panel>

          <Panel title="Chakras">
            <div className="flex items-center justify-between mb-3">
              <p className="text-sm text-secondary-foreground">
                {v3.chakras?.balanced}/{v3.chakras?.total} chakras balanced
              </p>
              <ScoreBadge score={v3.chakras?.score} />
            </div>
            <StrengthBars
              rows={(v3.chakras?.chakras || []).map((c) => ({
                name: c.chakra,
                score: c.percent ?? 0,
                status: c.status,
              }))}
            />
          </Panel>
        </>
      )}

      {type === "blood" && (
        <>
          {(v3.categories || []).some((c) => c.percent !== null && c.percent !== undefined) && (
            <Panel title="Category balance">
              <CategoryRadar
                data={(v3.categories || [])
                  .filter((c) => c.percent !== null && c.percent !== undefined)
                  .map((c) => ({ name: c.category, score: c.percent }))}
              />
            </Panel>
          )}

          <Panel title="Biomarker categories">
            {(v3.categories || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">No biomarker categories available.</p>
            ) : (
              <div className="space-y-3">
                {(v3.categories || []).map((c, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-sm font-medium">{c.category}</span>
                      <span className="text-xs text-muted-foreground">
                        {c.percent === null || c.percent === undefined ? "Not reached" : `${c.percent}% supported`} · {c.supported}/{c.total}
                      </span>
                    </div>
                    <p className="mt-2 text-xs text-muted-foreground">{c.suggestion}</p>
                    {(c.markers_to_monitor || []).length > 0 && (
                      <p className="mt-2 text-xs text-secondary-foreground">
                        Monitor: {(c.markers_to_monitor || []).join(", ")}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}
            {v3.not_reached?.all && (
              <p className="text-sm text-muted-foreground mt-3">Octave 6 was not reached by this vocal range.</p>
            )}
          </Panel>
        </>
      )}

      {report.disclaimer && (
        <p className="text-xs text-muted-foreground leading-relaxed border-t border-border pt-4">{report.disclaimer}</p>
      )}
    </div>
  );
}
