# Phase 1: Research, Verification & Workflow Planning — MSME Saathi AI

> **Hackathon:** EY Techathon 7 — Mission: *AI for Every Business*  
> **Status:** Provisional Candidate Journey Confirmed for Implementation (No organiser-supplied PDF/pack found in workspace; **Udyam Registration** is selected as the candidate journey and clearly marked **PROVISIONAL** until organiser material confirms it.)

---

## 1. Workspace Inspection Findings

- Inspected `C:\Users\dell\.gemini\antigravity\brain\e2991b91-22ed-4402-a351-161885bc45bd\scratch` — empty.
- Inspected `C:\Users\dell\.gemini\antigravity\scratch` — contains unrelated projects only (`afterflow`, `Campus-Placement-engine`, `tcms`, `Traffiq`, `Traffix-System-repo`, `transform-ai`). No EY Techathon organiser-provided documents or pre-existing MSME Saathi AI codebase exist.
- Available Toolchain: **Node.js v24.20.0**, **npm 11.19.0**, **Python 3.13.9**, **pip 25.3**.
- Project root created at: `C:\Users\dell\.gemini\antigravity\scratch\msme-saathi-ai`.

---

## 2. Selected Prescribed Journey (Provisional)

**Candidate Journey:** **Udyam Registration (MSME Enterprise Registration, Government of India)**  
**Provisional Status:** Marked *PROVISIONAL* in UI, API, and docs because no organiser brief was present in the workspace. Architecture supports adding additional journeys via `ServiceJourneys` and `JourneyRequirements` tables.

**Why Udyam Registration?**
- Single, universal, end-to-end digital registration journey for Indian MSMEs (manufacturing & services).
- Official rules are publicly documented, deterministic, and easy to verify without inventing fees or hidden steps.
- Clear eligibility classification (composite Investment + Turnover limits revised w.e.f. April 1, 2025 under Notification S.O. 1364(E)).
- Zero official fee, 100% paperless self-declaration — ideal for demonstrating safe AI that corrects myths (e.g., third-party agent fees, mandatory document uploads).

---

## 3. Verified Official Sources (Zero Fabricated Rules)

| Source ID | Title | Official URL | Authority | Key Verified Facts Used |
|---|---|---|---|---|
| `SRC-UDYAM-01` | Udyam Registration Official Portal | `https://udyamregistration.gov.in` | Ministry of MSME, GoI | Official portal; free & paperless; Aadhaar OTP + PAN verification; instant URN & QR e-certificate; no document upload required. |
| `SRC-MSME-02` | Gazette Notification S.O. 2119(E) (26 June 2020) | `https://www.msme.gov.in` | Ministry of MSME, GoI | Legal framework establishing Udyam Registration, composite criteria, PAN/GSTIN integration, self-declaration, NIC codes. |
| `SRC-MSME-03` | Revised MSME Classification Notification S.O. 1364(E) (21 March 2025, effective 1 April 2025) | `https://pib.gov.in` / `https://www.msme.gov.in` | Ministry of MSME, GoI | Micro: Inv ≤ ₹2.5 Cr & TO ≤ ₹10 Cr; Small: Inv ≤ ₹25 Cr & TO ≤ ₹100 Cr; Medium: Inv ≤ ₹125 Cr & TO ≤ ₹500 Cr. |
| `SRC-UDYAM-04` | Udyam Aadhaar, PAN & GSTIN Exemption Rules | `https://udyamregistration.gov.in` | Ministry of MSME, GoI | Aadhaar required (proprietor / managing partner / authorized signatory). PAN mandatory for validation. GSTIN required only if enterprise is mandated to register under CGST Act, 2017. |
| `SRC-UAP-05` | Udyam Assist Platform (Informal Micro Enterprises) | `https://udyamregistration.gov.in` | Ministry of MSME / SIDBI | Alternative pathway for informal micro-enterprises lacking PAN/GSTIN/traditional formal records. |
| `SRC-CHAMP-06` | MSME CHAMPIONS Portal (Grievance & DIC Facilitation) | `https://champions.gov.in` | Ministry of MSME, GoI | Official grievance redressal, status tracking (`champions.gov.in/MyMsme/grievance/grievance_status-new.aspx`), state control rooms & DIC handholding. |

> **Strict Guardrail:** We do **NOT** invent portal phone numbers, email addresses, District Industries Centre street addresses, processing fees, or mandatory document upload rules beyond what is verified above. When a user asks about state-specific licences (UP Pollution NOC, FSSAI, Shop & Establishment, Trade Licence, GST threshold nuance, Pvt Ltd MCA incorporation), the system transparently provides evidence limits and routes/escalates to the appropriate official authority/portal.

---

## 4. Structured Workflow (10-Step End-to-End Journey)

1. **User Input (Voice / Text in English, Hindi, Hinglish)** — e.g., *"I want to start a small manufacturing business in Agra."*
2. **AI Business Profile Extraction** — extracts strictly stated fields (business name, type, sector/activity, state, district, constitution, investment, turnover, employees, Aadhaar/PAN/GST readiness, intent). Never invents missing fields.
3. **Smart Journey Detection** — transparent rule + RAG scoring over `ServiceJourneys`:
   - `udyam_registration` (standard MSME with Aadhaar/PAN)
   - `udyam_assist` (informal micro-enterprise lacking PAN/GSTIN)
   - `unsupported_referral` (out-of-scope requests like FSSAI, MCA Company Incorporation, Drug Licence, Pollution NOC, Trademark, Export IEC — gracefully explains scope limit & escalates)
4. **Missing Information Checker** — inspects required journey fields, generates targeted follow-up questions **only** for genuinely missing fields, tracks conversation state so answered fields are never re-asked.
5. **Eligibility & Requirement Validation** — computes revised MSME classification (Micro / Small / Medium / Exceeds MSME) using composite criteria from `S.O. 1364(E)` (taking the *higher* tier if investment and turnover fall in different brackets).
6. **RAG Evidence Retrieval** — TF-IDF + vector cosine similarity + lexical overlap (plus optional ChromaDB/embedding provider hook) over official verified chunks, returning title, official URL, excerpt, and confidence score.
7. **Personalized Document / Information Checklist** — each item includes why needed, mandatory vs conditional status, official source reference, and user-toggleable availability status. Clearly notes that **Udyam Registration is paperless** (details are entered/verified online rather than uploaded).
8. **Mock Application Generator** — auto-fills collected fields, highlights missing/invalid fields (PAN regex, IFSC regex, 6-digit PIN, masked Aadhaar 4 digits only for privacy), allows inline editing, validates required fields, and generates a downloadable **ReportLab PDF draft** prominently stamped `MOCK APPLICATION — NOT OFFICIALLY SUBMITTED`.
9. **Referral & Escalation Guidance** — verified official portal links (`udyamregistration.gov.in`, `champions.gov.in`, `msme.gov.in`), DIC handholding guidance, and explicit escalation triggers (e.g., PAN/Aadhaar mismatch, missing PAN, exceeds Medium threshold, non-Udyam licence query).
10. **Testing & Evaluation Dashboard** — 32+ executable test scenarios covering English, Hindi, Hinglish, incomplete inputs, ambiguous inputs, myths/incorrect claims, unsupported requests, invalid fields, repeated questions, missing evidence, API-unavailable fallback, and latency/cost measurement — reporting **actual execution results only**.

---

## 5. Sample Fictional Business Scenarios (For Demo & Testing)

1. **Agra Leather Footwear Micro Manufacturing** — *Rajesh Kumar, "Taj Step Footwear"*, Sole Proprietorship, Agra (Uttar Pradesh), Manufacturing, Investment ₹45 Lakh, Turnover ₹1.8 Cr, 12 employees → **Micro Enterprise (Udyam Registration)**.
2. **Jaipur Handmade Textiles (Hinglish)** — *"Mera kapde ka small business hai Jaipur mein, GST nahi hai"* → triggers missing info for entity type, investment, turnover, Aadhaar/PAN, notes GSTIN exemption rule under CGST Act.
3. **Kanpur Kirana Informal Micro Enterprise (Hindi)** — *"मेरा छोटा किराना काम है कानपुर में, मेरे पास पैन कार्ड नहीं है"* → routes to **Udyam Assist Platform (UAP)** escalation path.
4. **Bengaluru IT Services Small Enterprise** — Private Limited, Bengaluru Urban (Karnataka), Services, Investment ₹3.2 Cr, Turnover ₹18 Cr → **Small Enterprise** (composite rule: even though turnover is ₹18 Cr, investment > ₹2.5 Cr pushes it to Small!).
5. **Mumbai Food Processing (Out-of-Scope FSSAI)** — asks specifically for FSSAI licence & trade licence → clearly separates Udyam Registration vs out-of-scope FSSAI and escalates.
6. **Pune Auto Components (Exceeds MSME Limit)** — Investment ₹140 Cr, Turnover ₹520 Cr → flags **Not eligible for MSME** under revised S.O. 1364(E) limits.

---

## 6. Architecture & Folder Structure

```text
msme-saathi-ai/
├── README.md
├── DEVELOPMENT_STATUS.md
├── .env.example
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, lifecycle, seed
│   │   ├── config.py            # Environment config (Groq/OpenAI/Demo mode)
│   │   ├── database.py          # SQLAlchemy ORM (SQLite -> PostgreSQL ready)
│   │   ├── models/entities.py   # 11+ relational tables
│   │   ├── schemas.py           # Pydantic v2 request/response models
│   │   ├── routers/             # REST API routers
│   │   │   ├── auth.py
│   │   │   ├── assistant.py
│   │   │   ├── business.py
│   │   │   ├── knowledge.py
│   │   │   ├── checklist.py
│   │   │   ├── application.py
│   │   │   └── evaluation.py
│   │   └── services/
│   │       ├── llm_provider.py      # Provider abstraction (Groq / OpenAI / Demo rule engine)
│   │       ├── extractor.py         # Structured EN/HI/Hinglish entity extraction
│   │       ├── journey_engine.py    # Transparent journey detection + MSME classifier
│   │       ├── rag_engine.py        # Embedding/vector retrieval over verified KB
│   │       ├── checklist_service.py # Evidence-backed document checklist generator
│   │       ├── pdf_service.py       # ReportLab MOCK APPLICATION PDF generator
│   │       ├── evaluation_suite.py  # 32+ real executable evaluation tests
│   │       └── seed.py              # Official KB, journeys, requirements, demo user
│   ├── knowledge_base/              # Curated official government source documents (JSON/MD)
│   └── tests/                       # Automated pytest suite
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── src/
│       ├── api/client.ts            # Typed API client + error handling
│       ├── types/index.ts
│       ├── hooks/useVoice.ts        # Web Speech STT + TTS (EN/HI/Hinglish) + fallback
│       ├── context/AppContext.tsx   # Active user/business/workflow state
│       ├── components/              # Sidebar, Layout, StatusBadges, EvidenceCard
│       └── pages/                   # All 12 required pages
└── docs/
    ├── PHASE1_RESEARCH_AND_PLAN.md
    ├── API_DOCUMENTATION.md
    └── DEPLOYMENT_AND_DEMO.md
```

---

## 7. Security & Reliability Guardrails

- **No hardcoded API keys.** Everything loaded via `.env` with `.env.example` provided.
- **No full Aadhaar storage.** Only accepts/masks last 4 digits (`XXXX-XXXX-1234`) or readiness boolean in mock applications to protect privacy.
- **Clear Demo Mode labeling.** When `LLM_PROVIDER=demo` (no API key required), UI displays a persistent badge distinguishing simulated/deterministic AI extraction from live LLM API calls, while RAG evidence remains sourced from verified official documents.
- **Anti-hallucination.** Refuses to invent fees, deadlines, phone numbers, or mandatory document uploads. Explicitly reports uncertainty when evidence retrieval confidence is below threshold.
- **No false submission claims.** Mock application preview, PDF watermark, footer, and API responses always state `MOCK APPLICATION / NOT OFFICIALLY SUBMITTED`.
