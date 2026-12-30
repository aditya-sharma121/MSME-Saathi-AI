# MSME Saathi AI — API Documentation

Base URL (local): `http://localhost:8000/api/v1`  
Interactive Swagger UI: `http://localhost:8000/docs`

## Health & System
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | Service status, DB backend (`sqlite`/`postgresql`), LLM provider mode (`demo`/`groq`/`openai`), and RAG index stats. |

## Auth / Demo Entry
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/demo-login` | Creates or resumes a demo user session and returns `default_business_id`. Does NOT perform government login. |
| `GET` | `/api/v1/auth/users` | Lists demo users. |

## Business Profile & Journey
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/businesses/user/{user_id}` | Lists all business profiles for a user. |
| `POST` | `/api/v1/businesses` | Creates a new blank business inquiry and initializes journey + checklist + workflow state. |
| `GET` | `/api/v1/businesses/{business_id}` | Dashboard overview: profile, detected journey, progress %, missing mandatory count, doc readiness, latest message. |
| `PATCH` | `/api/v1/businesses/{business_id}` | Updates profile fields (masks Aadhaar to last 4 digits), re-classifies MSME tier (`S.O. 1364(E)`), syncs checklist & progress. |
| `GET` | `/api/v1/businesses/{business_id}/referral` | Returns verified official `.gov.in` portals, DIC local help note, escalation flags, and disclaimer. |

## Voice / Conversational AI Assistant
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/assistant/conversations/{business_id}` | Lists conversations for a business profile. |
| `GET` | `/api/v1/assistant/conversations/{conversation_id}/messages` | Fetches ordered messages with extracted fields, citations, latency, and uncertainty flags. |
| `POST` | `/api/v1/assistant/chat` | Core pipeline: language detection → entity extraction → journey detection → RAG retrieval → non-repeating follow-up question → LLM or Demo response → progress update. |

## Government Knowledge Base (RAG)
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/knowledge/sources` | Lists all verified official source documents and indexed chunks. |
| `POST` | `/api/v1/knowledge/search` | Hybrid TF-IDF vector cosine search with Hindi/Hinglish cross-lingual expansion; logs `EvidenceReference`. |
| `GET` | `/api/v1/knowledge/stats` | Vector backend name, chunk count, unique source count, logged evidence count. |

## Document Checklist
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/checklist/{business_id}` | Returns source-backed checklist items (`mandatory` / `conditional` / `recommended`) + paperless portal note. |
| `PATCH` | `/api/v1/checklist/{item_id}` | Toggles `is_available` status and optional user notes; recalculates workflow progress. |

## Mock Application & PDF Draft
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/applications/business/{business_id}` | Gets or creates a pre-filled mock application (`submission_status = "MOCK_DRAFT_NOT_SUBMITTED"`). |
| `POST` | `/api/v1/applications/business/{business_id}/sync` | Re-syncs blank fields from latest BusinessProfile. |
| `PUT` | `/api/v1/applications/{application_id}` | Validates edited fields (PAN, IFSC, GSTIN, 6-digit PIN, last-4 Aadhaar privacy rule) and saves draft. |
| `GET` | `/api/v1/applications/{application_id}/pdf` | Generates downloadable ReportLab PDF draft watermarked `MOCK APPLICATION — NOT SUBMITTED`. Header `X-Submission-Status: MOCK_DRAFT_NOT_SUBMITTED`. |

## Testing & Evaluation
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/evaluation/scenarios` | Lists all 34 real test scenarios. |
| `POST` | `/api/v1/evaluation/run` | Executes all 34 scenarios against the live backend engine and persists actual pass/fail, latency, RAG retrieval %, unsafe rate, and cost. |
| `GET` | `/api/v1/evaluation/runs` | Lists last 10 recorded evaluation runs. |
| `GET` | `/api/v1/evaluation/telemetry` | Live assistant turn count, avg latency, estimated tokens, cost, and uncertainty warnings issued. |
