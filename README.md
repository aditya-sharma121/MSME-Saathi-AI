# MSME Saathi AI — Voice-First Business Registration & Compliance Navigator

**EY Techathon 7 | Selected Mission:** *AI for Every Business*

MSME Saathi AI converts an unstructured spoken or typed business requirement (in **English**, **Hindi**, or **Hinglish**) into a structured, source-supported **Udyam Registration** workflow *(marked **PROVISIONAL** until confirmed by organiser material)*.

> **Safety Notice:** This application generates **MOCK APPLICATION** drafts only. It **never** claims that an application has been officially submitted or approved, and it **never** invents government rules, fees, phone numbers, or deadlines.

---

## Key Capabilities (10-Step End-to-End Workflow)

1. **Voice-First Input (EN / HI / Hinglish):** Web Speech API STT/TTS with microphone permission handling, speaking/listening indicators, and always-available text fallback.
2. **AI Business Profile Extraction:** Extracts only explicitly stated details (type, location, activity, entity type, investment, turnover, Aadhaar/PAN/GST readiness). Never invents missing fields.
3. **Smart Journey Detection & Revised MSME Classification:** Applies composite criteria under **Notification S.O. 1364(E)** (dated 21 March 2025, effective 1 April 2025) transparently:
   - **Micro:** Investment ≤ ₹2.5 Cr & Turnover ≤ ₹10 Cr
   - **Small:** Investment ≤ ₹25 Cr & Turnover ≤ ₹100 Cr
   - **Medium:** Investment ≤ ₹125 Cr & Turnover ≤ ₹500 Cr
   - Routes informal micro-enterprises without PAN to **Udyam Assist Platform (UAP)** and out-of-scope licences (FSSAI, Pollution NOC, Trademark, IEC, etc.) to **Referral & Escalation**.
4. **Government Knowledge Base (RAG):** Hybrid vector retrieval (TF-IDF word + char n-grams + Hindi/Hinglish cross-lingual expansion + cosine similarity) over verified official sources (`udyamregistration.gov.in`, `msme.gov.in`, `pib.gov.in`, `champions.gov.in`). Optional ChromaDB hook included.
5. **Non-Repeating Missing Information Checker:** Asks targeted follow-up questions only for remaining gaps and maintains conversation state.
6. **Evidence-Backed Document Checklist:** Clarifies Udyam Registration is **100% free & paperless** (details entered online, no scan uploads required), marks mandatory vs conditional (GSTIN) items with source links, and lets users toggle readiness.
7. **Mock Application Generator + PDF Draft:** Auto-fills fields, validates PAN/IFSC/PIN/GSTIN formats, masks Aadhaar to last 4 digits only for privacy, and exports a downloadable **ReportLab PDF** prominently watermarked `MOCK APPLICATION — NOT SUBMITTED`.
8. **Referral & Escalation:** Official `.gov.in` links, local District Industries Centre (DIC) guidance, and CHAMPIONS grievance tracking — with zero fabricated phone numbers.
9. **Testing & Evaluation Dashboard:** Executes **34 real scenarios** covering EN, HI, Hinglish, incomplete inputs, myths, unsupported licences, hallucination guards, validation, and latency/cost telemetry.

---

## Project Structure

```text
msme-saathi-ai/
├── .env.example
├── DEVELOPMENT_STATUS.md
├── docs/
│   ├── PHASE1_RESEARCH_AND_PLAN.md
│   ├── API_DOCUMENTATION.md
│   └── DEPLOYMENT_AND_DEMO.md
├── backend/
│   ├── requirements.txt
│   ├── knowledge_base/official_sources.json
│   ├── app/
│   │   ├── main.py, config.py, database.py, schemas.py
│   │   ├── models/entities.py       # 12 relational SQLAlchemy tables
│   │   ├── routers/                 # auth, assistant, business, knowledge, checklist, application, evaluation
│   │   └── services/                # llm_provider, extractor, journey_engine, rag_engine, checklist_service, application_validator, pdf_service, evaluation_suite, seed
│   └── tests/test_api_and_workflow.py
└── frontend/
    ├── package.json, vite.config.ts, tailwind.config.js, vercel.json
    └── src/
        ├── api/client.ts, hooks/useVoice.ts, context/AppContext.tsx, types/index.ts
        ├── components/Layout.tsx, Badges.tsx
        └── pages/                   # All 12 required pages
```

---

## Quick Start

### 1. Start Backend (runs in Demo Mode with NO API key required)
```powershell
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API Docs: `http://localhost:8000/docs`
- Optional live LLM: copy `.env.example` to `backend/.env`, set `LLM_PROVIDER=groq` and `GROQ_API_KEY=<your-key>`.

### 2. Start Frontend
```powershell
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`

### 3. Run Automated Tests
```powershell
cd backend
pytest -v
```

---

## Verified Local Test Results

- **Pytest Suite (clean `.venv_audit`):** `10 passed, 1 warning in 11.09s` (health/RAG, `401` unauth blocks, `403` cross-user isolation & no `/auth/users` enumeration, demo impersonation blocking, `ALLOW_DEMO_LOGIN=false` guard, production `SESSION_SECRET` fail-safe, Aadhaar masking, PDF draft, Hindi/UAP routing, Hinglish question regression guard, 34-scenario suite)
- **34-Scenario Evaluation Suite (Demo Mode):** `34/34 passed`, Avg latency `6.22 ms`, RAG retrieval `100.0%`, Unsafe submission claims `0.0%`, API cost `$0.00`
- **Frontend Check & Build:** `npx tsc --noEmit ; npm run build` passed (`0` errors, `1606` modules)
- **Browser QA:** 12/12 desktop pages verified with `0` console errors and `0` HTTP `>= 400` errors; mobile (`390x844`) voice composer `min-w-0` overflow bug caught and fixed in `VoiceAssistantPage.tsx` (note: physical hardware mic/audible TTS and public Render/Vercel deployment remain pending).

See [DEVELOPMENT_STATUS.md](./DEVELOPMENT_STATUS.md), [API_DOCUMENTATION.md](./docs/API_DOCUMENTATION.md), and [DEPLOYMENT_AND_DEMO.md](./docs/DEPLOYMENT_AND_DEMO.md) for full details.
