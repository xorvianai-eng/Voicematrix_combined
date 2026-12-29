import { useId } from "react";

const GOLD = "#d8b74f";
const PALE_GOLD = "#f1dda0";
const DEEP_GREEN = "#101610";
const MID_GREEN = "#243027";

function wavePath(phase, amplitude) {
  return Array.from({ length: 81 }, (_, index) => {
    const x = index * 8;
    const envelope = 0.35 + 0.65 * Math.sin((index / 80) * Math.PI);
    const y = 177 + Math.sin(index * 0.47 + phase) * amplitude * envelope;
    return `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
}

function TrackMotif({ track, tierIndex, orbId }) {
  const commonOrbits = (
    <>
      {[42, 65, 91].map((radius, index) => (
        <ellipse
          key={radius}
          cx="486"
          cy="101"
          rx={radius + tierIndex * 6}
          ry={Math.max(25, radius * 0.42)}
          fill="none"
          stroke={GOLD}
          strokeOpacity={0.22 + index * 0.09}
          strokeWidth={index === 2 ? 1.1 : 0.75}
          transform={`rotate(${-24 + index * 24} 486 101)`}
        />
      ))}
      <circle cx="486" cy="101" r={24 + tierIndex * 4} fill={`url(#${orbId})`} stroke={PALE_GOLD} strokeOpacity="0.65" />
      <circle cx="478" cy="93" r="5" fill={PALE_GOLD} fillOpacity="0.52" />
    </>
  );

  if (track === "nakshatra") {
    const points = [[399, 58], [427, 83], [453, 44], [493, 64], [531, 38], [559, 74], [581, 46]];
    return (
      <g>
        <polyline points={points.map((point) => point.join(",")).join(" ")} fill="none" stroke={GOLD} strokeOpacity="0.45" strokeWidth="0.8" />
        {points.map(([x, y], index) => <circle key={index} cx={x} cy={y} r={index % 3 === 0 ? 3.2 : 2} fill={PALE_GOLD} fillOpacity="0.85" />)}
        {commonOrbits}
      </g>
    );
  }

  if (track === "wealth") {
    return (
      <g>
        {[38, 58, 49, 77, 96].map((height, index) => (
          <rect key={index} x={391 + index * 19} y={142 - height} width="7" height={height} rx="3.5" fill={GOLD} fillOpacity={0.16 + index * 0.08} />
        ))}
        {commonOrbits}
        <path d="M390 145 C433 130 447 135 475 109 C503 83 535 78 575 44" fill="none" stroke={PALE_GOLD} strokeOpacity="0.7" strokeWidth="1.2" />
      </g>
    );
  }

  if (track === "career") {
    return (
      <g>
        {commonOrbits}
        <path d="M394 139 L432 113 L458 124 L501 83 L532 93 L579 43" fill="none" stroke={PALE_GOLD} strokeOpacity="0.78" strokeWidth="1.4" />
        <path d="M558 43 H579 V64" fill="none" stroke={PALE_GOLD} strokeOpacity="0.78" strokeWidth="1.4" />
        {[394, 432, 458, 501, 532, 579].map((x, index) => <circle key={x} cx={x} cy={[139, 113, 124, 83, 93, 43][index]} r="2.5" fill={GOLD} />)}
      </g>
    );
  }

  if (track === "relationship") {
    return (
      <g>
        <circle cx="458" cy="101" r={52 + tierIndex * 3} fill="none" stroke={GOLD} strokeOpacity="0.5" strokeWidth="1" />
        <circle cx="514" cy="101" r={52 + tierIndex * 3} fill="none" stroke={PALE_GOLD} strokeOpacity="0.5" strokeWidth="1" />
        {commonOrbits}
        <circle cx="458" cy="101" r="3" fill={PALE_GOLD} />
        <circle cx="514" cy="101" r="3" fill={PALE_GOLD} />
      </g>
    );
  }

  return (
    <g>
      {commonOrbits}
      {Array.from({ length: 9 }, (_, index) => {
        const angle = (index / 9) * Math.PI * 2 - Math.PI / 2;
        const radius = 70 + (index % 3) * 8;
        return <circle key={index} cx={486 + Math.cos(angle) * radius} cy={101 + Math.sin(angle) * radius * 0.55} r={index % 3 === 0 ? 3 : 2} fill={PALE_GOLD} fillOpacity="0.82" />;
      })}
    </g>
  );
}

export default function ActivationArtwork({ track, tier, tierIndex }) {
  const id = useId().replace(/:/g, "");
  const days = tier.duration.match(/\d+/)?.[0] || "";

  return (
    <div className="relative h-48 shrink-0 overflow-hidden border-b border-white/[0.07] bg-[#101610]">
      <svg
        viewBox="0 0 640 220"
        preserveAspectRatio="xMidYMid slice"
        className="absolute inset-0 h-full w-full transition-transform duration-700 ease-out group-hover:scale-[1.035]"
        aria-hidden="true"
      >
        <defs>
          <linearGradient id={`${id}-background`} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor={DEEP_GREEN} />
            <stop offset="0.58" stopColor={MID_GREEN} />
            <stop offset="1" stopColor="#11130d" />
          </linearGradient>
          <radialGradient id={`${id}-orb`} cx="35%" cy="28%" r="72%">
            <stop offset="0" stopColor={PALE_GOLD} stopOpacity="0.9" />
            <stop offset="0.34" stopColor={GOLD} stopOpacity="0.55" />
            <stop offset="1" stopColor="#5f521e" stopOpacity="0.12" />
          </radialGradient>
          <linearGradient id={`${id}-wave`} x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor={GOLD} stopOpacity="0" />
            <stop offset="0.45" stopColor={PALE_GOLD} stopOpacity="0.5" />
            <stop offset="1" stopColor={GOLD} stopOpacity="0.08" />
          </linearGradient>
        </defs>
        <rect width="640" height="220" fill={`url(#${id}-background)`} />
        {Array.from({ length: 13 }, (_, index) => <line key={`v-${index}`} x1={index * 54} y1="0" x2={index * 54} y2="220" stroke={PALE_GOLD} strokeOpacity="0.035" strokeWidth="0.6" />)}
        {Array.from({ length: 5 }, (_, index) => <line key={`h-${index}`} x1="0" y1={index * 52} x2="640" y2={index * 52} stroke={PALE_GOLD} strokeOpacity="0.035" strokeWidth="0.6" />)}
        <circle cx="492" cy="102" r="112" fill={GOLD} fillOpacity="0.025" />
        <TrackMotif track={track} tierIndex={tierIndex} orbId={`${id}-orb`} />
        <path d={wavePath(tierIndex * 0.8, 10 + tierIndex * 2)} fill="none" stroke={`url(#${id}-wave)`} strokeWidth="1.2" />
        <path d={wavePath(tierIndex * 0.8 + 1.6, 5 + tierIndex)} fill="none" stroke={PALE_GOLD} strokeOpacity="0.12" strokeWidth="0.7" />
      </svg>
      <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-[#0d120d]/35 via-transparent to-white/[0.025]" />
      <div className="pointer-events-none absolute inset-0 p-6">
        <p className="text-[8px] uppercase tracking-[0.28em] text-[#f1dda0]/70">Voice-guided protocol</p>
        <div className="mt-5 flex items-end gap-3">
          <span className="font-serif text-6xl leading-none tracking-tight text-[#f5f2e8]">{days}</span>
          <span className="mb-1 text-[10px] uppercase tracking-[0.3em] text-[#f1dda0]">Days</span>
        </div>
        <p className="absolute bottom-5 left-6 text-[8px] uppercase tracking-[0.24em] text-[#f1dda0]/50">0{tierIndex + 1} / {tier.name}</p>
        <p className="absolute bottom-5 right-6 text-[7px] uppercase tracking-[0.22em] text-[#f1dda0]/40">VoiceMatrix</p>
      </div>
    </div>
  );
}
