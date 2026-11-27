import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { ArrowLeft, ArrowRight, Check } from "lucide-react";

const fade = { initial: { opacity: 0, y: 20 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true } };

const healthProducts = [
  {
    title: "Free Scan",
    slug: "free-scan",
    image: "/products/health-free.jpg",
    price: "₹0",
    description: "One voice scan · Physical Health Mapping · Text, PDF, audio",
    cta: "Start free",
    href: "/scan",
    external: false,
  },
  {
    title: "30 Days",
    slug: "health-30",
    image: "/products/health-30.jpg",
    price: "₹5,555",
    description: "All health reports · 11-day scan cycle · Sound prescription",
    cta: "Subscribe",
    href: "/products/health-memberships",
    external: false,
  },
  {
    title: "60 Days",
    slug: "health-60",
    image: "/products/health-60.jpg",
    price: "₹9,999",
    description: "Everything in 30 days · Inner Genie meditations · Extended prescriptions",
    cta: "Subscribe",
    href: "/products/health-memberships",
    external: false,
    popular: true,
  },
  {
    title: "90 Days",
    slug: "health-90",
    image: "/products/health-90.jpg",
    price: "₹12,999",
    description: "Everything in 60 days · 20-min prescriptions · Priority support",
    cta: "Subscribe",
    href: "/products/health-memberships",
    external: false,
  },
];

export default function ProductsHealth() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <Link to="/products" className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary mb-8">
        <ArrowLeft size={16} strokeWidth={1.5} /> Back to Products
      </Link>

      <motion.div {...fade} className="max-w-2xl mb-16">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Health & Wellness</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">Start free. Go deeper when you're ready.</h1>
        <p className="text-muted-foreground leading-relaxed">Your first scan and Physical Health Mapping are free. Memberships unlock the deeper reports and prescriptions.</p>
      </motion.div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {healthProducts.map((p, i) => (
          <motion.div key={p.slug} {...fade} transition={{ duration: 0.5, delay: i * 0.08 }}
            className={`rounded-2xl border overflow-hidden flex flex-col ${p.popular ? "border-2 border-primary bg-primary/5" : "border-border bg-card"}`}>
            <div className="relative h-48 overflow-hidden bg-secondary">
              <img src={p.image} alt={p.title} className="absolute inset-0 w-full h-full object-cover"
                onError={(e) => { e.target.style.display = "none"; }} />
              {p.popular && <span className="absolute top-3 right-3 text-[10px] uppercase tracking-[0.2em] bg-primary text-primary-foreground px-3 py-1 rounded-full">Most popular</span>}
            </div>
            <div className="p-6 flex flex-col flex-1">
              <h3 className="font-serif text-xl mb-2">{p.title}</h3>
              <p className="text-muted-foreground text-sm leading-relaxed flex-1 mb-4">{p.description}</p>
              <p className="font-serif text-3xl mb-4">{p.price}</p>
              {p.external ? (
                <a href={p.href} target="_blank" rel="noopener noreferrer">
                  <Button className="w-full rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">{p.cta} <ArrowRight size={15} strokeWidth={1.5} /></Button>
                </a>
              ) : (
                <Link to={p.href}>
                  <Button className="w-full rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">{p.cta} <ArrowRight size={15} strokeWidth={1.5} /></Button>
                </Link>
              )}
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}