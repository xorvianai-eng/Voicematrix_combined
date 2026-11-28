import { useEffect, useState } from "react";
import api from "@/lib/api";
import { mediaUrl } from "@/lib/media";
import { Loader2, User } from "lucide-react";

export default function Team() {
  const [items, setItems] = useState(null);

  useEffect(() => {
    api.get("/content/team").then((r) => setItems(r.data)).catch(() => setItems([]));
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-24">
      <div className="max-w-2xl mb-16 text-center mx-auto">
        <span className="text-xs uppercase tracking-[0.2em] text-muted-foreground">Our Team</span>
        <h1 className="font-serif text-4xl sm:text-5xl tracking-tight mt-3 mb-4">The minds behind the frequencies.</h1>
        <p className="text-muted-foreground leading-relaxed">A dedicated team of practitioners, researchers, and sound therapists committed to responsible wellness mapping.</p>
      </div>

      {items === null ? (
        <div className="py-20 grid place-items-center"><Loader2 className="animate-spin text-primary" strokeWidth={1.5} /></div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
          {items.map((m, i) => (
            <div key={m.id} className="rounded-2xl border border-border bg-card p-8 flex flex-col items-center text-center">
              {m.image_url ? (
                <img src={mediaUrl(m.image_url)} alt={m.name} className="h-20 w-20 rounded-full object-cover mb-6" />
              ) : (
                <span className="grid place-items-center h-20 w-20 rounded-full bg-primary/10 text-primary mb-6"><User className="h-10 w-10" strokeWidth={1.5} /></span>
              )}
              <h3 className="font-serif text-xl font-semibold mb-1">{m.name}</h3>
              <p className="text-sm text-primary font-medium mb-4">{m.role}</p>
              <p className="text-sm text-muted-foreground leading-relaxed">{m.bio}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
