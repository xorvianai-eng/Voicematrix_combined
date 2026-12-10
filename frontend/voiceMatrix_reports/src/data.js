export const REPORT_META = {
  title: 'Career Nakshatra Frequency Analysis',
  date: '07 Mar 2026',
  scanDate: '2026-03-07 13:05',
  overall: 72.4,
  source: 'Career nakshatra report final (1).pdf',
  mapped: 12
};

export const REPORT_PROFILE = {
  reportId: 'NS260307130540704B',
  name: 'Test User',
  ageGender: '30 / Male'
};

export const STATUS_COLORS = {
  EXALTED: '#82c8a0',
  NORMAL: '#78b9d0',
  WEAK: '#e6bd58',
  MALEFIC: '#df8b78',
  INACTIVE: '#68716d'
};

export const NAKSHATRAS = [
  { name: 'Ashwini', category: 'Pioneer', planet: 'Ketu', score: 85, status: 'EXALTED', archetype: 'The Pioneer', expression: 'Startups, innovation and first-mover advantage.' },
  { name: 'Bharani', category: 'Creator', planet: 'Venus', score: 72, status: 'NORMAL', archetype: 'The Sustainer', expression: 'Project management, manufacturing and long-term development.' },
  { name: 'Krittika', category: 'Leader', planet: 'Sun', score: 58, status: 'WEAK', archetype: 'The Burning Ambition', expression: 'Leadership, decisive action and ambitious goals.' },
  { name: 'Rohini', category: 'Creator', planet: 'Moon', score: 76, status: 'NORMAL', archetype: 'The Creative Magnate', expression: 'Arts, luxury brands, real estate and creative direction.' },
  { name: 'Magha', category: 'Leader', planet: 'Ketu', score: 88, status: 'EXALTED', archetype: 'The Royal Authority', expression: 'Executive roles, management and legacy building.' },
  { name: 'Uttara Phalguni', category: 'Leader', planet: 'Sun', score: 74, status: 'NORMAL', archetype: 'The Legacy Leader', expression: 'Philanthropy, humanitarian leadership and institution building.' },
  { name: 'Pushya', category: 'Creator', planet: 'Saturn', score: 52, status: 'WEAK', archetype: 'The Nurturing Guide', expression: 'Education, financial advising, mentoring and counseling.' },
  { name: 'Ashlesha', category: 'Leader', planet: 'Mercury', score: 42, status: 'MALEFIC', archetype: 'The Strategic Mind', expression: 'Research, psychology, strategy consulting and investigation.' },
  { name: 'Dhanishta', category: 'Achiever', planet: 'Mars', score: 92, status: 'EXALTED', archetype: 'The Fame Achiever', expression: 'Music, entertainment, sports and team-based success.' },
  { name: 'Shravana', category: 'Communicator', planet: 'Moon', score: 70, status: 'NORMAL', archetype: 'The Strategic Listener', expression: 'Journalism, education, counseling and diplomacy.' },
  { name: 'Uttara Bhadrapada', category: 'Healer', planet: 'Saturn', score: 54, status: 'WEAK', archetype: 'The Spiritual Anchor', expression: 'Holistic health, spiritual guidance and non-profit service.' },
  { name: 'Revati', category: 'Healer', planet: 'Mercury', score: 38, status: 'MALEFIC', archetype: 'The Nurturing Completer', expression: 'Nursing, hospice care, artistic finishing and holistic care.' }
];

export const CATEGORIES = [
  { name: 'Pioneer & Innovator', short: 'Pioneer', score: 85, color: '#e6bd58' },
  { name: 'Creator & Builder', short: 'Creator', score: 66.7, color: '#c9a64a' },
  { name: 'Leader & Strategist', short: 'Leader', score: 65.5, color: '#78b9d0' },
  { name: 'Communicator & Healer', short: 'Communicator', score: 54, color: '#9c91c7' },
  { name: 'Achiever & Celebrity', short: 'Achiever', score: 65, color: '#82c8a0' }
];

export const STATUSES = [
  { name: 'Exalted', key: 'EXALTED', count: 3 },
  { name: 'Normal', key: 'NORMAL', count: 4 },
  { name: 'Weak', key: 'WEAK', count: 3 },
  { name: 'Malefic', key: 'MALEFIC', count: 2 },
  { name: 'Inactive', key: 'INACTIVE', count: 0 }
];

export const CAREERS = [
  { name: 'AI/ML Researcher', match: 94, field: 'Technology' },
  { name: 'Tech Startup Founder', match: 92, field: 'Entrepreneurship' },
  { name: 'Military Strategist', match: 90, field: 'Armed forces' },
  { name: 'Constitutional Lawyer', match: 88, field: 'Legal' },
  { name: 'Chief Medical Officer', match: 86, field: 'Medical' },
  { name: 'Government Administrator', match: 85, field: 'Government' },
  { name: 'Social Entrepreneur', match: 84, field: 'Entrepreneurship' }
];

export const TIMELINE = [
  { range: 'Days 1–7', start: 1, end: 7, title: 'Awareness', expectation: 'Notice your career patterns.', milestone: 'First awareness of professional blocks' },
  { range: 'Days 8–15', start: 8, end: 15, title: 'Clarity', expectation: 'Understand past career challenges.', milestone: 'Root cause identified' },
  { range: 'Days 16–30', start: 16, end: 30, title: 'First shifts', expectation: 'Small opportunities appear.', milestone: 'First lead or inquiry' },
  { range: 'Days 31–45', start: 31, end: 45, title: 'Momentum', expectation: 'Increased confidence at work.', milestone: 'Project completed successfully' },
  { range: 'Days 46–60', start: 46, end: 60, title: 'Stability', expectation: 'Consistent progress.', milestone: 'Recognition from others' },
  { range: 'Days 61–75', start: 61, end: 75, title: 'Expansion', expectation: 'New opportunities.', milestone: 'Unexpected career opportunity' },
  { range: 'Days 76–90', start: 76, end: 90, title: 'Integration', expectation: 'New frequencies feel natural.', milestone: 'Career clarity and confidence' }
];

export const CATEGORY_INTERPRETATIONS = {
  Pioneer: 'Speed, initiative and new beginnings. The source associates this category with startups, innovation and first-mover roles.',
  Creator: 'Creation, nurturing and tangible value. The source associates this category with arts, real estate, education and finance.',
  Leader: 'Authority, strategy and legacy. The source associates this category with leadership, management, consulting and research.',
  Communicator: 'Communication, listening and healing. The source associates this combined category with media, counseling, healing arts and service.',
  Achiever: 'Fame, achievement and recognition. The source associates this category with entertainment, sports and public visibility.'
};

export const STRENGTHS = [
  { name: 'Dhanishta', score: 92, status: 'EXALTED', text: 'Natural ability to achieve fame and recognition — ideal for Entrepreneurship, Entertainment.', source: 'PDF physical page 11 / printed page 13, Section 7' },
  { name: 'Magha', score: 88, status: 'EXALTED', text: 'Leadership with dignity and legacy-building — ideal for Armed Forces, Government, Executive roles.', source: 'PDF physical page 11 / printed page 13, Section 7' },
  { name: 'Ashwini', score: 85, status: 'EXALTED', text: 'Initiative and first-mover advantage — ideal for Technology, Startups.', source: 'PDF physical page 11 / printed page 13, Section 7' }
];

export const OPPORTUNITIES = [
  { name: 'Ashlesha', score: 42, status: 'MALEFIC', text: 'Priority 1 in Areas of Concern: review strategic thinking and depth.', source: 'PDF physical page 10 / printed page 12, Section 6' },
  { name: 'Revati', score: 38, status: 'MALEFIC', text: 'Priority 2 in Areas of Concern: review project completion and follow-through.', source: 'PDF physical page 10 / printed page 12, Section 6' },
  { name: 'Pushya', score: 52, status: 'WEAK', text: 'Priority 3 in Areas of Concern: review nurturing growth in others.', source: 'PDF physical page 10 / printed page 12, Section 6' }
];

export const INTEGRITY_ISSUES = [
  {
    item: 'Overall career score',
    original: '72.4%',
    source: 'PDF physical page 5 / printed page 5, Section 4.1; physical page 22 / printed page 25, calculation method',
    conflict: 'The main twelve scores on physical page 6 average 66.75% (66.8% when rounded to one decimal). The supplied backend formula also averages twelve scores.',
    clarification: 'Confirm whether 72.4% came from a different input set, report version or calculation. Do not replace the printed value until confirmed.'
  },
  {
    item: 'Uttara Ashadha reference',
    original: '38% · MALEFIC in Achiever & Celebrity',
    source: 'PDF physical page 9 / printed page 10, Section 5',
    conflict: 'Uttara Ashadha is absent from the twelve-row status map on physical page 6 and from CAREER_NAKSHATRAS in the supplied backend. It is present in the Achiever category definition.',
    clarification: 'Confirm whether it is an explanatory-only reference or should be a scored input. It remains excluded from the twelve 3D bars.'
  },
  {
    item: 'WEAK status logic',
    original: 'Krittika 58%, Pushya 52%, Uttara Bhadrapada 54% — all WEAK',
    source: 'PDF physical page 6 / printed page 6, Section 4.2',
    conflict: 'The supplied career_nakshatra.py initializes a WEAK counter but its status branches assign only INACTIVE, MALEFIC, NORMAL or EXALTED.',
    clarification: 'Confirm the authoritative status rules and the code/report version used to generate this PDF.'
  },
  {
    item: 'Category membership and scores',
    original: 'Five categories: 85%, 66.7%, 65.5%, 54%, 65%',
    source: 'PDF physical pages 6–9 / printed pages 7–10, Section 5; physical page 19 / printed page 21, baseline',
    conflict: 'The supplied backend CATEGORIES map separates COMMUNICATOR and HEALER and lists only Dhanishta under ACHIEVER; CATEGORY_DEFINITIONS combines Communicator & Healer and adds Uttara Ashadha to Achiever.',
    clarification: 'Confirm which category map is authoritative for production scoring. Existing PDF category values remain unchanged.'
  }
];

export const DEFAULT_REPORT = {
  schemaVersion: 1,
  meta: REPORT_META,
  profile: REPORT_PROFILE,
  statusColors: STATUS_COLORS,
  nakshatras: NAKSHATRAS,
  categories: CATEGORIES.map((category) => ({ ...category, interpretation: CATEGORY_INTERPRETATIONS[category.short] })),
  statuses: STATUSES,
  careers: CAREERS,
  timeline: TIMELINE,
  strengths: STRENGTHS,
  opportunities: OPPORTUNITIES,
  integrityIssues: INTEGRITY_ISSUES
};
