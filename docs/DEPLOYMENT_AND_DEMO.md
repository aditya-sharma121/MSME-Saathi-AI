# Deployment & Final Demo Guide — MSME Saathi AI

## 1. Local Quick Start

### Backend (FastAPI + SQLite + RAG + ReportLab PDF)
```powershell
cd C:\Users\dell\.gemini\antigravity\scratch\msme-saathi-ai\backend
python -m pip install -r requirements.txt
# Optional: copy ..\.env.example to .env and add GROQ_API_KEY with LLM_PROVIDER=groq
uvicorn app.main:app --reload --port 8000
```
- Runs out-of-the-box in **Demo Mode** (`LLM_PROVIDER=demo`) with zero paid API key required.
- SQLite DB (`msme_saathi.db`) is auto-created and seeded with 6 verified official Ministry of MSME sources, 3 service journeys, and 1 sample Agra footwear business profile on startup.

### Frontend (React + Vite + TypeScript + Tailwind CSS)
```powershell
cd C:\Users\dell\.gemini\antigravity\scratch\msme-saathi-ai\frontend
npm install
npm run dev
```
- Opens at `http://localhost:5173`.
- Vite proxies `/api` requests automatically to `http://localhost:8000`.

---

## 2. Production Deployment

### Backend → Render (with PostgreSQL)
1. Create a **PostgreSQL** database on Render (or Supabase/Neon) to avoid ephemeral SQLite resets.
2. Create a **Web Service** pointing to `backend/`.
   - **Build Command:** `pip install -r requirements.txt psycopg2-binary`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Environment variables:
   - `APP_ENV=production`
   - `DATABASE_URL=postgresql+psycopg2://...`
   - `CORS_ORIGINS=https://<your-vercel-app>.vercel.app`
   - `LLM_PROVIDER=groq` (or `demo`)
   - `GROQ_API_KEY=<your-key>` (never commit to git)

### Frontend → Vercel
1. Import repository with Root Directory set to `frontend/`.
2. Framework Preset: **Vite**.
3. Environment variable:
   - `VITE_API_BASE_URL=https://<your-render-backend>.onrender.com/api/v1`
4. Deploy. Add SPA rewrite rule (`vercel.json` rewriting all routes to `/index.html`).

---

## 3. 3-Minute Hackathon Judge Demo Script

1. **Landing Page** (`/`) — highlight *Voice-First*, *Hindi/English/Hinglish*, *Source-Grounded RAG*, and explicit **PROVISIONAL** Udyam journey label.
2. **Demo Entry & Dashboard** (`/dashboard`) — inspect live workflow completion %, missing required count, document readiness, and Demo Mode / Mock Draft badges.
3. **Voice Assistant** (`/assistant`):
   - Click **Try Blank Scenario** or speak/send: *"I want to start a small footwear manufacturing proprietorship in Agra. Investment 45 lakh, turnover 1.8 crore."* → watch live profile extraction, **Micro Enterprise** classification (`S.O. 1364(E)`), RAG citations with `.gov.in` links, and non-repeating follow-up question.
   - Switch to **Hinglish**: *"Udyam registration ke liye kitna paisa lagta hai? Agent bol raha tha fees deni hogi."* → myth corrected with `[SRC-UDYAM-01]` (`₹0 FREE`).
   - Switch to **Hindi**: *"मेरा छोटा किराना काम है कानपुर में, मेरे पास पैन कार्ड नहीं है।"* → automatically routed to **Udyam Assist Platform (UAP)** escalation path.
   - Test **Safe Failure**: *"What is the exact Mudra loan interest rate and subsidy deadline next month?"* → triggers **Uncertainty Flag** instead of hallucinating.
   - Test **Out-of-Scope**: *"I need an FSSAI food license and pollution NOC."* → clearly separates Udyam scope and escalates to official authorities.
4. **Document Checklist** (`/checklist`) — show paperless rule + toggle readiness with source links.
5. **Mock Application Preview** (`/mock-application`) — show invalid field validation, privacy-safe last-4 Aadhaar masking, and click **Download Mock PDF Draft** to open the watermarked ReportLab PDF.
6. **Testing & Evaluation Dashboard** (`/testing`) — click **Run Evaluation Suite Now** to execute all 34 live scenarios and show real pass/fail, latency, RAG retrieval %, and `0%` unsafe submission claim rate.
