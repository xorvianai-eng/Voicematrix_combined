import { activationForReport, activationTracks, REPORT_ACTIVATION_KEYS } from "./astroActivations";

const expectedFocus = {
  nakshatra: [
    "Focus: 1-9 Weak/Missing Nakshatras",
    "Focus: 10-18 Weak/Missing Nakshatras",
    "Focus: 18+ Weak/Missing Nakshatras"
  ],
  wealth: [
    "Focus: 1-4 Weak/Missing Money Nakshatras",
    "Focus: 5-9 Weak/Missing Money Nakshatras",
    "Focus: 10+ Weak/Missing Money Nakshatras"
  ],
  career: [
    "Focus: 1-3 Weak/Missing Career Nakshatras",
    "Focus: 4-7 Weak/Missing Career Nakshatras",
    "Focus: 8+ Weak/Missing Career Nakshatras"
  ],
  relationship: [
    "Focus: 1-3 Weak/Missing Relationship Nakshatras",
    "Focus: 4-7 Weak/Missing Relationship Nakshatras",
    "Focus: 8+ Weak/Missing Relationship Nakshatras"
  ]
};

describe("shared astro activation catalogue", () => {
  test("all five tracks use the same three-tier structure", () => {
    expect(activationTracks).toHaveLength(5);
    activationTracks.forEach((track) => {
      expect(track.tiers.map((tier) => tier.name)).toEqual(["Prarambh", "Shakti", "Siddhi"]);
      expect(track.tiers.map((tier) => tier.duration.match(/\d+/)[0])).toEqual(["30", "60", "90"]);
      expect(track.tiers.filter((tier) => tier.popular).map((tier) => tier.name)).toEqual(["Shakti"]);
      track.tiers.forEach((tier) => {
        expect(tier.theme).toBeTruthy();
        expect(tier.aim).toBeTruthy();
        expect(tier.price).toBe("₹0");
        expect(tier.href).toMatch(/^https:\/\/rzp\.io\//);
        expect(tier.features.length).toBeGreaterThanOrEqual(4);
      });
    });
  });

  test.each(Object.keys(expectedFocus))("%s keeps its supplied thresholds verbatim", (trackKey) => {
    const track = activationTracks.find((item) => item.key === trackKey);
    expect(track.tiers.map((tier) => tier.features[0])).toEqual(expectedFocus[trackKey]);
  });

  test("every activation retains its existing purchase destination", () => {
    const links = Object.fromEntries(
      activationTracks.flatMap((track) => track.tiers.map((tier) => [`${track.key}-${tier.name.toLowerCase()}`, tier.href]))
    );
    expect(links).toMatchObject({
      "planetary-prarambh": "https://rzp.io/rzp/astroelite",
      "planetary-shakti": "https://rzp.io/rzp/Shaktielite",
      "planetary-siddhi": "https://rzp.io/rzp/siddhielite",
      "nakshatra-prarambh": "https://rzp.io/rzp/nakshatraprarambh",
      "nakshatra-shakti": "https://rzp.io/rzp/nakshatrashakti",
      "nakshatra-siddhi": "https://rzp.io/rzp/nakshatrasiddhi",
      "wealth-prarambh": "https://rzp.io/rzp/wealthprarambh",
      "wealth-shakti": "https://rzp.io/rzp/wealthshakti",
      "wealth-siddhi": "https://rzp.io/rzp/wealthsiddhi",
      "career-prarambh": "https://rzp.io/rzp/careerprarambh",
      "career-shakti": "https://rzp.io/rzp/careershakti",
      "career-siddhi": "https://rzp.io/rzp/careersiddhi",
      "relationship-prarambh": "https://rzp.io/rzp/relationshipprarambh",
      "relationship-shakti": "https://rzp.io/rzp/relationshipshakti",
      "relationship-siddhi": "https://rzp.io/rzp/relationshipsiddhi"
    });
  });

  test("each report resolves to exactly one matching activation family", () => {
    expect(REPORT_ACTIVATION_KEYS).toEqual({
      planetary: "planetary",
      money: "wealth",
      career: "career",
      relationship: "relationship",
      nakshatra: "nakshatra"
    });
    Object.entries(REPORT_ACTIVATION_KEYS).forEach(([reportType, activationKey]) => {
      const selected = activationForReport(reportType);
      expect(selected.key).toBe(activationKey);
      expect(selected.tiers).toHaveLength(3);
      activationTracks.filter((track) => track.key !== activationKey).forEach((otherTrack) => {
        expect(selected.title).not.toBe(otherTrack.title);
      });
    });
    expect(activationForReport("unknown")).toBeNull();
  });
});
