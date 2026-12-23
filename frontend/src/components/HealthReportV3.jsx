import { ScoreRing, StatusDonut, StrengthBars, CategoryRadar } from "@/components/viz/ReportViz";

/* ---------- Metadata ---------- */

const STATUS_META = {
  hyperactive: { label: "Over-engaged",     desc: "Active symphony",    cls: "border-rose-500/40 bg-rose-500/10 text-rose-500" },
  high:        { label: "Strong",           desc: "Strong presence",    cls: "border-orange-500/40 bg-orange-500/10 text-orange-500" },
  normal:      { label: "Balanced",         desc: "Balanced flow",      cls: "border-emerald-500/40 bg-emerald-500/10 text-emerald-600" },
  low:         { label: "Monitor",          desc: "Gentle monitoring",  cls: "border-amber-500/40 bg-amber-500/10 text-amber-600" },
  weak:        { label: "Gentle attention", desc: "Soft awareness",     cls: "border-slate-500/40 bg-slate-500/10 text-slate-500" },
  missing:     { label: "Not detected",     desc: "Gentle nurturing",   cls: "border-slate-700/40 bg-slate-700/10 text-slate-500" },
  not_reached: { label: "Not reached",      desc: "Out of vocal range", cls: "border-border bg-secondary text-muted-foreground" },
};

const ORDER = ["hyperactive", "high", "normal", "low", "weak", "missing", "not_reached"];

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

/* ---------- Atoms ---------- */

function Eyebrow({ children }) {
  return (
    <p className="text-[10px] uppercase tracking-[0.22em] font-semibold text-muted-foreground">
      {children}
    </p>
  );
}

function StatusBadge({ status }) {
  const meta = STATUS_META[status] || STATUS_META.normal;
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider ${meta.cls}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current opacity-70" />
      {meta.label}
    </span>
  );
}

function ScoreBadge({ score }) {
  if (!score) return null;
  return (
    <span className="rounded-full border border-primary/30 bg-primary/10 px-3 py-1 text-xs font-medium text-primary tabular-nums">
      {score}
    </span>
  );
}

function ChipRow({ items }) {
  if (!items || items.length === 0) return null;
  return (
    <div className="flex flex-wrap gap-2">
      {items.map((t, i) => (
        <span
          key={i}
          className="rounded-full border border-border bg-secondary/60 px-3 py-1 text-xs text-secondary-foreground"
        >
          {t}
        </span>
      ))}
    </div>
  );
}

function Interpretation({ text, recommendation }) {
  if (!text && !recommendation) return null;
  return (
    <div className="space-y-3 border-t border-border pt-4">
      {text && (
        <p className="font-serif italic text-base text-foreground/90 leading-relaxed border-l-2 border-primary/40 pl-4">
          {text}
        </p>
      )}
      {recommendation && (
        <div className="rounded-xl border border-border bg-secondary/40 p-4 space-y-1">
          <Eyebrow>Recommendation</Eyebrow>
          <p className="text-sm text-secondary-foreground leading-relaxed">{recommendation}</p>
        </div>
      )}
    </div>
  );
}

function SubHeading({ children }) {
  return <h3 className="font-serif text-lg tracking-tight mb-2">{children}</h3>;
}

function Section({ index, kicker, title, description, score, children }) {
  return (
    <section className="rounded-2xl border border-border bg-card p-6 sm:p-8 space-y-5">
      <header className="space-y-2">
        {kicker && <Eyebrow>{kicker}</Eyebrow>}
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-serif text-2xl sm:text-3xl tracking-tight leading-tight">
            {index && (
              <span className="text-muted-foreground/50 mr-2 font-normal tabular-nums">
                {String(index).padStart(2, "0")}
              </span>
            )}
            {title}
          </h2>
          {score && <ScoreBadge score={score} />}
        </div>
        {description && (
          <p className="text-sm text-muted-foreground leading-relaxed max-w-3xl">{description}</p>
        )}
      </header>
      {children}
    </section>
  );
}

function WrapperHeading({ kicker, title }) {
  return (
    <header className="pt-4 space-y-1 border-t border-border">
      {kicker && <Eyebrow>{kicker}</Eyebrow>}
      <h2 className="font-serif text-3xl sm:text-4xl tracking-tight leading-tight">{title}</h2>
    </header>
  );
}

function VibrationCards({ counts }) {
  const keys = ORDER.filter(
    (k) => k !== "not_reached" || (counts?.not_reached || 0) > 0
  );
  const total = keys.reduce((s, k) => s + (counts?.[k] || 0), 0) || 1;
  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3">
      {keys.map((k) => {
        const n = counts?.[k] || 0;
        const meta = STATUS_META[k];
        const pct = Math.round((n / total) * 100);
        return (
          <div key={k} className="rounded-xl border border-border bg-background/40 p-4">
            <Eyebrow>{meta.label}</Eyebrow>
            <p className="mt-2 font-serif text-3xl tracking-tight tabular-nums">{n}</p>
            <p className="text-xs text-muted-foreground">
              {pct}% · {meta.desc}
            </p>
          </div>
        );
      })}
    </div>
  );
}

function StatGrid({ rows }) {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
      {rows.map((s, i) => (
        <div key={i} className="rounded-xl border border-border bg-background/40 p-4">
          <Eyebrow>{s.label}</Eyebrow>
          <p className="mt-2 font-serif text-3xl tracking-tight tabular-nums">
            {s.value}%
          </p>
          <div className="mt-2 h-1.5 rounded-full bg-secondary overflow-hidden">
            <div className="h-full bg-primary" style={{ width: `${s.value}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}

/* ---------- Main ---------- */

export default function HealthReportV3({ report }) {
  const v3 = report?.v3 || {};
  const counts = v3.status_counts || {};
  const type = report?.type || v3.section;
  const octave = report?.octave || v3?.octave;
  const vbsScore = v3?.overall?.vbs_score;
  const balance = report?.balance_score ?? 0;

  return (
    <article className="space-y-8" data-testid={`health-v3-${type}`}>
      {/* Header */}
      <header className="space-y-3">
        <Eyebrow>Health Report · Octave {octave}</Eyebrow>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight leading-tight">
          {report.title}
        </h1>
        <p className="text-base sm:text-lg text-secondary-foreground leading-relaxed max-w-3xl">
          {report.summary}
        </p>
        <div className="flex flex-wrap gap-2 pt-1">
          <span className="rounded-full border border-primary/30 bg-primary/10 px-3 py-1 text-xs font-medium text-primary tabular-nums">
            Balance score · {balance} / 100
          </span>
          {vbsScore !== undefined && (
            <span className="rounded-full border border-border bg-secondary px-3 py-1 text-xs text-secondary-foreground tabular-nums">
              VBS composite · {vbsScore}%
            </span>
          )}
        </div>
      </header>

      {/* Top gauge + vibration breakdown */}
      <div className="grid gap-4 md:grid-cols-3">
        <section className="rounded-2xl border border-border bg-card p-6 space-y-4 flex flex-col items-center justify-center">
          <Eyebrow>Overall balance</Eyebrow>
          <ScoreRing value={balance} label="balance" />
          <StatusDonut breakdown={counts} />
        </section>
        <div className="md:col-span-2">
          <Section kicker="Pattern overview" title="Understanding body vibrations">
            <VibrationCards counts={counts} />
          </Section>
        </div>
      </div>

      {/* Method */}
      <Section kicker="Method" title="How voice harmony works">
        <p className="text-sm text-secondary-foreground leading-relaxed max-w-3xl">
          Your voice carries subtle frequency patterns from across the body. A 30-second recording lets the
          engine measure the vibration profile for each note and compare it with the balanced range.
        </p>
        <div className="grid sm:grid-cols-4 gap-3">
          {[
            "Record 30 seconds",
            "Measure vibrations",
            "Compare with the balanced range",
            "Create insights",
          ].map((step, i) => (
            <div key={i} className="rounded-xl border border-border bg-background/40 p-4">
              <Eyebrow>Step {String(i + 1).padStart(2, "0")}</Eyebrow>
              <p className="mt-1 text-sm text-secondary-foreground">{step}</p>
            </div>
          ))}
        </div>
      </Section>

      {/* ---------- PHYSICAL ---------- */}
      {type === "physical" && (
        <>
          <WrapperHeading kicker="Physical section" title="Physical balance awareness" />

          <Section
            index={1}
            kicker="Physical · Immunity mapping"
            title="Immunity mapping"
            description="Immunity-linked notes — how many are balanced in this recording."
            score={v3.immunity_support?.score}
          >
            <p className="text-sm text-secondary-foreground">{v3.immunity_support?.interpretation}</p>
            <StrengthBars
              rows={(v3.immunity_support?.areas || [])
                .filter((it) => it.state !== "not_reached")
                .map((it) => ({
                  name: it.area,
                  score: it.state === "supported" ? 100 : 40,
                  status: it.state === "supported" ? "normal" : "low",
                }))}
            />
          </Section>

          <Section
            index={2}
            kicker="Physical · Body areas"
            title="Areas to support"
            description="Body areas linked to notes below the balanced range — worth supporting and monitoring."
          >
            {(v3.areas_to_support?.by_note || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">
                {v3.areas_to_support?.interpretation || "No areas flagged."}
              </p>
            ) : (
              <div className="space-y-2">
                {(v3.areas_to_support?.by_note || []).map((g, i) => (
                  <div
                    key={i}
                    className="rounded-xl border border-border bg-background/40 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <p className="text-sm font-medium">
                        {(g.body_areas || []).join(", ") || "Body-area frequency"}
                      </p>
                    </div>
                    <StatusBadge status={g.status} />
                  </div>
                ))}
              </div>
            )}
            {v3.areas_to_support?.interpretation && (
              <Interpretation text={v3.areas_to_support.interpretation} />
            )}
          </Section>

          {v3.organ_risk && (
            <Section
              index={3}
              kicker="Physical · Organ patterns"
              title="Organ pattern awareness"
              score={v3.organ_risk?.score}
            >
              <p className="text-sm text-secondary-foreground">
                {v3.organ_risk.present
                  ? "Some organs show gentle variations — a signal to bring awareness to these areas."
                  : "All organs are showing balanced patterns."}
              </p>
              {(v3.organ_risk?.organs_at_risk || []).length > 0 && (
                <ChipRow items={v3.organ_risk.organs_at_risk} />
              )}
            </Section>
          )}

          {v3.pattern_progression && (
            <Section
              index={4}
              kicker="Physical · Pattern progression"
              title="Pattern progression mapping"
              score={v3.pattern_progression?.score}
            >
              <div className="flex flex-col gap-3">
                <div>
                  <Eyebrow>Layer</Eyebrow>
                  <p className="font-serif text-3xl tracking-tight">
                    {v3.pattern_progression.level === 0
                      ? "Baseline"
                      : `Layer ${v3.pattern_progression.level}`}
                  </p>
                </div>
                <Interpretation
                  text={v3.pattern_progression.interpretation}
                  recommendation={v3.pattern_progression.recommendation}
                />
              </div>
            </Section>
          )}

          {v3.dna_health && (
            <Section
              index={5}
              kicker="Physical · Deep markers"
              title="Deep structural markers"
              score={`${v3.dna_health.score}%`}
            >
              <p className="text-sm text-secondary-foreground">{v3.dna_health.interpretation}</p>
              <Interpretation recommendation={v3.dna_health.recommendation} />
            </Section>
          )}

          <Section
            kicker="Summary"
            title="Overall physical harmony"
            score={vbsScore !== undefined ? `${vbsScore}%` : undefined}
          >
            <StatGrid
              rows={[
                { label: "Immunity support", value: v3.immunity_support?.percent ?? 0 },
                { label: "Organ patterns", value: v3.organ_risk?.percent ?? 0 },
                { label: "Pattern progression", value: v3.pattern_progression?.percent ?? 0 },
                { label: "Deep structural markers", value: v3.dna_health?.score ?? 0 },
              ]}
            />
            {v3.overall?.primary_area && (
              <p className="text-sm text-secondary-foreground">
                Primary area for gentle attention:{" "}
                <span className="font-medium text-foreground">
                  {v3.overall.primary_area[0]} ({v3.overall.primary_area[1]}%)
                </span>
              </p>
            )}
            <Interpretation
              text={v3.overall?.interpretation}
              recommendation={v3.overall?.recommendation}
            />
          </Section>
        </>
      )}

      {/* ---------- EMOTIONAL ---------- */}
      {type === "emotional" && (
        <>
          {v3.recording_too_low && (
            <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-700">
              This vocal range did not reach the octave required for this section — record a little higher and
              try again.
            </div>
          )}

          <WrapperHeading kicker="Emotional section" title="Emotional balance mapping" />

          <Section
            index={1}
            kicker="Emotional · Strengths"
            title="Positive personality traits"
            description="Qualities that reflect balanced notes — your emotional foundation."
            score={v3.positive_traits?.score}
          >
            {(v3.positive_traits?.traits || []).length > 0 ? (
              <ChipRow items={v3.positive_traits.traits} />
            ) : (
              <p className="text-sm text-muted-foreground">
                No positive traits detected in this recording.
              </p>
            )}
            <Interpretation
              text={v3.positive_traits?.interpretation}
              recommendation={v3.positive_traits?.recommendation}
            />
          </Section>

          <Section
            index={2}
            kicker="Emotional · Patterns"
            title="Subconscious awareness patterns"
            description="Subtle themes associated with notes below the balanced range — worth gentle attention."
            score={v3.patterns_to_work_on?.score}
          >
            {(v3.patterns_to_work_on?.by_note || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">
                {v3.patterns_to_work_on?.interpretation || "No patterns flagged."}
              </p>
            ) : (
              <div className="space-y-3">
                {(v3.patterns_to_work_on?.by_note || []).map((g, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-4 space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="text-sm font-medium">{domain(g.note)}</p>
                      <StatusBadge status={g.status} />
                    </div>
                    <ChipRow items={g.patterns || []} />
                  </div>
                ))}
              </div>
            )}
            <Interpretation
              text={v3.patterns_to_work_on?.interpretation}
              recommendation={v3.patterns_to_work_on?.recommendation}
            />
          </Section>

          <Section
            index={3}
            kicker="Emotional · Natural balance flow"
            title="Natural balance flow"
            description="Your mind-body system maintains balance through a compensatory mechanism — how conscious and subconscious energies interact."
            score={v3.coping?.score}
          >
            <p className="text-sm text-secondary-foreground leading-relaxed">
              {v3.coping?.how_it_works}
            </p>

            <div className="flex flex-wrap items-center gap-2 pt-1">
              <StatusBadge status={v3.coping?.active ? "normal" : "weak"} />
              <span className="text-xs text-muted-foreground">
                {v3.coping?.active ? "Active compensation" : "Not active"}
              </span>
            </div>

            {(v3.coping?.pairs || []).filter((p) => p.state === "active").length > 0 && (
              <div className="space-y-2">
                <SubHeading>Active compensation pairs</SubHeading>
                {(v3.coping?.pairs || [])
                  .filter((p) => p.state === "active")
                  .map((p, i) => (
                    <div key={i} className="rounded-xl border border-primary/25 bg-primary/5 p-4 text-sm">
                      <span className="font-medium">{domain(p.primary)}</span>
                      <span className="text-muted-foreground">
                        {" "}({p.primary_label || "Over-engaged"}) is compensating for{" "}
                      </span>
                      <span className="font-medium">{domain(p.balancing)}</span>
                      <span className="text-muted-foreground">
                        {" "}({p.balancing_label || "Quiet"})
                      </span>
                    </div>
                  ))}
              </div>
            )}

            {(v3.coping?.over_engaged_by_note || []).length > 0 && (
              <div className="space-y-2">
                <SubHeading>Over-engaged expressions</SubHeading>
                {(v3.coping?.over_engaged_by_note || []).map((g, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-4 space-y-2">
                    <p className="text-sm font-medium">{domain(g.note)}</p>
                    <ChipRow items={g.patterns || []} />
                  </div>
                ))}
              </div>
            )}

            {(v3.coping?.over_engaged_by_note || []).length === 0 &&
              (v3.coping?.over_engaged_patterns || []).length > 0 && (
                <ChipRow items={v3.coping.over_engaged_patterns} />
              )}

            <Interpretation
              text={v3.coping?.interpretation}
              recommendation={v3.coping?.recommendation}
            />
          </Section>

          <Section
            index={4}
            kicker="Emotional · Energy centers"
            title="Chakra balance"
            description="Energy centres associated with the natural notes."
            score={v3.chakras?.score}
          >
            <p className="text-sm text-secondary-foreground">
              {v3.chakras?.balanced} of {v3.chakras?.total} chakras are balanced in this recording.
            </p>
            <StrengthBars
              rows={(v3.chakras?.chakras || []).map((c) => ({
                name: c.chakra,
                score: c.percent ?? 0,
                status: c.status,
              }))}
            />
            {(v3.chakras?.recommendations || []).length > 0 && (
              <div className="space-y-2">
                <SubHeading>Chakra-specific notes</SubHeading>
                <ul className="space-y-2 text-sm text-secondary-foreground">
                  {(v3.chakras?.recommendations || []).map((r, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-primary/60 shrink-0" />
                      <span>{r}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </Section>

          <Section
            kicker="Summary"
            title="Overall emotional harmony"
            score={vbsScore !== undefined ? `${vbsScore}%` : undefined}
          >
            <StatGrid
              rows={[
                { label: "Positive traits", value: v3.positive_traits?.percent ?? 0 },
                { label: "Subconscious patterns", value: v3.patterns_to_work_on?.percent ?? 0 },
                { label: "Natural balance flow", value: v3.coping?.percent ?? 0 },
                { label: "Chakras", value: v3.chakras?.percent ?? 0 },
              ]}
            />
            {v3.overall?.primary_area && (
              <p className="text-sm text-secondary-foreground">
                Primary area for gentle attention:{" "}
                <span className="font-medium text-foreground">{v3.overall.primary_area}</span>
              </p>
            )}
            <Interpretation text={v3.overall?.interpretation} />
          </Section>
        </>
      )}

      {/* ---------- BLOOD ---------- */}
      {type === "blood" && (
        <>
          <WrapperHeading kicker="Blood section" title="Blood biomarkers overview" />

          {(v3.categories || []).some((c) => c.percent !== null && c.percent !== undefined) && (
            <Section
              index={1}
              kicker="Blood · Balance map"
              title="Category balance"
              description="Biomarker categories based on octave 6 frequencies."
            >
              <CategoryRadar
                data={(v3.categories || [])
                  .filter((c) => c.percent !== null && c.percent !== undefined)
                  .map((c) => ({ name: c.category, score: c.percent }))}
              />
            </Section>
          )}

          <Section
            index={2}
            kicker="Blood · Categories"
            title="Biomarker categories"
            description="Supported / monitor markers per category."
          >
            {(v3.categories || []).length === 0 ? (
              <p className="text-sm text-muted-foreground">No biomarker categories available.</p>
            ) : (
              <div className="space-y-3">
                {(v3.categories || []).map((c, i) => (
                  <div key={i} className="rounded-xl border border-border bg-background/40 p-4 space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="text-sm font-medium">
                        <span className="text-muted-foreground mr-2 tabular-nums">{i + 1}.</span>
                        {c.category}
                      </p>
                      <span className="text-xs text-muted-foreground tabular-nums">
                        {c.percent === null || c.percent === undefined
                          ? "Not reached"
                          : `${c.percent}% supported`}{" "}
                        · {c.supported}/{c.total}
                      </span>
                    </div>
                    {c.percent !== null && c.percent !== undefined && (
                      <div className="h-1.5 rounded-full bg-secondary overflow-hidden">
                        <div className="h-full bg-primary" style={{ width: `${c.percent}%` }} />
                      </div>
                    )}
                    {c.interpretation && (
                      <p className="text-xs text-secondary-foreground">{c.interpretation}</p>
                    )}
                    <p className="text-xs text-muted-foreground">{c.suggestion}</p>
                    {(c.markers_to_monitor || []).length > 0 && (
                      <div>
                        <Eyebrow>Monitor</Eyebrow>
                        <div className="mt-1">
                          <ChipRow items={c.markers_to_monitor} />
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
            {v3.not_reached?.all && (
              <p className="text-sm text-muted-foreground mt-3">
                Octave 6 was not reached by this vocal range.
              </p>
            )}
          </Section>

          {v3.overall && (
            <Section
              index={3}
              kicker="Blood · Overall"
              title="Overall biomarker balance"
              score={v3.overall?.average !== undefined ? `${v3.overall.average}%` : undefined}
            >
              <StatGrid
                rows={(v3.overall?.primary_areas || []).map((c) => ({
                  label: c.category,
                  value: c.percent,
                }))}
              />
              {v3.overall?.interpretation && (
                <Interpretation text={v3.overall.interpretation} />
              )}
              {(v3.overall?.recommendations || []).length > 0 && (
                <div className="rounded-xl border border-border bg-secondary/40 p-4 space-y-1">
                  <Eyebrow>Recommendations</Eyebrow>
                  <ul className="space-y-2 text-sm text-secondary-foreground">
                    {(v3.overall.recommendations || []).map((r, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-primary/60 shrink-0" />
                        <span>{r}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </Section>
          )}
        </>
      )}

      {/* ---------- Supportive recommendations ---------- */}
      <Section kicker="Next steps" title="Supportive recommendations">
        <div className="grid sm:grid-cols-3 gap-3">
          {[
            { title: "Sound therapy", desc: "A short daily sound-therapy practice can support balance." },
            { title: "Monthly voice check", desc: "Repeat the scan every 3–6 months to track progress." },
            { title: "Book a session", desc: "Review findings with a qualified wellness practitioner." },
          ].map((c, i) => (
            <div key={i} className="rounded-xl border border-border bg-background/40 p-4 space-y-1">
              <p className="text-sm font-medium">{c.title}</p>
              <p className="text-xs text-muted-foreground leading-relaxed">{c.desc}</p>
            </div>
          ))}
        </div>
      </Section>

      {report.disclaimer && (
        <p className="text-xs text-muted-foreground leading-relaxed border-t border-border pt-4">
          {report.disclaimer}
        </p>
      )}
    </article>
  );
}
