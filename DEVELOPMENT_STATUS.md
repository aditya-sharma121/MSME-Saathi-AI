# MSME Saathi AI — Development Status

**Hackathon:** EY Techathon 7 — Mission: *AI for Every Business*  
**Repository:** `https://github.com/aditya-sharma121/MSME-Saathi-AI`  
**Selected Journey:** Udyam Registration (**PROVISIONAL** pending official organiser problem statement; no organiser PDF/pack was present in the workspace).

---

## Security Architecture & Recent Blocker Fixes

1. **Production Demo Login Disabled (root `render.yaml`, `backend/app/config.py`)**
   - Moved `render.yaml` from `backend/render.yaml` to the **repository root** (`render.yaml`, with `rootDir: backend`) to match the official Render Blueprint specification.
   - `ALLOW_DEMO_LOGIN` is set to `"false"` in `render.yaml` and defaults to `false` when `APP_ENV=production`.
   - **Recommended Real Production Auth:** Integrate **Supabase Auth** (or **Google OAuth 2.0 / Clerk**) and verify JWTs inside `backend/app/security.py` before enabling public user accounts. Demo login is strictly **NOT** real user authentication.
2. **Demo Account Impersonation Fixed (`backend/app/routers/auth.py`, `backend/app/schemas.py`)**
   - Removed the lookup-and-login-by-email behavior in `POST /api/v1/auth/demo-login`.
   - Passing an email that belongs to **any** existing user (seeded demo, fresh demo, or non-demo) returns `403 Forbidden` with no token issued.
   - Changed `DemoLoginRequest.email` default from `"demo.owner@msmesaathi.local"` to `None` so omitting email creates a fresh, isolated `demo.<random10>@demo.msmesaathi.local` workspace (`is_demo=True`).
   - Updated `LandingPage.tsx` and `LoginPage.tsx` to leave email blank by default for isolated demo sessions.
3. **Production Fails Safely Without `SESSION_SECRET` (`backend/app/config.py`, `backend/app/security.py`, `backend/app/main.py`)**
   - Added `Settings.validate_production_security()`, called on FastAPI lifespan startup and token signing/verification.
   - Raises `RuntimeError` immediately if `APP_ENV=production` and `SESSION_SECRET` is empty or shorter than 32 characters.
4. **Authorization & Privacy Controls**
   - Signed HMAC-SHA256 Bearer session tokens (`backend/app/security.py`). Demo session tokens are explicitly labeled `is_demo_session: true` and are **NOT** real/government authentication.
   - `/auth/me` and `/auth/users` require authentication; `/auth/users` returns **only** the authenticated user to prevent enumeration.
   - Ownership checks (`403 Forbidden` cross-user) enforced on `/businesses/*`, `/assistant/*`, `/checklist/*`, `/applications/*` (including PDF download via authenticated `fetch()` + `Blob`), and `/evaluation/run|runs|telemetry`.
   - Wildcard `*` is stripped from `CORS_ORIGINS` when `allow_credentials=True`.
   - Full 12-digit Aadhaar input is masked to last 4 digits only (`aadhaar_last4`); no passwords are stored.

---

## TESTED (PASS — Actual Executed Outputs)

### 1. Backend Dependency Audit & Clean Install
- Added missing `scikit-learn>=1.5.0` to `backend/requirements.txt`.
- Verified fresh installation in isolated `.venv_audit` (`python -m venv .venv_audit ; pip install -r requirements.txt`).

### 2. Backend `pytest` Suite (`.venv_audit\Scripts\pytest.exe -v`)
- Run 1 caught a real bug: `DemoLoginRequest.email` defaulted to `"demo.owner@msmesaathi.local"`, triggering our new `403` impersonation guard on blank-email demo requests. Fixed in `backend/app/schemas.py`.
- Covers: health/RAG sources, `401` unauthenticated blocks, `403` cross-user isolation (14 vectors) & no `/auth/users` enumeration, end-to-end journey + Aadhaar masking + authenticated `%PDF` draft, Hindi/UAP escalation, Hinglish question false-positive regression guard, demo impersonation blocking, `ALLOW_DEMO_LOGIN=false` guard, production missing/short `SESSION_SECRET` fail-safe, and all 34 evaluation scenarios.
- Final re-run output: **`10 passed, 8 warnings in 10.80s`**.

### 3. 34-Scenario Evaluation Suite (Demo Mode — Reconciled Runs)
- Standalone Python script (clean `.venv_audit`, no DB persistence): `TOTAL=34 PASSED=34 FAILED=0 AVG_LATENCY_MS=6.22 RETRIEVAL_RATE=100.0% UNSAFE_RATE=0.0%`
- Live Browser UI `/testing` (`Run #5`, HTTP round-trip + DB persistence): `TOTAL=34 PASSED=34 FAILED=0 AVG_LATENCY_MS=11.02 RETRIEVAL_RATE=100% UNSAFE_RATE=0%`
- *(Both runs pass `34/34` with `0%` unsafe claims; latency varies between ~6–11 ms depending on DB write and HTTP overhead.)*

### 4. Frontend TypeScript Check & Production Build
- Command: `npx tsc --noEmit ; npm run build` (in `frontend/`)
- Output: `✓ 1606 modules transformed`, `dist/assets/index-CnXK1nuS.js 281.46 kB │ gzip: 83.31 kB`, `✓ built in 8.41s`, `0` errors.

### 5. Live 12-Page Browser QA (Prior Commit `2733b06`, Before Latest Impersonation Fix)
- All 12 pages (`/`, `/login`, `/dashboard`, `/profile`, `/assistant`, `/journey`, `/missing-info`, `/checklist`, `/mock-application`, `/knowledge`, `/referral`, `/testing`) loaded with **0 console errors** and **0 HTTP `>= 400` errors**.
- Verified EN/Hinglish/Hindi chat, RAG citations, checklist toggle, validation guard, authenticated PDF download (`MOCK-UDY-81668C03_MOCK_DRAFT.pdf`, `5.6 kB`), and evaluation dashboard (`Run #4`: `34/34`, `7.99 ms`, `100%` retrieval, `0%` unsafe rate).
- Bugs caught & fixed during that QA: Hinglish `"lagta hai?"` false-positive in `extractor.py`, and static top header badge in `Layout.tsx`.

### 6. Phase 9 Desktop, Mobile & Post-Fix Browser Check — PASS (with 1 fix applied)
- `/` & `/login` (`200 OK`): Zero background `401`/`4xx`/`5xx` errors and zero uncaught console errors after auto-clearing stale sessions in `AppContext.tsx`.
- `/login`: Entering existing email `demo.owner@msmesaathi.local` returned **`HTTP 403 Forbidden`** with impersonation-block banner; blank email returned **`200 OK`** (isolated demo session) and navigated to `/dashboard`.
- `/dashboard`: Rendered cleanly on desktop (`1280x800`) and collapsed into hamburger drawer on mobile (`390x844`) with zero overflow.
- `/assistant`: Clicking mic entered `"● Listening (EN)..."` then showed the improved clear network fallback message (`"Speech recognition service could not be reached in this browser. Please check internet access or use text input below."`). Caught mobile (`390x844`) horizontal overflow on the composer `<input>` (missing `min-w-0`); **fixed** in `frontend/src/pages/VoiceAssistantPage.tsx` (`min-w-0` on flex form & input, `shrink-0` + compact mobile Send icon).
- `/testing`: `Run Evaluation Suite Now` (`Run #5`, Demo Mode) returned **`34/34 passed`, `0` failed, `11.02 ms` avg latency, `100%` retrieval, `0%` unsafe rate**.
- **Code Quality Cleanup:** Migrated all 7 Pydantic v2 schemas in `backend/app/schemas.py` to `ConfigDict(from_attributes=True)` (`pytest` warnings reduced from `8` → `1` Starlette deprecation notice).
- **Voice Hook Polish (`frontend/src/hooks/useVoice.ts`):** Added unmount cleanup, `audio-capture` and `network` error messages, and automatic `hi-IN`/`en-IN` voice selection for TTS.

---

## PARTIALLY TESTED

- **Voice Input (STT) & TTS (`useVoice.ts`):**
  - Browser reported STT and TTS supported; `Auto-Speak` toggled ON cleanly.
  - Clicking the microphone button entered `"● Listening (EN)... Stop"`, then triggered graceful fallback `"Voice capture error: network. Text input fallback is ready below."` in headless Chromium.
  - Real hardware microphone audio capture, real EN/HI/Hinglish spoken recognition accuracy, and audible TTS playback in a standard user browser are **not** yet verified.
- **Deployment Configuration:**
  - `frontend/vercel.json` (SPA rewrite) and root `render.yaml` (`rootDir: backend`, `ALLOW_DEMO_LOGIN="false"`, PostgreSQL DB, auto-generated `SESSION_SECRET`, `healthCheckPath: /api/v1/health`) are present and reviewed statically.
  - `.github/workflows/ci.yml` added for automated `pytest -v` (backend) and `npx tsc --noEmit ; npm run build` (frontend). Status is **PENDING** until the GitHub Actions run completes after push.

---

## UNTESTED / NOT DEPLOYED (Remaining Blockers)

1. **Real Production Auth Provider:** Demo login is isolated and disabled in production (`ALLOW_DEMO_LOGIN=false`), so a real auth provider (OAuth / OTP / hashed passwords) must be integrated before enabling public user accounts in production.
2. **Public Deployment:** Backend (Render + PostgreSQL) and frontend (Vercel) are **NOT deployed** yet; no public URLs have been tested.
3. **Live LLM API Integration:** **NOT tested** — no `GROQ_API_KEY` or `OPENAI_API_KEY` is configured; the application currently runs in clearly labeled **Demo Mode**.
4. **Official Organiser Problem Statement:** Not present in workspace; **Udyam Registration** remains marked **PROVISIONAL**.
5. **Physical Voice / Unsupported-Browser QA:** Hardware microphone permission prompts, spoken EN/HI/Hinglish recognition accuracy, audible TTS playback, and explicit unsupported-browser testing remain unverified.
