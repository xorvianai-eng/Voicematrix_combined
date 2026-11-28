import { User } from "lucide-react";

const TEAM = [
  {
    id: "1",
    name: "Dr. Mahesh Hukmani",
    role: "Founder - Voice-Frequency Wellness",
    bio: "Pioneer of the VoiceMatrix method, mapping the human voice to wellness insight through sound-frequency analysis."
  },
  {
    id: "2",
    name: "Aditi Rao",
    role: "Head of Sound Therapy",
    bio: "Designs the precision sound-frequency prescriptions and the Inner Genie meditation library."
  },
  {
    id: "3",
    name: "Kabir Menon",
    role: "Lead Practitioner",
    bio: "Guides members through their frequency maps and the 11-day scan cycle."
  },
  {
    id: "4",
    name: "Sara Iyer",
    role: "Wellness Research",
    bio: "Curates the rule tables and keeps every report grounded in responsible, physician-first language."
  }
];

export default function Team() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <div className="max-w-2xl mb-16 text-center mx-auto">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Our Team</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">The minds behind the frequencies.</h1>
        <p className="text-muted-foreground leading-relaxed">A dedicated team of practitioners, researchers, and sound therapists committed to responsible wellness mapping.</p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
        {TEAM.map((member) => (
          <div key={member.id} className="rounded-2xl border border-border bg-card p-8 flex flex-col items-center text-center">
            <span className="grid place-items-center h-20 w-20 rounded-full bg-primary/10 text-primary mb-6">
              <User className="h-10 w-10" strokeWidth={1.5} />
            </span>
            <h3 className="font-serif text-xl font-semibold mb-1">{member.name}</h3>
            <p className="text-sm text-primary font-medium mb-4">{member.role}</p>
            <p className="text-sm text-muted-foreground leading-relaxed">{member.bio}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
