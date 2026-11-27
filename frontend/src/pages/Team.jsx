import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { ArrowRight, Linkedin } from "lucide-react";

const fade = { initial: { opacity: 0, y: 20 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true } };

const disciplines = [
  { title: "Clinical Medicine", body: "A medical background provides the foundation for approaching health and wellness systematically." },
  { title: "Voice & Frequency Research", body: "Years of exploration into voice frequencies, frequency mapping and their potential applications." },
  { title: "Artificial Intelligence", body: "Using computational analysis to transform voice recordings into structured frequency information." },
  { title: "Sound & Personalized Frequency Experiences", body: "Exploring personalized sound-frequency approaches based on patterns identified through voice analysis." },
  { title: "Astro & Nakshatra Frequency Systems", body: "Extending the VoiceMatrix framework into traditional planetary and Nakshatra systems for personalized self-exploration." },
];

export default function Team() {
  return (
    <div className="max-w-5xl mx-auto px-5 sm:px-8 py-24">

      {/* Hero */}
      <motion.div {...fade} className="max-w-3xl mb-16">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Meet the Inventor</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">
          Dr. Mahesh Hukmani
        </h1>
        <p className="text-sm uppercase tracking-[0.15em] text-primary">
          Doctor · Inventor · Voice-Frequency Researcher · Founder of JV-Scan
        </p>
      </motion.div>

      {/* Photo + intro */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-12 items-start mb-20">
        <motion.div {...fade} className="lg:col-span-2">
          <div className="relative rounded-2xl overflow-hidden border border-border bg-gradient-to-br from-primary/30 via-card to-background aspect-[3/2]">
            <div className="absolute inset-0 grid place-items-center">
              <span className="font-serif text-8xl text-primary/40">MH</span>
            </div>
            <img
              src="/founder.png"
              alt="Dr. Mahesh Hukmani"
              className="absolute inset-0 w-full h-full object-cover object-center"
              onError={(e) => { e.target.style.display = "none"; }}
            />
          </div>
        </motion.div>

        <motion.div {...fade} className="lg:col-span-3">
          <p className="text-muted-foreground leading-relaxed text-lg mb-6">
            Dr. Mahesh Hukmani is a medical professional, inventor and researcher whose work explores the intersection of <strong className="text-foreground">human voice, frequency analysis, preventive wellness and artificial intelligence</strong>.
          </p>
          <p className="text-muted-foreground leading-relaxed mb-6">
            His work on voice analysis led to the development of <strong className="text-foreground">JV-Scan</strong>, a voice-frequency analysis system designed to extract and interpret frequency patterns from a short voice recording.
          </p>
          <p className="text-muted-foreground leading-relaxed">
            In 2021, an Indian patent application titled <em className="text-foreground">"Voice Analysis – A Preventive Health Care Diagnostic Tool"</em> was published naming <strong className="text-foreground">Mahesh Hukmani as the inventor</strong>. The disclosed system describes extracting frequencies from voice signals and using them within a health-analysis framework.
          </p>
        </motion.div>
      </div>

      {/* From Medicine to Voice Intelligence */}
      <motion.div {...fade} className="mb-20">
        <h2 className="font-serif text-3xl tracking-tight mb-6">From Medicine to Voice Intelligence</h2>
        <p className="font-serif text-xl sm:text-2xl text-primary leading-snug mb-6">
          Medicine → Voice Analysis → Frequency Mapping → AI → Personalized Wellness
        </p>
        <p className="text-muted-foreground leading-relaxed mb-4 max-w-3xl">
          His research has explored how characteristics within the human voice may be analyzed computationally and organized into structured insights. His published work has also examined voice analysis in relation to conventional diagnostic approaches.
        </p>
        <p className="text-muted-foreground leading-relaxed max-w-3xl">
          This work eventually evolved beyond a single application into a broader exploration of <strong className="text-foreground">Body Frequency Mapping, emotional and mental frequency patterns, personalized sound experiences, and voice-based intelligence</strong>.
        </p>
      </motion.div>

      {/* The Idea Behind VoiceMatrix */}
      <motion.div {...fade} className="mb-20">
        <h2 className="font-serif text-3xl tracking-tight mb-6">The Idea Behind VoiceMatrix</h2>
        <p className="text-muted-foreground leading-relaxed mb-6 max-w-3xl">
          VoiceMatrix represents the next evolution of this work. Instead of viewing the voice simply as sound, the VoiceMatrix framework treats it as a source of measurable frequency information that can be explored across multiple dimensions.
        </p>
        <p className="font-serif text-2xl text-primary mb-6">
          One voice. Multiple dimensions of insight.
        </p>
        <p className="text-muted-foreground leading-relaxed max-w-3xl">
          A simple voice recording becomes the starting point for exploring patterns across the <strong className="text-foreground">physical, emotional, mental and Astro-frequency dimensions</strong> within the VoiceMatrix framework.
        </p>
      </motion.div>

      {/* Building at the Intersection */}
      <motion.div {...fade} className="mb-20">
        <h2 className="font-serif text-3xl tracking-tight mb-4">Building at the Intersection of Science, Technology & Tradition</h2>
        <p className="text-muted-foreground mb-10 max-w-3xl">
          Dr. Hukmani's work spans an unusual combination of disciplines.
        </p>

        <div className="divide-y divide-border border-y border-border">
          {disciplines.map((d, i) => (
            <motion.div
              key={d.title}
              {...fade}
              transition={{ duration: 0.4, delay: i * 0.06 }}
              className="py-6 grid grid-cols-1 md:grid-cols-12 gap-3 md:gap-8"
            >
              <h3 className="md:col-span-4 font-serif text-lg text-foreground">{d.title}</h3>
              <p className="md:col-span-8 text-muted-foreground text-sm leading-relaxed">{d.body}</p>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* One Inventor */}
      <motion.div {...fade} className="mb-20 max-w-3xl">
        <h2 className="font-serif text-3xl tracking-tight mb-6">One Inventor. One Continuing Journey.</h2>
        <p className="text-muted-foreground leading-relaxed mb-4">
          What began as an exploration of the information contained within the human voice has developed into a growing ecosystem of <strong className="text-foreground">voice analysis, frequency mapping and personalized voice intelligence</strong>.
        </p>
        <p className="text-muted-foreground leading-relaxed">
          VoiceMatrix brings that work together in one platform.
        </p>
      </motion.div>

      {/* CTA */}
      <motion.div {...fade} className="rounded-3xl border border-primary/20 bg-primary/5 p-10 sm:p-14 text-center mb-12">
        <h2 className="font-serif text-3xl tracking-tight mb-3">
          30 seconds of voice.
        </h2>
        <p className="font-serif text-2xl text-primary mb-8">
          A multidimensional frequency map.
        </p>
        <Link to="/scan">
          <Button size="lg" className="rounded-full bg-primary text-primary-foreground hover:bg-primary/85 font-semibold h-12 px-8">
            Start free scan <ArrowRight size={16} strokeWidth={1.5} />
          </Button>
        </Link>
      </motion.div>

      {/* LinkedIn */}
      <motion.div {...fade} className="text-center">
        <a
          href="https://in.linkedin.com/in/dr-mahesh-hukmani-101a85167"
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary transition-colors"
        >
          <Linkedin size={15} strokeWidth={1.5} />
          View Dr. Mahesh Hukmani on LinkedIn
        </a>
      </motion.div>

    </div>
  );
}