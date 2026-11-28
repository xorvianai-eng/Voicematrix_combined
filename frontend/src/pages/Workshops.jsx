import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { GraduationCap } from "lucide-react";

const WORKSHOPS = [
  {
    id: "1",
    title: "VoiceMatrix Practitioner",
    description: "Become a certified VoiceMatrix AI practitioner and learn to read voice-frequency maps.",
    price: 79000,
    image_url: "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"
  },
  {
    id: "2",
    title: "Our Health Memberships",
    description: "A guided onboarding into the membership journey and the 11-day scan cycle.",
    price: 79000,
    image_url: "https://images.unsplash.com/photo-1522075782449-e45a34f1ddfb?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"
  },
  {
    id: "3",
    title: "Hertz Harmonica Mentorship",
    description: "Mentorship in sound-frequency therapy and prescription design.",
    price: 79000,
    image_url: "https://images.unsplash.com/photo-1593810451410-8fbb422cc15e?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"
  },
  {
    id: "4",
    title: "Becoming a Self Healing Genie",
    description: "A transformational program in self-directed sound healing.",
    price: 79000,
    image_url: "https://images.unsplash.com/photo-1506126613408-eca07ce68773?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"
  },
  {
    id: "5",
    title: "The Sickness Freedom Challenge",
    description: "A cohort-based challenge to build lasting frequency-wellness habits.",
    price: 79000,
    image_url: "https://images.unsplash.com/photo-1617994452722-4145e196248b?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"
  }
];

export default function Workshops() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <div className="max-w-2xl mb-16">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Workshops</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">Learn the craft of frequency wellness.</h1>
        <p className="text-muted-foreground leading-relaxed">Immersive cohort programs led by VoiceMatrix AI practitioners, with limited seats per cohort.</p>
      </div>

      <div className="space-y-4">
        {WORKSHOPS.map((w, i) => (
          <div key={w.id} className="rounded-2xl border border-border bg-card p-6 sm:p-8 flex flex-col md:flex-row md:items-center gap-6" data-testid={`workshop-${i}`}>
            {w.image_url ? (
              <img src={w.image_url} alt={w.title} className="h-20 w-20 rounded-2xl object-cover shrink-0" />
            ) : (
              <span className="grid place-items-center h-14 w-14 rounded-2xl bg-primary/15 text-primary shrink-0"><GraduationCap strokeWidth={1.5} /></span>
            )}
            <div className="flex-1">
              <h3 className="font-serif text-2xl mb-1">{w.title}</h3>
              <p className="text-muted-foreground text-sm leading-relaxed max-w-2xl">{w.description}</p>
            </div>
            <div className="flex items-center gap-5 md:flex-col md:items-end">
              <span className="font-serif text-2xl text-primary">₹{Number(w.price || 0).toLocaleString("en-IN")}</span>
              <Link to="/book"><Button className="rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold whitespace-nowrap" data-testid={`workshop-register-${i}`}>Register</Button></Link>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
