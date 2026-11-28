import { Quote } from "lucide-react";

const TESTIMONIALS = [
  {
    id: "1",
    name: "Priya S.",
    plan: "60-day member",
    text: "The scan was effortless and the report was surprisingly clear. It gave me gentle nudges I later discussed with my doctor."
  },
  {
    id: "2",
    name: "Rahul M.",
    plan: "Free scan",
    text: "I love the audio narration - listening to my report feels far more personal than reading a PDF."
  },
  {
    id: "3",
    name: "Ananya K.",
    plan: "90-day member",
    text: "The sound-frequency prescriptions became part of my daily ritual. The streak tracking keeps me consistent."
  },
  {
    id: "4",
    name: "Vikram D.",
    plan: "Practitioner",
    text: "As a practitioner, the octave grid is a beautiful, honest way to show clients their frequency profile."
  },
  {
    id: "5",
    name: "Meera J.",
    plan: "30-day member",
    text: "What I appreciate most is the responsible tone - it never claims to diagnose, just to guide."
  },
  {
    id: "6",
    name: "Arjun P.",
    plan: "90-day member",
    text: "Comparing scans over time helped me see real change. The 11-day cycle keeps it structured."
  }
];

export default function Testimonials() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <div className="max-w-2xl mb-16 text-center mx-auto">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Testimonials</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">Voices of the Community</h1>
        <p className="text-muted-foreground leading-relaxed">Hear from members and practitioners who have integrated VoiceMatrix into their wellness journey.</p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {TESTIMONIALS.map((t) => (
          <div key={t.id} className="rounded-2xl border border-border bg-card p-8 flex flex-col justify-between">
            <div>
              <Quote className="h-8 w-8 text-primary/30 mb-4" strokeWidth={1.5} />
              <p className="text-lg leading-relaxed mb-6 font-serif text-foreground/90">
                "{t.text}"
              </p>
            </div>
            <div className="mt-auto">
              <p className="font-semibold text-foreground">{t.name}</p>
              <p className="text-sm text-muted-foreground">{t.plan}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
