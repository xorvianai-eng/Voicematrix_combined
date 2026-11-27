import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Activity, Sparkles, Download, ArrowRight } from "lucide-react";

const fade = { initial: { opacity: 0, y: 20 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true } };

const categories = [
  {
    title: "Health & Wellness",
    slug: "health",
    description: "Free scan plus 30, 60 and 90-day memberships. Physical, Emotional and Blood Biomarker reports.",
    image: "/products/cat-health.jpg",
    count: "4 products",
    icon: Activity,
  },
  {
    title: "Astro Activations",
    slug: "astro",
    description: "Voice-guided protocols. 5 activation tracks plus individual Planetary, Money, Career and Relationship reports.",
    image: "/products/cat-astro.jpg",
    count: "19 products",
    icon: Sparkles,
  },
  {
    title: "Digital Downloads",
    slug: "downloads",
    description: "Frequency sounds, mantras, note music, crystals, aroma oils, Bach flowers and colour therapy.",
    image: "/products/cat-downloads.jpg",
    count: "10 downloads",
    icon: Download,
  },
];

export default function Products() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <motion.div {...fade} className="max-w-2xl mb-16">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Our Products</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">Two paths. One voice.</h1>
        <p className="text-muted-foreground leading-relaxed">Health insights from your voice. Astro activations through sound. Choose your path below.</p>
      </motion.div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {categories.map((cat, i) => {
          const Icon = cat.icon;
          return (
            <motion.div key={cat.slug} {...fade} transition={{ duration: 0.5, delay: i * 0.1 }}>
              <Link to={`/products/${cat.slug}`} className="group block h-full rounded-2xl border border-border bg-card overflow-hidden hover:border-primary/40 hover:-translate-y-1 transition-[transform,border-color]">
                <div className="relative h-40 overflow-hidden">
                  <img src={cat.image} alt={cat.title} className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" onError={(e) => { e.target.style.display = "none"; }} />
                  <div className="absolute inset-0 bg-gradient-to-t from-card via-card/50 to-transparent" />
                  <span className="absolute left-5 bottom-4 grid place-items-center h-12 w-12 rounded-full bg-primary text-primary-foreground shadow-lg"><Icon strokeWidth={1.5} size={22} /></span>
                </div>
                <div className="p-6">
                  <span className="text-xs uppercase tracking-[0.2em] text-primary">{cat.count}</span>
                  <h2 className="font-serif text-2xl mt-2 mb-3">{cat.title}</h2>
                  <p className="text-muted-foreground text-sm leading-relaxed mb-4">{cat.description}</p>
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-primary">Explore <ArrowRight size={15} strokeWidth={1.5} /></span>
                </div>
              </Link>
            </motion.div>
          );
        })}
      </div>

      <div className="rounded-3xl border border-primary/20 bg-primary/5 p-10 sm:p-14 text-center mt-20">
        <h2 className="font-serif text-3xl tracking-tight mb-3">Not sure where to start?</h2>
        <p className="text-muted-foreground max-w-lg mx-auto mb-6">Take a free voice scan. Your Physical Health Mapping is complimentary — no card required.</p>
        <Link to="/scan"><Button size="lg" className="rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold h-12 px-8">Start free scan</Button></Link>
      </div>
    </div>
  );
}