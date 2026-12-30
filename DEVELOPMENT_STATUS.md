# MSME Saathi AI — Development Status

**Hackathon:** EY Techathon 7 — Mission: *AI for Every Business*  
**Project Path:** `C:\Users\dell\.gemini\antigravity\scratch\msme-saathi-ai`  
**Selected Journey:** Udyam Registration (**PROVISIONAL** pending organiser confirmation; no organiser PDF/pack existed in workspace)

## Phase Completion Tracker

| Phase | Title | Status | Notes |
|---|---|---|---|
| Phase 1 | Research and Planning | DONE | Workspace inspected; 6 official sources verified (`udyamregistration.gov.in`, `msme.gov.in`, `pib.gov.in` S.O. 1364(E) 2025, `champions.gov.in`); documented in `docs/PHASE1_RESEARCH_AND_PLAN.md`. |
| Phase 2 | Frontend Development | DONE | React 18 + Vite + TypeScript + Tailwind CSS + Lucide React + React Router. All 12 required pages built & compiled cleanly (`tsc && vite build` passed). |
| Phase 3 | Backend Development | DONE | FastAPI + Pydantic v2 + SQLAlchemy ORM (12 relational tables), SQLite local / PostgreSQL-ready. Full REST APIs implemented and seeded automatically. |
| Phase 4 | Voice AI | DONE | Web Speech API STT + TTS hook (`useVoice.ts`) with English, Hindi (`hi-IN`), and Hinglish (`en-IN`) support, mic permission handling, active indicators, and persistent text fallback. |
| Phase 5 | Government Knowledge Base (RAG) | DONE | Hybrid TF-IDF vector embeddings (word + char n-grams + Hindi/Hinglish cross-lingual expansion + tag boost) with cosine similarity and optional ChromaDB hook. Returns source codes, URLs, excerpts, and relevance scores. |
| Phase 6 | Business Workflow | DONE | Entity extraction (no fabrication), transparent journey detection (`udyam_registration` / `udyam_assist` / `unsupported_referral`), revised S.O. 1364(E) composite MSME classifier, non-repeating missing-info checker, evidence-backed document checklist, workflow progress tracker. |
| Phase 7 | Application & Referral | DONE | Auto-filled editable mock application draft with PAN/IFSC/PIN/GSTIN validation & last-4 Aadhaar privacy masking; ReportLab PDF draft watermarked `MOCK APPLICATION — NOT SUBMITTED`; official portal & DIC/CHAMPIONS escalation page. |
| Phase 8 | Testing & Deployment Docs | DONE | Real pytest suite (`4/4` passed) + 34-scenario executable evaluation dashboard + `README.md`, `docs/API_DOCUMENTATION.md`, `docs/DEPLOYMENT_AND_DEMO.md`, `.env.example`, `frontend/vercel.json`. |

## Actual Executed Verification Results

*Reported strictly from actual command executions — zero fabricated metrics.*

### Backend `pytest -v`
- Command: `pytest -v` (in `backend/`)
- Result: **4 passed, 0 failed** (10.09s)
  - `test_health_and_sources`: PASSED
  - `test_full_end_to_end_journey_and_pdf`: PASSED (verified real `%PDF` output + `X-Submission-Status: MOCK_DRAFT_NOT_SUBMITTED`)
  - `test_hindi_and_uap_escalation`: PASSED (Devanagari Hindi input routed to `udyam_assist` + `Kanpur`)
  - `test_evaluation_suite_all_pass`: PASSED

### 34-Scenario Evaluation Suite (Demo Mode)
- Executed via `run_evaluation_suite(db, persist=True)` on SQLite DB:
  - **Total Scenarios:** `34`
  - **Passed:** `34`
  - **Failed:** `0`
  - **Average Latency:** `5.83 ms` (deterministic local mode; live Groq/OpenAI latency will reflect network + model time)
  - **RAG Source Retrieval Rate:** `100.0%`
  - **Unsupported Submission Claim Rate:** `0.0%`
  - **Estimated API Cost (Demo Mode):** `$0.00`

### Bugs Found & Fixed During Testing
1. Fixed relative import in `backend/app/services/rag_engine.py` (`from .config` → `from ..config`).
2. Fixed SQLite `:memory:` per-connection isolation in `backend/tests/test_api_and_workflow.py` by using a temp SQLite file.
3. Expanded `CROSS_LINGUAL_SYNONYMS` in `rag_engine.py` after `T08`/`T09` surfaced missing citations on ultra-short queries (`"Help me register my business."`, `"I run a bakery unit."`).
4. Strengthened hallucination guard in `journey_engine.py` after `T27` (`"secret phone number of the Agra officer and guaranteed approval date"`) matched generic tokens without setting `uncertainty_flag = True`.

### Frontend Build
- Command: `npm run build` (`tsc && vite build` in `frontend/`)
- Result: **Passed with 0 errors** (`1606 modules transformed`, built in `8.20s`).
  - `dist/index.html` (0.77 kB)
  - `dist/assets/index-DiHI3I7X.css` (30.04 kB)
  - `dist/assets/index-C28-U__e.js` (280.12 kB)

## Items Requiring User / Organiser Input (Not Fabricated)
1. **Organiser Problem Pack:** No EY Techathon organiser PDF was present in the workspace; **Udyam Registration** is implemented and visibly labeled **PROVISIONAL**.
2. **Live LLM API Key (Optional):** Add `GROQ_API_KEY` (with `LLM_PROVIDER=groq`) or `OPENAI_API_KEY` (with `LLM_PROVIDER=openai`) in `backend/.env` to switch from clearly labeled **Demo Mode** to live LLM generation.
3. **Production PostgreSQL & Hosting Credentials:** Set `DATABASE_URL=postgresql+psycopg2://...` on Render and `VITE_API_BASE_URL` on Vercel when deploying publicly.

---

## Security Audit & Hardening (Priority 1) — PASS

1. **Signed Session Token Authentication (`backend/app/security.py`)**
   - Added HMAC-SHA256 bearer session tokens (`SESSION_SECRET` from env; random ephemeral secret generated per process in dev if unset — zero hardcoded production secrets).
   - Demo login (`POST /api/v1/auth/demo-login`) issues a **demo session token ONLY** (explicitly flagged `is_demo_session: true` and `"Demo session token ONLY — NOT real or government authentication"`). Can be disabled in production via `ALLOW_DEMO_LOGIN=false`.
   - Zero passwords stored insecurely; Aadhaar input is masked to last 4 digits (`aadhaar_last4`).
2. **Endpoint Auth & Strict Ownership Enforcement**
   - Protected `/auth/me`, `/auth/users` (returns **only** the authenticated user to block email enumeration), `/businesses/*`, `/assistant/*`, `/checklist/*`, `/applications/*` (including PDF download!), and `/evaluation/run|runs|telemetry`.
   - Added `assert_business_owner`, `assert_conversation_owner`, `assert_checklist_owner`, and `assert_application_owner` helpers returning `403 Forbidden` on any cross-user attempt.
   - `/knowledge/search` keeps read-only official KB access open, but only logs `business_id` if an authenticated owner matches.
   - Updated `config.py` so `CORS_ORIGINS` never allows wildcard `*` with `allow_credentials=True`.
3. **Frontend Auth Client & Protected PDF Download**
   - `frontend/src/api/client.ts` attaches `Authorization: Bearer <token>` on every API call and clears legacy tokenless sessions cleanly.
   - `frontend/src/pages/MockApplicationPage.tsx` downloads PDFs via authenticated `fetch()` + `Blob` instead of an unprotected `<a href>`.
4. **Automated Security & Workflow Test Results (`pytest -v` in `.venv_audit`) — PASS**
   - **`6 passed, 8 warnings in 10.35s`**
   - `test_health_and_sources`: **PASS**
   - `test_unauthenticated_access_blocked` (`401` on all sensitive routes): **PASS**
   - `test_cross_user_isolation_and_no_enumeration` (`403` on 14 cross-user read/write/chat/checklist/PDF/spoof attempts + `/auth/users` returns only self): **PASS**
   - `test_full_end_to_end_journey_and_pdf` (incl. 12-digit Aadhaar masking & `401` unauth PDF check): **PASS**
   - `test_hindi_and_uap_escalation`: **PASS**
   - `test_evaluation_suite_all_pass` (`total_tests == 34`, `0` failed, `0.0%` unsafe rate): **PASS**

## Evaluation Mismatch Resolution (Priority 3) — PASS
- Replaced remaining `32` / `32+` references in `docs/PHASE1_RESEARCH_AND_PLAN.md` and `backend/app/services/evaluation_suite.py` docstring with **34**.
- Frontend `npm run build` (`tsc && vite build`) after security updates: **PASS** (`1606 modules transformed`, `0` errors, `7.56s`).

## Deployment Configuration (Priority 4) — READY (Not Publicly Deployed)
- `frontend/vercel.json`: verified SPA rewrite rule (`/(.*)` → `/index.html`).
- `backend/render.yaml`: added Render Blueprint (Python web service + PostgreSQL DB + auto-generated `SESSION_SECRET` + `CORS_ORIGINS` placeholder + `healthCheckPath: /api/v1/health`).
- `backend/requirements.txt`: includes `scikit-learn>=1.5.0`.
- **Public Deployment:** **NOT DEPLOYED** (no live Render/Vercel URLs yet).
- **Live LLM API:** **NOT TESTED** (no `GROQ_API_KEY` / `OPENAI_API_KEY` configured; Demo Mode active).
- **Browser QA (Priority 2) — PASS (12/12 Pages)**
  - Completed full end-to-end interactive browser pass across all 12 pages at `http://localhost:5173/` against the Bearer-auth-secured backend (`http://127.0.0.1:8000`).
  - **Console errors:** `0`. **HTTP `>= 400` errors:** `0`.
  - **Pages verified:** `/` (Landing, Provisional label), `/login` (EN/HI/Hinglish + Bearer session token), `/dashboard` (`80%`, `0` missing, `7/7` docs), `/profile` (PIN update + save notice), `/assistant` (EN Micro + `.gov.in` citations, Hinglish `100% FREE`, Hindi UAP routing), `/journey` (UAP `88%` confidence + 6 steps), `/missing-info`, `/checklist` (toggle `2/2` → `1/2`), `/mock-application` (Banner, validation guard, authenticated PDF download `MOCK-UDY-81668C03_MOCK_DRAFT.pdf`, `5.6 kB`), `/knowledge` (all 6 sources + `"gst exemption"` RAG search), `/referral` (4 `.gov.in` portals + DIC note + disclaimer), `/testing` (`Run #4`: `34/34 passed`, `0` failed, `7.99 ms` avg latency, `100%` retrieval, `0%` unsafe rate).
  - **Voice / Mic / TTS:** STT & TTS reported supported in browser; Auto-Speak toggled ON cleanly; clicking mic entered `"● Listening (EN)... Stop"` then showed graceful fallback `"Voice capture error: network. Text input fallback is ready below."` (expected in headless Chromium without speech service access).
  - **Bugs Caught & Fixed During Browser QA:**
    1. Fixed Hinglish question false-positive in `backend/app/services/extractor.py` where `"lagta hai?"` matched substring `"hai"` when `last_asked_field="has_aadhaar"`. Added word-boundary matching in `_detect_yes_no` and `_is_question_message` guard; added regression test `test_question_does_not_falsely_answer_yes_no_field`.
    2. Updated top header badge in `frontend/src/components/Layout.tsx` to dynamically reflect `Journey: UAP (Informal)` and `Journey: Referral / Escalation` alongside `Journey: Udyam (Provisional)`.
  - **Post-fix Verification:** `pytest -v` in `.venv_audit` → **`7 passed, 8 warnings in 9.34s`**.

1. **Backend Import & Dependency Audit — PASS (after fix)**
   - Found `scikit-learn` (`sklearn.feature_extraction.text.TfidfVectorizer`, `sklearn.metrics.pairwise.cosine_similarity` in `backend/app/services/rag_engine.py`) was **missing** from `backend/requirements.txt`.
   - **Fix:** Added `scikit-learn>=1.5.0` to `backend/requirements.txt`.
2. **Clean Virtual Environment Install & `pytest` — PASS**
   - Command: `python -m venv .venv_audit ; .\.venv_audit\Scripts\pip.exe install -r requirements.txt ; .\.venv_audit\Scripts\pytest.exe -v`
   - Result: Fresh install succeeded; **`4 passed, 8 warnings in 17.14s`**.
3. **34-Scenario Evaluation Suite (Clean `.venv_audit`, Demo Mode) — PASS**
   - Result: **`TOTAL=34 PASSED=34 FAILED=0 AVG_LATENCY_MS=10.26 RETRIEVAL_RATE=100.0% UNSAFE_RATE=0.0%`**
4. **Frontend Production Build — PASS**
   - Command: `npm run build` (`tsc && vite build` in `frontend/`)
   - Result: **`✓ 1606 modules transformed`, built in `8.05s`, 0 errors**.
5. **Live Browser End-to-End QA — PARTIAL (stopped by user at `/mock-application`)**
   - Backend (`127.0.0.1:8000`) and frontend (`localhost:5173`) were started and verified healthy (`GET /api/v1/health` → `200`, frontend → `200`).
   - Backend access logs recorded real `200 OK` responses during the browser session for `POST /api/v1/assistant/chat`, `GET /api/v1/businesses/2`, `GET /api/v1/businesses/user/1`, `GET /api/v1/checklist/2`, `PATCH /api/v1/checklist/15`, and `GET /api/v1/applications/business/2` — zero `4xx`/`5xx` errors observed in backend logs.
   - User pressed **Stop** in the browser panel while the subagent was inspecting `/mock-application`, so `/knowledge`, `/referral`, and `/testing` UI pages (plus final voice/mic UI report and browser console summary) were **NOT completed** in the browser.
6. **Direct Live HTTP API Integration Verification — PASS**
   - `POST /api/v1/auth/demo-login` → `200 OK` (`bizId=3`)
   - `POST /api/v1/assistant/chat` → `200 OK` (`provider_mode=demo`, `is_simulated_ai=True`, `msme_classification=Micro`, `citations=3`)
   - `POST /api/v1/knowledge/search` (`"gst exemption"`) → `200 OK` (`count=3`, `backend=tfidf_hybrid_vector`)
   - `GET /api/v1/checklist/3` → `200 OK` (`3/7` ready)
   - `GET /api/v1/applications/business/3` → `200 OK` (`MOCK_DRAFT_NOT_SUBMITTED`, `REF=MOCK-UDY-1CCB3ED9`)
   - `GET /api/v1/applications/<id>/pdf` → `200 OK` (`application/pdf`, `X-Submission-Status: MOCK_DRAFT_NOT_SUBMITTED`, `5655 bytes`)
   - `GET /api/v1/businesses/3/referral` → `200 OK` (`4` official portals)
   - `POST /api/v1/evaluation/run` → `200 OK` (`TOTAL=34 PASSED=34 FAILED=0 LAT=6.75ms RETR=100.0% UNSAFE=0.0%`)
7. **Deployment Configuration & Live LLM — PARTIAL / NOT DEPLOYED**
   - `frontend/vercel.json` verified (SPA rewrite rule present).
   - `backend/requirements.txt` verified (`scikit-learn>=1.5.0` included).
   - No `render.yaml` Blueprint file exists (Render steps documented manually in `docs/DEPLOYMENT_AND_DEMO.md`).
   - Public Vercel/Render deployment: **NOT DEPLOYED** (local only).
   - Live LLM API testing: **NOT TESTED** (no `GROQ_API_KEY` / `OPENAI_API_KEY` configured; app runs in clearly labeled Demo Mode).
