# WaterHazard Dashboard (MVP)

Next.js 15 web app for fleet operators, field crew, and CSR sponsors. Built in the WaterHazard architectural palette (Fraunces + Public Sans, deep green `#12302F`, paper `#F6F3EA`, marigold `#E9A23B`).

## Pages

- **`/` — Fleet Operations & Emptying Log:** interactive basin map of Hyderabad stations (`OK`, `Bag Full`, `Silent >45m`), live telemetry card, remote command queue (`auto`, `hold`, `storm`, `clear`), and crew emptying form (automatically clears `bag_full` hold).
- **`/station/[id]` — Public QR Sponsor Impact Page:** physical etched brushed-aluminium plaque preview (`WATERHAZARD · 01`), cumulative & 14-day catch/TDS trend chart, and verified crew emptying ledger.
- **`/station/[id]/certificate` — Printable Monthly CSR Certificate:** A4-ready Schedule VII / BRSR audit sheet with itemized emptying log and one-click `Print / Save Monthly CSR PDF`.

## Quick start

```bash
cd dashboard
npm install
npm run dev
```

Without Supabase keys, the app runs cleanly in **Demo Mode** with realistic Hyderabad pilot data (`waterhazard-dock-01`, `waterhazard-dock-02`, `waterhazard-trap-01`).

## Connect to Supabase (from PR #9)

1. Copy `.env.example` to `.env.local` and fill in `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
2. Apply `backend/supabase/migrations/*.sql`, then apply `dashboard/supabase/dashboard_rls.sql` in the Supabase SQL Editor so signed-in operators can read telemetry, insert into `emptyings`, and queue pod commands safely without exposing `key_hash` or `alert_chat_id`.
3. Deploy to Vercel with Root Directory set to `dashboard`.
