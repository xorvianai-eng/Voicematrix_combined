import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import {
  Mic, Waves, FileText, ArrowRight, Activity, HeartPulse, Droplets,
  Sparkles, Orbit, Coins, Briefcase, Heart, ShieldCheck,
  Brain, Target, Radio, Zap, CheckCircle2, Wind, TrendingUp, Quote
} from "lucide-react";

const MEDIA = {
  hero: "/banner.png",
  whyVoice: "/hero.png",
  mindBody: "/mind_body.png",
  astro: "/astro_frequency.jpg",
  howItWorks: "/how_it_works.png",
  whyCards: [
    "/card_1.png",
    "/card_2.png",
    "/card_3.png",
  ],
  testimonials: [
    "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=200&q=80",
    "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=200&q=80",
    "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=200&q=80",
    "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=200&q=80",
  ],
  closing: "https://images.unsplash.com/photo-1516585427167-9f4af9627e6c?w=1600&q=80",
};

const fade = { initial: { opacity: 0, y: 24 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true }, transition: { duration: 0.6 } };

const healthReports = [
  { icon: Activity, title: "Physical Health Mapping", tag: "Free", text: "Body-system frequencies across octave 5." },
  { icon: HeartPulse, title: "Emotional Frequency", tag: "Member", text: "Emotional resonance across octave 4." },
  { icon: Droplets, title: "Blood Biomarkers", tag: "Member", text: "Biomarker indicators across octave 6." },
];

const astroReports = [
  { icon: Orbit, title: "Planetary", text: "Nine-planet vitality & karmic blueprint." },
  { icon: Coins, title: "Money Nakshatra", text: "Your wealth & abundance frequencies." },
  { icon: Briefcase, title: "Career Nakshatra", text: "Your professional destiny map." },
  { icon: Heart, title: "Relationship Nakshatra", text: "Love, connection & harmony frequencies." },
];

const steps = [
  { icon: Mic, title: "Record 30 seconds", text: "Hold a steady vowel tone. Our recorder tracks your voice in real time." },
  { icon: Waves, title: "Frequency analysis", text: "We map the notes your voice hits across octaves 4, 5 and 6." },
  { icon: FileText, title: "Read your report", text: "A clear, deterministic wellness map with text, PDF and audio narration." },
];

const testimonials = [
  { quote: "Replace this with a real quote from a real user.", name: "User Name", role: "Location or Title", image: MEDIA.testimonials[0] },
  { quote: "Replace this with a real quote from a real user.", name: "User Name", role: "Location or Title", image: MEDIA.testimonials[1] },
  { quote: "Replace this with a real quote from a real user.", name: "User Name", role: "Location or Title", image: MEDIA.testimonials[2] },
  { quote: "Replace this with a real quote from a real user.", name: "User Name", role: "Location or Title", image: MEDIA.testimonials[3] },
];

const faqs = [
  { q: "Is this a medical diagnosis?", a: "No. Every report is a wellness risk indicator, not a diagnosis. Always confirm findings with your physician." },
  { q: "Do I need any equipment?", a: "Just your phone or computer microphone. No wearables, no lab work, no blood sample." },
  { q: "How long does it take?", a: "The scan is 30 seconds. Analysis and report generation are instant." },
  { q: "What if my recording is noisy?", a: "The recorder will ask you to re-record. A quiet room and steady vowel tone give the best results." },
  { q: "Do I need birth data for astro reports?", a: "No. Your astro reports are voice-derived, not birth-chart derived. Same voice scan produces all reports." },
  { q: "How accurate is it?", a: "The analysis is deterministic — same voice, same result. It identifies where your frequencies are strong, weak or missing." },
];

const plans = [
  { name: "Free Scan", price: "₹0", period: "one-time", features: ["One voice scan", "Physical Health Mapping", "Text · PDF · audio"], cta: "Start free", to: "/scan", highlight: false },
  { name: "30 Days", price: "₹5,555", period: "30 days", features: ["All health reports", "11-day scan cycle", "Sound prescription"], cta: "Choose plan", to: "/products", highlight: false },
  { name: "60 Days", price: "₹9,999", period: "60 days", features: ["Everything in 30 days", "Inner Genie meditations", "Extended prescriptions"], cta: "Choose plan", to: "/products", highlight: true },
  { name: "90 Days", price: "₹12,999", period: "90 days", features: ["Everything in 60 days", "20-min prescriptions", "Priority support"], cta: "Choose plan", to: "/products", highlight: false },
];

const astroPlans = [
  { icon: Orbit, title: "Planetary", desc: "Full Astro-Planet frequency analysis — nine-planet vitality & karmic blueprint.", price: "₹1,599", regular: "₹3,100", href: "https://rzp.io/l/astrofreqpackage" },
  { icon: Coins, title: "Money Nakshatra", desc: "Targeted wealth, abundance and financial-flow frequency analysis.", price: "₹2,499", regular: "₹5,001", href: "https://rzp.io/l/moneynakshatra" },
  { icon: Briefcase, title: "Career Nakshatra", desc: "Professional growth, direction and career frequency analysis.", price: "₹2,099", regular: "₹4,100", href: "https://rzp.io/l/voicecareer" },
  { icon: Heart, title: "Relationship Nakshatra", desc: "Love, connection & harmony frequencies for partnerships.", price: "₹2,499", regular: "₹5,001", href: "https://rzp.io/rzp/relnakshatra" },
];

export default function Home() {
  return (
    <div>

      {/* HERO */}
      <section className="relative overflow-hidden border-b border-border min-h-[600px] flex items-center">
        <img src={MEDIA.hero} alt="" className="absolute inset-0 w-full h-full object-cover" />
        <div className="absolute inset-0 bg-gradient-to-r from-background via-background/90 to-background/60" />
        <div className="relative z-10 max-w-7xl mx-auto px-5 sm:px-8 py-24 md:py-32 w-full">
          <div className="max-w-3xl">
            <span className="inline-block text-xs uppercase tracking-[0.25em] text-primary mb-6">VoiceMatrix AI · Voice-frequency wellness</span>
            <h1 className="font-serif text-4xl sm:text-5xl lg:text-6xl tracking-tight leading-[1.05] mb-6">Your voice is a map of <span className="text-primary">your wellbeing.</span></h1>
            <p className="text-lg text-secondary-foreground/90 max-w-xl mb-10 leading-relaxed">Thirty seconds of sound reveal the frequencies your body resonates with. VoiceMatrix AI turns them into clear wellness insights — risk indicators to observe, never a diagnosis.</p>
            <div className="flex flex-wrap gap-3">
              <Link to="/scan"><Button size="lg" className="rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold h-12 px-7">Take your free scan <ArrowRight size={18} strokeWidth={1.5} /></Button></Link>
              <Link to="/products"><Button size="lg" variant="outline" className="rounded-full border-border h-12 px-7">Explore products</Button></Link>
            </div>
            <p className="text-xs text-muted-foreground mt-6">No card required. No account needed. Just 30 seconds.</p>
          </div>
        </div>
      </section>

      {/* WHY VOICE ANALYSIS */}
      <section className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
        <motion.div {...fade} className="max-w-3xl mb-16">
          <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Understanding VoiceMatrix</span>
          <h2 className="font-serif text-3xl sm:text-4xl lg:text-5xl tracking-tight mt-3 mb-6">Why Voice Analysis?</h2>
          <p className="text-lg text-secondary-foreground leading-relaxed mb-5">Your voice is more than sound. It is a unique expression of your body, mind and inner patterns.</p>
          <p className="text-muted-foreground leading-relaxed">Every voice carries measurable characteristics — frequency, intensity, rhythm, harmonics and variations. VoiceMatrix AI explores these patterns through Body Frequency Mapping, creating a personalized view of how different frequency patterns may relate to physical, emotional, mental and astrological dimensions.</p>
        </motion.div>

        <div className="grid lg:grid-cols-2 gap-16 items-start mb-24">
          <motion.div {...fade}>
            <h3 className="font-serif text-2xl sm:text-3xl tracking-tight mb-5">From Voice to Insight</h3>
            <p className="text-muted-foreground leading-relaxed mb-4">VoiceMatrix analyzes your voice to identify frequency patterns across different layers of your experience.</p>
            <p className="text-muted-foreground leading-relaxed mb-8">It looks for frequencies that appear <span className="text-foreground font-medium">Normal, Weak, Missing or Hyperactive</span>, helping create a map of where your system appears balanced, under-expressed or over-expressed within the VoiceMatrix framework.</p>
            <p className="text-foreground font-medium mb-5">This becomes the foundation for understanding:</p>
            <div className="space-y-5">
              {[
                { icon: Activity, title: "Physical Health Mapping", text: "Explores frequency patterns associated with the body's physical dimension." },
                { icon: HeartPulse, title: "Emotional Health Mapping", text: "Explores patterns associated with emotional balance, reactivity and expression." },
                { icon: Brain, title: "Mental Health Mapping", text: "Explores patterns associated with thought, stress-response and mental tendencies." },
                { icon: Target, title: "Root-Cause Analysis", text: "Looks beyond individual observations to identify underlying frequency patterns and relationships within the VoiceMatrix model." },
              ].map((item, i) => (
                <motion.div key={item.title} {...fade} transition={{ duration: 0.4, delay: i * 0.08 }} className="flex items-start gap-4">
                  <span className="grid place-items-center h-11 w-11 rounded-lg bg-primary/15 text-primary shrink-0"><item.icon strokeWidth={1.5} size={19} /></span>
                  <div>
                    <h4 className="font-medium mb-1">{item.title}</h4>
                    <p className="text-sm text-muted-foreground leading-relaxed">{item.text}</p>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
          <motion.div {...fade} transition={{ duration: 0.6, delay: 0.15 }} className="lg:sticky lg:top-24">
            <img src={MEDIA.whyVoice} alt="Voice frequency analysis" className="rounded-full border-2 border-primary/30 w-full max-w-xs mx-auto object-cover aspect-square" style={{objectPosition: "center"}} />
          </motion.div>
        </div>

        <div className="grid lg:grid-cols-2 gap-16 items-center mb-24">
          <motion.div {...fade} className="order-2 lg:order-1">
            <img src={MEDIA.mindBody} alt="Mind body connection" className="rounded-full border-2 border-primary/30 w-full max-w-xs mx-auto object-cover aspect-square" style={{objectPosition: "center"}} />
          </motion.div>
          <motion.div {...fade} transition={{ duration: 0.6, delay: 0.1 }} className="order-1 lg:order-2">
            <h3 className="font-serif text-2xl sm:text-3xl tracking-tight mb-5">The Mind–Body Connection</h3>
            <p className="text-muted-foreground leading-relaxed mb-4">The body and mind do not function as isolated systems. Emotional experiences can influence physical responses, while physical states can influence mood, attention and mental patterns.</p>
            <p className="text-muted-foreground leading-relaxed">VoiceMatrix uses <span className="text-foreground font-medium">Mind Dominance</span> to explore which frequency patterns appear more prominent in your voice — providing another dimension to the overall frequency map.</p>
          </motion.div>
        </div>

        <div className="grid lg:grid-cols-2 gap-16 items-center mb-16">
          <motion.div {...fade}>
            <h3 className="font-serif text-2xl sm:text-3xl tracking-tight mb-5">Beyond Health — Your Astro Frequency Map</h3>
            <p className="text-muted-foreground leading-relaxed mb-4">VoiceMatrix also extends voice analysis into the Astro and Nakshatra dimension.</p>
            <p className="text-muted-foreground leading-relaxed mb-8">Your birth-related astrological framework can be correlated with frequency patterns identified through voice analysis, creating personalized insights around your Nakshatra, planetary influences, frequency compatibility and energetic tendencies.</p>
            <p className="text-foreground font-medium mb-5">The result is a unified approach:</p>
            <div className="flex flex-wrap items-center gap-2 text-sm">
              {["Voice", "Frequency", "Body", "Emotions", "Mind", "Root Patterns", "Astro"].map((step, i, arr) => (
                <span key={step} className="flex items-center gap-2">
                  <span className="px-3 py-1.5 rounded-full border border-primary/30 bg-primary/10 text-primary font-medium">{step}</span>
                  {i < arr.length - 1 && <ArrowRight size={14} className="text-muted-foreground" strokeWidth={1.5} />}
                </span>
              ))}
            </div>
          </motion.div>
          <motion.div {...fade} transition={{ duration: 0.6, delay: 0.1 }}>
            <img src={MEDIA.astro} alt="Astro frequency map" className="rounded-full border-2 border-primary/30 w-full max-w-[320px] mx-auto object-cover aspect-square" style={{objectPosition: "center"}} />
          </motion.div>
        </div>

        <motion.div {...fade} className="rounded-3xl border border-primary/20 bg-primary/5 p-10 sm:p-14 text-center max-w-3xl mx-auto">
          <p className="font-serif text-2xl sm:text-3xl tracking-tight text-foreground mb-4">Your Voice. Your Frequency Map. Your Personal Intelligence.</p>
          <p className="text-muted-foreground leading-relaxed">In just 30 seconds of your voice, VoiceMatrix creates the starting point for a deeper exploration of your unique frequency patterns — helping you understand yourself from multiple dimensions rather than through a single parameter.</p>
        </motion.div>
      </section>

      {/* THE REPORTS */}
      <section className="border-y border-border bg-muted/30">
        <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
          <motion.div {...fade} className="max-w-3xl mb-14">
            <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">What you get</span>
            <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mt-3">One voice, multiple reports.</h2>
            <p className="text-muted-foreground mt-4 leading-relaxed">A single 30-second recording unlocks three health reports and four astro reports — rendered live as charts, bars and diagrams with downloadable PDFs.</p>
          </motion.div>
          <div className="grid lg:grid-cols-2 gap-6">
            <motion.div {...fade} className="rounded-2xl border border-border bg-card p-7">
              <div className="flex items-center justify-between mb-5">
                <h3 className="font-serif text-2xl">3 Health Reports</h3>
                <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Wellness</span>
              </div>
              <div className="space-y-3">
                {healthReports.map((r) => (
                  <Link to={r.tag === "Free" ? "/scan" : "/products"} key={r.title} className="flex items-start gap-3.5 rounded-xl border border-border bg-background/40 p-4 hover:border-primary/40 transition-colors">
                    <span className="grid place-items-center h-10 w-10 rounded-lg bg-secondary text-primary shrink-0"><r.icon strokeWidth={1.5} size={19} /></span>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <h4 className="font-medium text-sm">{r.title}</h4>
                        <span className={`text-[10px] px-2 py-0.5 rounded-full ${r.tag === "Free" ? "bg-primary/15 text-primary" : "bg-secondary text-muted-foreground border border-border"}`}>{r.tag}</span>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">{r.text}</p>
                    </div>
                  </Link>
                ))}
              </div>
            </motion.div>
            <motion.div {...fade} transition={{ duration: 0.6, delay: 0.1 }} className="rounded-2xl border border-primary/25 bg-gradient-to-br from-primary/10 to-card/80 p-7">
              <div className="flex items-center justify-between mb-5">
                <h3 className="font-serif text-2xl">4 Astro Reports</h3>
                <span className="inline-flex items-center gap-1.5 text-xs uppercase tracking-[0.2em] text-primary"><Sparkles size={13} strokeWidth={1.5} /> Nakshatra Mitra</span>
              </div>
              <div className="grid sm:grid-cols-2 gap-3">
                {astroReports.map((r) => (
                  <Link to="/products" key={r.title} className="block rounded-xl border border-border bg-background/40 p-4 hover:border-primary/40 transition-colors">
                    <span className="grid place-items-center h-10 w-10 rounded-lg bg-primary/15 text-primary mb-3"><r.icon strokeWidth={1.5} size={19} /></span>
                    <h4 className="font-medium text-sm">{r.title}</h4>
                    <p className="text-xs text-muted-foreground mt-1">{r.text}</p>
                  </Link>
                ))}
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
        <div className="grid lg:grid-cols-2 gap-16 items-center">
          <motion.div {...fade}>
            <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">How it works</span>
            <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mt-3 mb-10">Three steps to your frequency map.</h2>
            <div className="space-y-6">
              {steps.map((s, i) => (
                <motion.div key={s.title} {...fade} transition={{ duration: 0.5, delay: i * 0.1 }} className="flex items-start gap-5">
                  <span className="grid place-items-center h-12 w-12 rounded-full bg-primary/15 text-primary shrink-0 font-serif text-lg">{i + 1}</span>
                  <div>
                    <h3 className="font-serif text-xl mb-1">{s.title}</h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">{s.text}</p>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
          <motion.div {...fade} transition={{ duration: 0.6, delay: 0.1 }}>
            <img src={MEDIA.howItWorks} alt="How it works" className="rounded-full border-2 border-primary/30 w-full max-w-xs mx-auto object-cover aspect-square" style={{objectPosition: "center"}} />
          </motion.div>
        </div>
      </section>

      {/* WHY THE VOICE */}
      <section className="border-y border-border bg-muted/30">
        <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
          <motion.div {...fade} className="max-w-2xl mb-16">
            <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Why the voice</span>
            <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mt-3">The signal you already carry.</h2>
          </motion.div>
          <div className="grid md:grid-cols-3 gap-6">
            {[
              { icon: Wind, title: "Always Available", body: "Your voice is with you everywhere. No equipment, no appointment, no waiting room." },
              { icon: TrendingUp, title: "Reflects Change", body: "Vocal frequencies shift with stress, sleep, hydration, mood and season. Repeat scans show change over time." },
              { icon: ShieldCheck, title: "Non-Invasive", body: "Nothing to swallow, no needles, no radiation. The analysis runs on sound alone." },
            ].map((card, i) => (
              <motion.div key={card.title} {...fade} transition={{ duration: 0.5, delay: i * 0.1 }} className="rounded-2xl border border-border bg-card overflow-hidden">
                <img src={MEDIA.whyCards[i]} alt={card.title} className="w-full h-48 object-cover" />
                <div className="p-8">
                  <span className="grid place-items-center h-12 w-12 rounded-full bg-primary/15 text-primary mb-6"><card.icon strokeWidth={1.5} /></span>
                  <h3 className="font-serif text-xl mb-2">{card.title}</h3>
                  <p className="text-muted-foreground text-sm leading-relaxed">{card.body}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* TESTIMONIALS */}
      <section className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
        <motion.div {...fade} className="max-w-2xl mb-16">
          <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">What people say</span>
          <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mt-3">Real experiences, real frequencies.</h2>
        </motion.div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {testimonials.map((t, i) => (
            <motion.div key={i} {...fade} transition={{ duration: 0.5, delay: i * 0.08 }} className="rounded-2xl border border-border bg-card p-6 flex flex-col">
              <Quote size={24} className="text-primary/40 mb-4" strokeWidth={1.5} />
              <p className="text-sm text-secondary-foreground leading-relaxed flex-1 mb-6">{t.quote}</p>
              <div className="flex items-center gap-3 pt-5 border-t border-border">
                <img src={t.image} alt={t.name} className="h-11 w-11 rounded-full object-cover" />
                <div>
                  <p className="font-medium text-sm">{t.name}</p>
                  <p className="text-xs text-muted-foreground">{t.role}</p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section className="border-y border-border bg-muted/30">
        <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
          <motion.div {...fade} className="max-w-2xl mb-14">
            <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Common questions</span>
            <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mt-3">Things people ask before their first scan.</h2>
          </motion.div>
          <div className="grid md:grid-cols-2 gap-x-12 gap-y-8 max-w-5xl">
            {faqs.map((f, i) => (
              <motion.div key={f.q} {...fade} transition={{ duration: 0.4, delay: i * 0.05 }}>
                <h3 className="font-medium mb-2">{f.q}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">{f.a}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* HEALTH MEMBERSHIPS */}
      <section className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
        <motion.div {...fade} className="max-w-2xl mb-14">
          <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Health Memberships</span>
          <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mt-3">Start free. Go deeper when you're ready.</h2>
        </motion.div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
          {plans.map((p) => (
            <div key={p.name} className={`rounded-2xl p-7 flex flex-col ${p.highlight ? "border-2 border-primary bg-primary/5" : "border border-border bg-card"}`}>
              {p.highlight && <span className="text-[10px] uppercase tracking-[0.2em] text-primary mb-2">Most popular</span>}
              <h3 className="font-serif text-xl">{p.name}</h3>
              <div className="my-4"><span className="font-serif text-3xl">{p.price}</span> <span className="text-muted-foreground text-sm">/ {p.period}</span></div>
              <ul className="space-y-2 text-sm text-muted-foreground flex-1 mb-6">
                {p.features.map((f) => <li key={f} className="flex items-center gap-2"><Sparkles size={13} className="text-primary shrink-0" strokeWidth={1.5} /> {f}</li>)}
              </ul>
              <Link to={p.to}><Button className={`w-full rounded-full font-semibold ${p.highlight ? "bg-primary text-primary-foreground hover:bg-primary/85" : "bg-secondary text-secondary-foreground hover:bg-secondary/70"}`}>{p.cta}</Button></Link>
            </div>
          ))}
        </div>
      </section>

      {/* ASTRO REPORTS */}
      <section className="border-y border-border bg-muted/30">
        <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
          <motion.div {...fade} className="max-w-2xl mb-16">
            <span className="inline-flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-primary"><Sparkles size={13} strokeWidth={1.5} /> Nakshatra Mitra · Astro Reports</span>
            <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mt-3">Buy astro reports individually.</h2>
          </motion.div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-5 mb-10">
            {astroPlans.map((r, i) => (
              <motion.div key={r.title} {...fade} transition={{ duration: 0.5, delay: i * 0.08 }} className="rounded-2xl border border-border bg-card p-7 flex flex-col">
                <span className="grid place-items-center h-12 w-12 rounded-full bg-primary/15 text-primary mb-6"><r.icon strokeWidth={1.5} /></span>
                <h3 className="font-serif text-xl mb-2">{r.title}</h3>
                <p className="text-muted-foreground text-sm leading-relaxed flex-1 mb-6">{r.desc}</p>
                <div className="mb-5">
                  <span className="font-serif text-3xl">{r.price}</span>
                  <span className="text-muted-foreground text-sm line-through ml-2">{r.regular}</span>
                </div>
                <a href={r.href} target="_blank" rel="noopener noreferrer">
                  <Button className="w-full rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">Buy report <ArrowRight size={16} strokeWidth={1.5} /></Button>
                </a>
              </motion.div>
            ))}
          </div>
          <motion.div {...fade} className="text-center">
            <Link to="/products">
              <Button variant="outline" className="rounded-full border-border">View all astro & health products <ArrowRight size={16} strokeWidth={1.5} /></Button>
            </Link>
          </motion.div>
        </div>
      </section>

      {/* CLOSING CTA */}
      <section className="relative overflow-hidden">
        <img src={MEDIA.closing} alt="" className="absolute inset-0 w-full h-full object-cover" />
        <div className="absolute inset-0 bg-background/85" />
        <div className="relative z-10 max-w-3xl mx-auto px-5 sm:px-8 py-24 text-center">
          <h2 className="font-serif text-3xl sm:text-4xl tracking-tight mb-4">Hear what your voice has to say.</h2>
          <p className="text-muted-foreground max-w-lg mx-auto mb-8">Your first scan and Physical Health Mapping are free. No card required.</p>
          <Link to="/scan"><Button size="lg" className="rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold h-12 px-8">Start your free scan</Button></Link>
        </div>
      </section>

    </div>
  );
}