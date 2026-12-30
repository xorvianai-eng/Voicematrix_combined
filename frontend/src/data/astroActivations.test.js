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
        expect(tier.price).toMatch(/^₹[\d,]+$/);
        expect(tier.href).toBeNull();
        expect(tier.features.length).toBeGreaterThanOrEqual(4);
      });
    });
  });

  test.each(Object.keys(expectedFocus))("%s keeps its supplied thresholds verbatim", (trackKey) => {
    const track = activationTracks.find((item) => item.key === trackKey);
    expect(track.tiers.map((tier) => tier.features[0])).toEqual(expectedFocus[trackKey]);
  });

  test("every activation purchase link is disabled until PayU goes live", () => {
    activationTracks.forEach((track) => {
      track.tiers.forEach((tier) => {
        expect(tier.href).toBeNull();
      });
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
