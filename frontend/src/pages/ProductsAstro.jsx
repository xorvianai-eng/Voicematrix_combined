import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { ArrowLeft, ArrowRight, Sparkles, CheckCircle2, Target } from "lucide-react";

const fade = { initial: { opacity: 0, y: 20 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true } };

const tracks = [
  {
    title: "FULL ASTRO PLANET ACTIVATION",
    subtitle: "Voice Recording on the 15th day each",
    tiers: [
      {
        name: "Prarambh",
        duration: "30 Days",
        price: "₹4,999",
        theme: "The Foundation & Sound Healing",
        href: "https://rzp.io/rzp/astroelite",
        image: "/products/astro-planet-30.jpg",
        aim: "Establish a strong cosmic foundation by identifying and beginning to heal your 3 weakest planets.",
        features: [
          "Focus: 3 Weak/Missing Planets",
          "Core: 2 Sound Therapy Sessions",
          "Audio: 3 Weak Planets Note Music Collection",
          "Personalised Planetary Diet Plan for the 3 weak planets",
          "Planet Beej Mantra chanting guide for daily practice",
          "15th Day Voice Recording (1 check-in to track frequency shifts)"
        ]
      },
      {
        name: "Shakti",
        duration: "60 Days",
        price: "₹8,999",
        theme: "The Lifestyle & Aroma Reset",
        href: "https://rzp.io/rzp/Shaktielite",
        image: "/products/astro-planet-60.jpg",
        popular: true,
        aim: "Deepen your alignment by integrating advanced sound therapy, aromas, and lifestyle changes.",
        features: [
          "Focus: 5-6 Weak/Missing Planets",
          "Core: 4 Sound Therapy Sessions",
          "Audio: 5-6 Weak Planets Note Music Collection",
          "Planetary Bach Flower & Aroma Oil prescriptions for emotional balance",
          "Planet Gayatri Mantra advanced audio collection",
          "15th & 45th Day Voice Recordings (2 check-ins for mid-course correction)"
        ]
      },
      {
        name: "Siddhi",
        duration: "90 Days",
        price: "₹12,999",
        theme: "The Complete 360° Cosmic Alignment",
        href: "https://rzp.io/rzp/siddhielite",
        image: "/products/astro-planet-90.jpg",
        aim: "Achieve total cosmic alignment using physical remedies (crystals/rudraksha) and complete Nakshatra activation.",
        features: [
          "Focus: 6+ Weak/Missing Planets (All)",
          "Core: 6 Sound Therapy Sessions",
          "Audio: All Weak Planets Note Music Collection",
          "Planetary Crystal & Rudraksha recommendations (exact beads to wear)",
          "27 Nakshatra Deity Mantra",
          "15th, 45th & 75th Day Voice Recordings (3 check-ins + Final Cosmic Alignment Report)"
        ]
      },
    ],
  },
  {
    title: "Nakshatra Prime Activation",
    subtitle: "Nakshatra Resonance Activation — Voice-guided protocol",
    tiers: [
      {
        name: "Prarambh", duration: "30 days", price: "₹5,999",
        href: "https://rzp.io/rzp/nakshatraprarambh", image: "/products/astro-nakshatra-30.jpg",
        features: [
          "Focus: 1-9 Weak/Missing Nakshatras",
          "2 Sound Therapy Sessions",
          "Audio: ALL Weak/Missing Nakshatra Note Music",
          "15th Day Voice Check-in"
        ]
      },
      {
        name: "Shakti", duration: "60 days", price: "₹10,999",
        href: "https://rzp.io/rzp/nakshatrashakti", image: "/products/astro-nakshatra-60.jpg", popular: true,
        features: [
          "Focus: 10-18 Weak/Missing Nakshatras",
          "4 Sound Therapy Sessions",
          "Audio: ALL Weak/Missing Nakshatra Note Music",
          "15th & 45th Day Voice Check-ins"
        ]
      },
      {
        name: "Siddhi", duration: "90 days", price: "₹14,999",
        href: "https://rzp.io/rzp/nakshatrasiddhi", image: "/products/astro-nakshatra-90.jpg",
        features: [
          "Focus: 18+ Weak/Missing Nakshatras",
          "6 Sound Therapy Sessions",
          "Audio: ALL Weak/Missing Nakshatra Note Music",
          "15th, 45th & 75th Day Voice Check-ins"
        ]
      },
    ],
  },
  {
    title: "Wealth Flow Activation",
    subtitle: "Money Nakshatra + Planetary activation",
    tiers: [
      {
        name: "Prarambh", duration: "30 days", price: "₹4,999",
        href: "https://rzp.io/rzp/wealthprarambh", image: "/products/astro-wealth-30.jpg",
        features: [
          "Focus: 1-4 Weak/Missing Money Nakshatras",
          "Planets: 3 Weak/Missing Planets",
          "2 Sound Therapy Sessions",
          "Wealth Note Music Collection",
          "15th Day Voice Check-in"
        ]
      },
      {
        name: "Shakti", duration: "60 days", price: "₹8,999",
        href: "https://rzp.io/rzp/wealthshakti", image: "/products/astro-wealth-60.jpg", popular: true,
        features: [
          "Focus: 5-9 Weak/Missing Money Nakshatras",
          "Planets: 5-6 Weak/Missing Planets",
          "4 Sound Therapy Sessions",
          "Wealth Note Music Collection",
          "15th & 45th Day Voice Check-ins"
        ]
      },
      {
        name: "Siddhi", duration: "90 days", price: "₹12,999",
        href: "https://rzp.io/rzp/wealthsiddhi", image: "/products/astro-wealth-90.jpg",
        features: [
          "Focus: 10+ Weak/Missing Money Nakshatras",
          "Planets: 6+ Weak/Missing Planets (All)",
          "6 Sound Therapy Sessions",
          "Wealth Note Music Collection",
          "15th, 45th & 75th Day Voice Check-ins"
        ]
      },
    ],
  },
  {
    title: "Career Acceleration Activation",
    subtitle: "Career Nakshatra activation protocol",
    tiers: [
      {
        name: "Prarambh", duration: "30 days", price: "₹4,999",
        href: "https://rzp.io/rzp/careerprarambh", image: "/products/astro-career-30.jpg",
        features: [
          "Focus: 1-3 Weak/Missing Career Nakshatras",
          "2 Sound Therapy Sessions",
          "Career Note Music Collection",
          "15th Day Voice Check-in"
        ]
      },
      {
        name: "Shakti", duration: "60 days", price: "₹8,999",
        href: "https://rzp.io/rzp/careershakti", image: "/products/astro-career-60.jpg", popular: true,
        features: [
          "Focus: 4-7 Weak/Missing Career Nakshatras",
          "4 Sound Therapy Sessions",
          "Career Note Music Collection",
          "15th & 45th Day Voice Check-ins"
        ]
      },
      {
        name: "Siddhi", duration: "90 days", price: "₹12,999",
        href: "https://rzp.io/rzp/careersiddhi", image: "/products/astro-career-90.jpg",
        features: [
          "Focus: 8+ Weak/Missing Career Nakshatras",
          "6 Sound Therapy Sessions",
          "Career Note Music Collection",
          "15th, 45th & 75th Day Voice Check-ins"
        ]
      },
    ],
  },
  {
    title: "Relationship Harmony Activation",
    subtitle: "Relationship Nakshatra activation protocol",
    tiers: [
      {
        name: "Prarambh", duration: "30 days", price: "₹4,999",
        href: "https://rzp.io/rzp/relationshipprarambh", image: "/products/astro-relationship-30.jpg",
        features: [
          "Focus: 1-3 Weak/Missing Relationship Nakshatras",
          "2 Sound Therapy Sessions",
          "Harmony Note Music Collection",
          "15th Day Voice Check-in"
        ]
      },
      {
        name: "Shakti", duration: "60 days", price: "₹8,999",
        href: "https://rzp.io/rzp/relationshipshakti", image: "/products/astro-relationship-60.jpg", popular: true,
        features: [
          "Focus: 4-7 Weak/Missing Relationship Nakshatras",
          "4 Sound Therapy Sessions",
          "Harmony Note Music Collection",
          "15th & 45th Day Voice Check-ins"
        ]
      },
      {
        name: "Siddhi", duration: "90 days", price: "₹12,999",
        href: "https://rzp.io/rzp/relationshipsiddhi", image: "/products/astro-relationship-90.jpg",
        features: [
          "Focus: 8+ Weak/Missing Relationship Nakshatras",
          "6 Sound Therapy Sessions",
          "Harmony Note Music Collection",
          "15th, 45th & 75th Day Voice Check-ins"
        ]
      },
    ],
  },
];

const reports = [
  { title: "Planetary Report", price: "₹1,599", href: "https://rzp.io/l/astrofreqpackage", image: "/products/report-planetary.jpg", description: "Nine-planet vitality & karmic blueprint." },
  { title: "Money Nakshatra Report", price: "₹2,499", href: "https://rzp.io/l/moneynakshatra", image: "/products/report-money.jpg", description: "Wealth & abundance frequency analysis." },
  { title: "Career Nakshatra Report", price: "₹2,099", href: "https://rzp.io/l/voicecareer", image: "/products/report-career.jpg", description: "Professional growth & direction map." },
  { title: "Relationship Nakshatra Report", price: "₹2,499", href: "https://rzp.io/rzp/relnakshatra", image: "/products/report-relationship.jpg", description: "Love, connection & harmony frequencies." },
];

export default function ProductsAstro() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <Link to="/products" className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary mb-8">
        <ArrowLeft size={16} strokeWidth={1.5} /> Back to Products
      </Link>

      <motion.div {...fade} className="max-w-2xl mb-16">
        <span className="text-xs uppercase tracking-[0.2em] text-primary inline-flex items-center gap-2"><Sparkles size={13} strokeWidth={1.5} /> Nakshatra Mitra</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">Astro Activations.</h1>
        <p className="text-muted-foreground leading-relaxed">Voice-guided protocols. 30, 60, or 90 days. Each activation runs on your recorded voice on the 15th day.</p>
      </motion.div>

      {tracks.map((track, ti) => (
        <motion.div key={track.title} {...fade} transition={{ duration: 0.5, delay: ti * 0.05 }} className="mb-16">
          <div className="mb-6">
            <h2 className="font-serif text-2xl sm:text-3xl tracking-tight">{track.title}</h2>
            <p className="text-muted-foreground text-sm mt-1">{track.subtitle}</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5 items-stretch">
            {track.tiers.map((tier) => (
              <a key={tier.name} href={tier.href} target="_blank" rel="noopener noreferrer"
                className={`group rounded-2xl border overflow-hidden flex flex-col hover:-translate-y-1 transition-transform ${tier.popular ? "border-2 border-primary bg-primary/5" : "border-border bg-card"}`}>
                <div className="relative h-44 overflow-hidden bg-secondary shrink-0">
                  <img src={tier.image} alt={`${track.title} ${tier.name}`} className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" onError={(e) => { e.target.style.display = "none"; }} />
                  {tier.popular && <span className="absolute top-3 right-3 text-[10px] uppercase tracking-[0.2em] bg-primary text-primary-foreground px-3 py-1 rounded-full">Most popular</span>}
                </div>
                <div className="p-6 flex flex-col flex-1">
                  <h3 className="font-serif text-xl mb-1">{tier.name}</h3>
                  <p className="text-xs uppercase tracking-[0.15em] text-muted-foreground mb-1">{tier.duration}</p>
                  {tier.theme && <p className="text-sm text-primary font-medium mb-4 italic">{tier.theme}</p>}
                  <p className="font-serif text-3xl mb-6">{tier.price}</p>

                  <ul className="space-y-3 mb-6 flex-1">
                    {tier.features.map((feature, idx) => (
                      <li key={idx} className="flex items-start text-sm text-muted-foreground">
                        <CheckCircle2 size={16} className="text-primary mr-2 shrink-0 mt-0.5" strokeWidth={2} />
                        <span>{feature}</span>
                      </li>
                    ))}
                  </ul>

                  {tier.aim && (
                    <div className="mb-6 p-4 rounded-xl bg-secondary/50 border border-border">
                      <div className="flex items-center gap-2 mb-2 text-primary font-semibold text-xs uppercase tracking-wider">
                        <Target size={14} /> The Aim
                      </div>
                      <p className="text-sm text-muted-foreground leading-snug">{tier.aim}</p>
                    </div>
                  )}

                  <Button className="w-full rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold mt-auto">
                    Buy <ArrowRight size={15} strokeWidth={1.5} className="ml-2" />
                  </Button>
                </div>
              </a>
            ))}
          </div>
        </motion.div>
      ))}

      <motion.div {...fade} className="mt-24 mb-16">
        <h2 className="font-serif text-3xl tracking-tight mb-3">Individual Astro Reports</h2>
        <p className="text-muted-foreground">Buy a single report without an activation.</p>
      </motion.div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {reports.map((r, i) => (
          <motion.div key={r.title} {...fade} transition={{ duration: 0.5, delay: i * 0.08 }}>
            <a href={r.href} target="_blank" rel="noopener noreferrer" className="group block h-full rounded-2xl border border-border bg-card overflow-hidden hover:border-primary/40 hover:-translate-y-1 transition-[transform,border-color]">
              <div className="relative h-44 overflow-hidden bg-secondary">
                <img src={r.image} alt={r.title} className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" onError={(e) => { e.target.style.display = "none"; }} />
              </div>
              <div className="p-6">
                <h3 className="font-serif text-lg mb-2">{r.title}</h3>
                <p className="text-muted-foreground text-sm mb-4">{r.description}</p>
                <p className="font-serif text-2xl mb-4">{r.price}</p>
                <Button className="w-full rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">
                  Buy report <ArrowRight size={15} strokeWidth={1.5} className="ml-2" />
                </Button>
              </div>
            </a>
          </motion.div>
        ))}
      </div>
    </div>
  );
}