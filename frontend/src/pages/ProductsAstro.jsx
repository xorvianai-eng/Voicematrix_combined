import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { ArrowLeft, ArrowRight, Sparkles } from "lucide-react";

const fade = { initial: { opacity: 0, y: 20 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true } };

const tracks = [
  {
    title: "Full Astro Planet Activation",
    subtitle: "Voice recording on each 15th day",
    tiers: [
      { name: "Prarambh", duration: "30 days", price: "₹4,999", href: "https://rzp.io/rzp/astroelite", image: "/products/astro-planet-30.jpg" },
      { name: "Shakti", duration: "60 days", price: "₹8,999", href: "https://rzp.io/rzp/Shaktielite", image: "/products/astro-planet-60.jpg", popular: true },
      { name: "Siddhi", duration: "90 days", price: "₹12,999", href: "https://rzp.io/rzp/siddhielite", image: "/products/astro-planet-90.jpg" },
    ],
  },
  {
    title: "Nakshatra Prime Activation",
    subtitle: "Voice-guided Nakshatra protocol",
    tiers: [
      { name: "Prarambh", duration: "30 days", price: "₹5,999", href: "https://rzp.io/rzp/nakshatraprarambh", image: "/products/astro-nakshatra-30.jpg" },
      { name: "Shakti", duration: "60 days", price: "₹10,999", href: "https://rzp.io/rzp/nakshatrashakti", image: "/products/astro-nakshatra-60.jpg", popular: true },
      { name: "Siddhi", duration: "90 days", price: "₹14,999", href: "https://rzp.io/rzp/nakshatrasiddhi", image: "/products/astro-nakshatra-90.jpg" },
    ],
  },
  {
    title: "Wealth Flow Activation",
    subtitle: "Money Nakshatra protocol",
    tiers: [
      { name: "Prarambh", duration: "30 days", price: "₹4,999", href: "https://rzp.io/rzp/wealthprarambh", image: "/products/astro-wealth-30.jpg" },
      { name: "Shakti", duration: "60 days", price: "₹8,999", href: "https://rzp.io/rzp/wealthshakti", image: "/products/astro-wealth-60.jpg", popular: true },
      { name: "Siddhi", duration: "90 days", price: "₹12,999", href: "https://rzp.io/rzp/wealthsiddhi", image: "/products/astro-wealth-90.jpg" },
    ],
  },
  {
    title: "Career Acceleration Activation",
    subtitle: "Career Nakshatra protocol",
    tiers: [
      { name: "Prarambh", duration: "30 days", price: "₹4,999", href: "https://rzp.io/rzp/careerprarambh", image: "/products/astro-career-30.jpg" },
      { name: "Shakti", duration: "60 days", price: "₹8,999", href: "https://rzp.io/rzp/careershakti", image: "/products/astro-career-60.jpg", popular: true },
      { name: "Siddhi", duration: "90 days", price: "₹12,999", href: "https://rzp.io/rzp/careersiddhi", image: "/products/astro-career-90.jpg" },
    ],
  },
  {
    title: "Relationship Harmony Activation",
    subtitle: "Relationship Nakshatra protocol",
    tiers: [
      { name: "Prarambh", duration: "30 days", price: "₹4,999", href: "https://rzp.io/rzp/relationshipprarambh", image: "/products/astro-relationship-30.jpg" },
      { name: "Shakti", duration: "60 days", price: "₹8,999", href: "https://rzp.io/rzp/relationshipshakti", image: "/products/astro-relationship-60.jpg", popular: true },
      { name: "Siddhi", duration: "90 days", price: "₹12,999", href: "https://rzp.io/rzp/relationshipsiddhi", image: "/products/astro-relationship-90.jpg" },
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
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {track.tiers.map((tier) => (
              <a key={tier.name} href={tier.href} target="_blank" rel="noopener noreferrer"
                className={`group rounded-2xl border overflow-hidden flex flex-col hover:-translate-y-1 transition-transform ${tier.popular ? "border-2 border-primary bg-primary/5" : "border-border bg-card"}`}>
                <div className="relative h-44 overflow-hidden bg-secondary">
                  <img src={tier.image} alt={`${track.title} ${tier.name}`} className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" onError={(e) => { e.target.style.display = "none"; }} />
                  {tier.popular && <span className="absolute top-3 right-3 text-[10px] uppercase tracking-[0.2em] bg-primary text-primary-foreground px-3 py-1 rounded-full">Most popular</span>}
                </div>
                <div className="p-6 flex flex-col flex-1">
                  <h3 className="font-serif text-xl mb-1">{tier.name}</h3>
                  <p className="text-xs uppercase tracking-[0.15em] text-muted-foreground mb-4">{tier.duration}</p>
                  <p className="font-serif text-3xl mb-4">{tier.price}</p>
                  <Button className="w-full rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold mt-auto">Buy <ArrowRight size={15} strokeWidth={1.5} /></Button>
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
                <Button className="w-full rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">Buy report <ArrowRight size={15} strokeWidth={1.5} /></Button>
              </div>
            </a>
          </motion.div>
        ))}
      </div>
    </div>
  );
}