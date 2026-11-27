import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { ArrowLeft, Download } from "lucide-react";

const fade = { initial: { opacity: 0, y: 20 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true } };

const downloads = [
  { title: "Planet Frequency Sounds", image: "/products/download-planet-sounds.jpg" },
  { title: "Nakshatra Frequency Sounds", image: "/products/download-nakshatra-sounds.jpg" },
  { title: "Nakshatra Note Music", image: "/products/download-note-music.jpg" },
  { title: "Nakshatra Bija Mantra", image: "/products/download-bija.jpg" },
  { title: "Nakshatra Deity Mantras", image: "/products/download-deity.jpg" },
  { title: "Planets Rudraksha Therapy", image: "/products/download-rudraksha.jpg" },
  { title: "Aroma Oils", image: "/products/download-aroma.jpg" },
  { title: "Bach Flower Remedies", image: "/products/download-bach.jpg" },
  { title: "Crystal Healing", image: "/products/download-crystal.jpg" },
  { title: "Color Therapy", image: "/products/download-color.jpg" },
];

export default function ProductsDownloads() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <Link to="/products" className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary mb-8">
        <ArrowLeft size={16} strokeWidth={1.5} /> Back to Products
      </Link>

      <motion.div {...fade} className="max-w-2xl mb-16">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground inline-flex items-center gap-2"><Download size={13} strokeWidth={1.5} /> Digital Downloads</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">Frequency tools & remedies.</h1>
        <p className="text-muted-foreground leading-relaxed">Sound, mantra, aroma and crystal protocols. Available as digital downloads — coming soon.</p>
      </motion.div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-5">
        {downloads.map((d, i) => (
          <motion.div key={d.title} {...fade} transition={{ duration: 0.5, delay: i * 0.05 }}
            className="rounded-2xl border border-border bg-card overflow-hidden flex flex-col">
            <div className="relative h-40 overflow-hidden bg-secondary">
              <img src={d.image} alt={d.title} className="absolute inset-0 w-full h-full object-cover" onError={(e) => { e.target.style.display = "none"; }} />
              <span className="absolute top-3 left-3 text-[10px] uppercase tracking-[0.2em] bg-background/80 backdrop-blur px-3 py-1 rounded-full text-primary">Coming soon</span>
            </div>
            <div className="p-5 flex flex-col flex-1">
              <h3 className="font-serif text-base mb-3">{d.title}</h3>
              <Button disabled className="w-full rounded-full bg-secondary text-muted-foreground font-semibold mt-auto cursor-not-allowed">Notify me</Button>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}