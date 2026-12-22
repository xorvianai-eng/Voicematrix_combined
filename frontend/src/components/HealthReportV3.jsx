const LABELS = {
  hyperactive: "Over-engaged",
  high: "Strong",
  normal: "Balanced",
  low: "Monitor",
  weak: "Needs support",
  missing: "Not detected",
  not_reached: "Not reached",
};

function Chip({ label, value }) {
  if (!value) return null;
  return (
    <span className="rounded-full border border-border bg-secondary px-3 py-1 text-xs text-secondary-foreground">
      {label}: {value}
    </span>
  );
}

function Section({ title, children }) {
  return (
    <section className="rounded-2xl border border-border bg-card p-5 sm:p-6 space-y-4">
      <h3 className="font-serif text-2xl tracking-tight">{title}</h3>
      {children}
    </section>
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

      <div className="flex flex-wrap gap-2">
        <span className="rounded-full border border-primary/30 bg-primary/10 px-3 py-1 text-xs text-primary font-medium">
          Balance score: {report.balance_score} / 100
        </span>
        {Object.entries(LABELS).map(([key, label]) => (
          <Chip key={key} label={label} value={counts[key]} />
        ))}
      </div>

      {type === "physical" && (
        <>
          <Section title="Areas to support">
            {(v3.areas_to_support?.by_note || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">{v3.areas_to_support?.interpretation || "No areas flagged."}</p>
            ) : (
              <div className="space-y-3">
                {(v3.areas_to_support?.by_note || []).map((g, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-4">
                    <div className="flex items-center justify-between gap-3">
                      <span className="text-sm font-medium">{g.label}</span>
                      <span className="text-xs text-muted-foreground">{g.status}</span>
                    </div>
                    <p className="mt-2 text-xs text-muted-foreground leading-relaxed">
                      {(g.body_areas || []).join(", ") || "Body-area frequency"}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </Section>

          <Section title="Immunity support">
            <p className="text-sm text-secondary-foreground">
              {v3.immunity_support?.interpretation || "Immunity-linked notes were not reached by this vocal range."}
            </p>
            <div className="grid gap-2 sm:grid-cols-2">
              {(v3.immunity_support?.areas || []).map((item, i) => (
                <div key={i} className="rounded-xl border border-border bg-background/40 p-3 flex justify-between gap-3">
                  <span className="text-sm">{item.area}</span>
                  <span className="text-xs text-muted-foreground">{item.label}</span>
                </div>
              ))}
            </div>
          </Section>
        </>
      )}

      {type === "emotional" && (
        <>
          <Section title="Positive traits">
            {(v3.positive_traits?.traits || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">{v3.positive_traits?.interpretation}</p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {(v3.positive_traits?.traits || []).map((t, i) => (
                  <span key={i} className="rounded-full border border-border bg-secondary px-3 py-1 text-xs">{t}</span>
                ))}
              </div>
            )}
          </Section>

          <Section title="Patterns to work on">
            {(v3.patterns_to_work_on?.by_note || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">{v3.patterns_to_work_on?.interpretation}</p>
            ) : (
              <div className="space-y-3">
                {(v3.patterns_to_work_on?.by_note || []).map((g, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-4">
                    <p className="text-sm font-medium mb-2">{g.label}</p>
                    <p className="text-xs text-muted-foreground leading-relaxed">
                      {(g.patterns || []).join(", ") || "No patterns listed."}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </Section>

          <Section title="Coping">
            <p className="text-sm text-secondary-foreground">
              {v3.coping?.interpretation || "No compensating note pairs in this recording."}
            </p>
            {(v3.coping?.over_engaged_patterns || []).length > 0 && (
              <div className="flex flex-wrap gap-2">
                {(v3.coping?.over_engaged_patterns || []).map((p, i) => (
                  <span key={i} className="rounded-full border border-border bg-secondary px-3 py-1 text-xs">{p}</span>
                ))}
              </div>
            )}
          </Section>

          <Section title="Chakras">
            <div className="grid gap-2 sm:grid-cols-2">
              {(v3.chakras?.chakras || []).map((c, i) => (
                <div key={i} className="rounded-xl border border-border bg-background/40 p-3">
                  <div className="flex justify-between gap-2 text-sm">
                    <span>{c.chakra}</span>
                    <span className="text-xs text-muted-foreground">{c.label}</span>
                  </div>
                  <div className="mt-2 h-2 rounded-full bg-secondary overflow-hidden">
                    <div className="h-full rounded-full bg-primary" style={{ width: `${c.percent ?? 0}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </Section>
        </>
      )}

      {type === "blood" && (
        <Section title="Biomarker categories">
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
            <p className="text-sm text-muted-foreground">Octave 6 was not reached by this vocal range.</p>
          )}
        </Section>
      )}

      {report.disclaimer && (
        <p className="text-xs text-muted-foreground leading-relaxed border-t border-border pt-4">{report.disclaimer}</p>
      )}
    </div>
  );
}
