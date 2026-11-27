# VoiceMatrix AI — PRD & Build Log

## Original problem statement
Rebuild of "JvScan / VocalMatrix AI" (rebranded to **VoiceMatrix AI**): a voice-frequency
wellness web app. Record 30s of voice → librosa pitch analysis across octaves → deterministic
rule-table health reports (Physical free, Emotional, Blood) + Astro reports (later), sound-therapy
prescriptions, meditations, workshops, memberships (INR), content pages, admin. Stack: React +
FastAPI + MongoDB, Razorpay, OpenAI TTS, Resend, Object Storage, Calendly.

## Architecture
- Backend: FastAPI, MongoDB (motor), routes under `/api`. Modules: `auth.py`, `reports.py`,
  `voice_analysis.py`, `report_tables.py`, `content.py`, `email_service.py`, `db.py`, `models.py`.
- Auth: JWT httpOnly cookies (access+refresh), bcrypt, email verification (Resend, managed),
  brute-force lockout, RBAC (user/admin). CORS locked to FRONTEND_URL.
- Analysis: librosa pyin, real octaves 2/3/4 → display octaves 4/5/6. Deterministic; unusable audio
  → 422 (no fabrication); hits normalised per 30s.
- Reports: rule tables (Emotional=oct4, Physical=oct5 free, Blood=oct6), responsible physician-first
  copy; text + reportlab PDF + OpenAI TTS "nova" audio (GridFS cached).
- Content/admin: object storage image uploads (`/api/admin/upload` → `/api/files/{path}`);
  Products/Workshops/Testimonials/Team stored in Mongo, public GET + admin CRUD (require_admin).
- Frontend: React (JSX), Tailwind + shadcn, framer-motion; Playfair/Manrope; dark premium theme.

## User personas
- Visitor (marketing pages, free scan signup)
- Member (scans, reports, later prescriptions/meditations)
- Admin (content management; later business config)

## Core requirements (static)
Scan→report pipeline with fixes, memberships gating, admin content, responsible medical language,
secrets in env, CORS lock.

## Implemented (dates)
- 2026-06 (Receipts + cross-sell): Purchase receipt email (email_service.send_receipt_email,
  Resend) fired from payments._activate on remedy purchase — item, ₹ amount, download link.
  Bundle cross-sell card (RemedyCrossSell.jsx) on every astro report matching a remedy by
  keyword (career→Career, money→Prosperity, relationship→Relationship & Harmony,
  planetary→Full Astro-Planet/Toolkit) → CTA to /remedies. Verified: imports OK, cross-sell
  renders on reports (screenshot). NOTE: receipt email couldn't be e2e-tested (needs a real
  Stripe hosted-page payment) but reuses the verified email service in the same activation path.
- 2026-06 (Store enhancements): "My purchases" page at `/app/purchases` (backend GET
  /remedies/purchases returns owned products + drive_link + amount + date; re-download
  buttons open Drive links) linked from Dashboard header. "You save ₹X" savings badges on
  all remedy cards. Verified via curl + screenshots (purchase→access 403→200 path).
- 2026-06 (Astro Remedies store): Dynamic, admin-managed catalogue store at `/remedies`
  (cosmic-premium). Seeded 39 products from `backend/remedies_catalogue.csv` across 4
  categories (Full Frequency Analyses 10 / Navagraha 9-Planet 12 / 27-Nakshatra 10 /
  Value Bundles 7), grouped, with ₹ offer price + struck regular + discount badge.
  Implemented as content kind "remedies" (content.py) → full admin add/edit/delete via
  Admin.jsx "Remedies Store" tab (fields incl. category, prices, buy_link razorpay,
  drive_link). Public API hides drive_link. Payment = STRIPE (payment-first): remedies.py
  POST /remedies/checkout (server-side offer_price, kind=remedy), payments._activate grants
  remedy_purchases, GET /remedies/access/{id} gated (403 pre-purchase) reveals Drive link,
  GET /remedies/my lists owned. PaymentSuccess type=remedy reveals download link. Razorpay
  rzp.io links stored for later switch-back (user's Razorpay temporarily down). Tests:
  iteration_6 100% (10/10 backend + frontend).
- 2026-06 (Premium viz + career fix): (a) Fixed CAREER report — section9_career_recommendations
  now computed from category frequency scores + PROFESSIONS (primary/secondary/caution,
  top_5_careers w/ match%, dos/donts, category_analysis). (b) Cosmic-premium visualisation
  system across ALL 7 reports (3 health + 4 astro), in BOTH app and PDF: shared
  `frontend/src/components/viz/ReportViz.jsx` (ScoreRing glow gauge, Spectrum waveform,
  NoteWheel radar, CategoryRadar, StatusDonut, glowing StrengthBars); astro dashboards +
  health ReportView rebuilt on dark obsidian bento surfaces (Outfit/Manrope/JetBrains Mono,
  cyan/gold/purple accents). Raw octave note-grid now returned by astro generate/get to
  drive real note-wheel/spectrum. PDFs mirror visuals via matplotlib cosmic-dark charts
  (astro_charts.py: gauge+spectrum+bars) embedded in astro_pdf.py and reports.py health PDF.
  Tests: iteration_5 100% (25/25 backend; all viz testids + career reco verified).
- 2026-06 (Astro suite): Four astro reports from ONE voice scan via user-supplied
  report_generator package (money/career/relationship/full_planet + *_data). Backend
  `/app/backend/report_generator/*`; endpoints in `astro.py`: POST /api/astro/generate
  (builds+stores all 4), GET /api/astro/report/{scan_id} (all 4), GET
  /api/astro/report/{scan_id}/{type}/pdf. Octave-4 note→hits feeds nakshatra reports;
  octave-5 note→planet hits (PLANET_NOTE) feeds planetary. Live Recharts dashboards
  (AstroReportNakshatra.jsx, AstroReportPlanetary.jsx) with gauge + %-bars + category/
  body-system charts + status maps + concerns + detail cards. Astro hub `/app/astro`
  (AstroScan.jsx) = 4 tabs from one scan; also loads existing reports via `?scan=<id>`.
  Full-detail PDFs (astro_pdf.py, schema-agnostic renderer) NOW EMBED matplotlib charts
  (astro_charts.py: donut gauge + colour-coded % hbar/vbar) so the PDF mirrors the live
  visualisation. Home hero rebuilt as "One Voice, Multiple Reports" (3 Health + 4 Astro).
  Tests: iteration_4 100% (14/14 backend); PDFs visually verified.
- 2026-09-12 (Milestone 1): Auth+verification+consent, marketing pages, Health Scan recorder+upload,
  free Physical report (text/PDF/TTS), report gating (402 for Emotional/Blood), pricing/contact.
  Rebranded to VoiceMatrix AI. Tests: iteration_1 100%.
- 2026-09-12 (Milestone 2): Header nav breakpoint fix; Products imagery; Admin panel (Products/
  Workshops/Testimonials/Team) with object-storage image uploads; content pages now DB-driven.
  Tests: iteration_2 (fixed workshop images + dialog a11y).
- 2026-09-12 (Milestone 3): Meditations manager (audio+cover upload) + /meditations. Clickable
  product cards -> dynamic /products/:slug detail pages (scan CTA, memberships, audio libraries,
  info). Stripe checkout (shared TEST key, one-time INR; India blocks claimable sandbox) with
  /payment/success + activation; app_settings + /admin/settings (prices, calendly_link, stripe_mode);
  member dashboard shows membership + Calendly. Tests: iteration_3 100% (Stripe hosted-page
  completion not automatable). NOTE: Stripe Customer Portal + true subscription Price IDs deferred
  (need own Stripe account in a supported country, or Razorpay for India).

## Backlog (prioritised)
- P0: Razorpay memberships + webhooks (idempotent activation, expiry emails); unlock Emotional/Blood.
- P0: 11-day scan cycle; new reports + 20-min prescription per cycle.
- P1: 20-min prescription mixer (pydub) + streaming player + twice-daily listen log + streak + reminders.
- P1: Inner Genie meditations library (admin upload, tags); Digital Healings pages.
- P1: Scan history + comparison (≥30 days apart).
- P2: Admin business config (prices, rule tables, thresholds, users, payments, cohorts).
- P2: Astro reports (Career/Money/Relationship/Planetary/Nakshatra) once tables supplied.
- P2: Real Calendly link (REACT_APP_CALENDLY_URL), rate limits, retention/deletion, deploy.

## Test credentials
Admin: admin@jvscan.com / JvScanAdmin!2026. See /app/memory/test_credentials.md.
