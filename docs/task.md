# TruthMesh AI --- Development Task Checklist

**PS-05: AgentForge \| MVP implementation plan \| v1.0**

## 0. How to use this file

Read `project.md`, `convention.md`, `tech_stack_overview.md`, `frontend.md` and `backend.md` before coding. These are the source specifications; this file defines the execution order. P0 is mandatory; P1 is conditional on P0 completion. Work one task at a time, run its checks, then mark `[x]` only after verification. Record blockers and changed contracts in the relevant documentation. Do not silently change the stack or invent results.

Suggested owners: F = frontend; B = backend/database; A = agents/retrieval; Q = numerical/graph/testing. Four people and 48 hours are planning assumptions, not confirmed constraints. Parallel work is allowed once shared contracts are agreed. All tasks below are pending.

## Phase 1 --- Repository and contracts (hours 0--4, P0)

-   [ ] T01 (All): Confirm official PS requirements, team capacity, provider access and demo scope. Freeze P0 and assign owners.
-   [ ] T02 (B/F): Create `frontend/`, `backend/`, `docs/`, README, `.gitignore`, `.env.example`; initialize Git and feature branches. Put this file in `docs/task.md`.
-   [ ] T03 (F): Scaffold Vite React TypeScript (`npm create vite@latest frontend -- --template react-ts` from repo root if folder is not already scaffolded). Install React Router, TanStack Query, React Flow, Tailwind and selected shadcn components using compatible versions. Commit lockfile.
-   [ ] T04 (B): Create Python 3.11+ virtual environment; install FastAPI, Uvicorn, Pydantic, pydantic-settings, LangGraph, google-genai, PyMuPDF, httpx, SQLAlchemy, Alembic, psycopg, NetworkX and pytest. Pin tested dependencies in requirements.txt. Add Ruff.
-   [ ] T05 (All): Agree on UUIDs, snake_case JSON, error envelope, job/test/claim/release statuses, evidence schema, page/span offsets and graph response. Share typed examples with frontend. Do not change contracts without coordinating.
-   [ ] T06 (B): Configure DATABASE_URL, GEMINI_API_KEY, GEMINI_MODEL, SUPABASE_URL, SUPABASE_JWKS_URL, CORS_ORIGINS, CROSSREF_MAILTO; frontend VITE_API_BASE_URL and public auth settings. Never commit secrets.

**Gate:** Both apps start; frontend builds; `GET /health` returns 200; agreed contracts documented; secrets excluded from Git.

## Phase 2 --- Backend foundation and frontend shell (hours 4--12, P0)

-   [ ] T07 (B): Create backend app folders per backend.md: api/routes, core, schemas, models, agents, validators, providers, services, workflows, worker and tests.
-   [ ] T08 (B): Implement SQLAlchemy models and Alembic migrations for users, reports, jobs, claims, sources, evidence, test_results and api_keys. Add foreign keys, indexes and version relationships. Run migrations on a development database.
-   [ ] T09 (B/F): Integrate proposed Supabase Auth email/password. Verify JWT signature, issuer, audience and expiry server-side. Enforce report/job ownership; implement scoped, hashed API tokens for external clients. Never bypass auth in deployed environments.
-   [ ] T10 (B): Implement Pydantic request/response models, standard error envelope and `POST /api/v1/verify`, `POST /api/v1/verify/pdf`. Return HTTP 202 with job_id/report_id/status after persisting queued jobs.
-   [ ] T11 (B): Build ingestion service: validate actual PDF type, extract text and page/span mapping with PyMuPDF, reject scanned/empty/malformed files, clean temporary files. Apply proposed limits: 10 MB, 50 pages, 50 claims per job; cap text size explicitly as well.
-   [ ] T12 (B): Implement separate persisted worker with atomic job claiming, queued/running/completed/failed transitions, stage updates, bounded retries and restart recovery or explicit failure. Add `GET /api/v1/jobs/{id}`.
-   [ ] T13 (F): Create AppShell, Sidebar, routing, login, dashboard shell and new audit form. Use warm white #F5F5F0, forest green #263C34, charcoal #202420, white surfaces and accessible verdict labels. Build loading/empty/error states. Fixtures must be labelled demo data.
-   [ ] T14 (A): Build Gemini, Crossref and OpenAlex adapters with timeouts, rate-limit handling, bounded retries and metadata caching. Verify real provider access with non-sensitive samples. Treat retrieved content as data, not instructions.

**Gate:** Authenticated user submits text/PDF, receives job ID and can poll persisted state. Invalid inputs and unauthorized reads are rejected. Frontend shell runs. Provider failures are handled without invented evidence.

## Phase 3 --- Claim extraction and validators (hours 12--22, P0)

Implement validators as independently testable functions before wiring LangGraph. T15 is a dependency for routing; T16--T19 can be developed in parallel using typed fixtures.

-   [ ] T15 (A): Extract atomic factual, numerical, causal and citation claims using Gemini structured output. Validate with Pydantic, retain exact original spans and page mapping; reject invented spans; support multiple applicable checks. Test empty text, mixed claims and malformed model output.
-   [ ] T16 (A): Citation validator: resolve DOI through Crossref; fallback to title/author/year matching. Distinguish found, mismatch and unverified. No search match is not proof of fabrication. Test real DOI, mismatched title and missing citation.
-   [ ] T17 (Q): Numerical validator: extract typed operands, operation, units and reported value; compute using Decimal with allowlisted operations and rounding tolerance. Never eval generated expressions. Test 200/1000 = 40% (fail, computed 20%), correct 20%, zero denominator, missing operands and incompatible units. Do not claim underlying counts are verified.
-   [ ] T18 (A): Evidence validator: retrieve accessible excerpts via OpenAlex and permitted sources; compare actual passage to claim; persist source, excerpt, relationship and limitations. Distinguish supports, contradicts and insufficient evidence. Metadata alone cannot establish support. Test supporting, contradictory and inaccessible sources.
-   [ ] T19 (A/Q): Basic Causal Claim Validator: extract cause, effect, causal wording, evidence type, study design and temporal order (unknown allowed). Flag correlation-only inference, possible confounders, reverse causality and temporal inconsistencies; propose qualified wording. Produce hypothetical graph data. Do not automatically reject observational studies; no DoWhy/EconML or statistical causal inference.

### Causal validator acceptance cases

  -----------------------------------------------------------------------------------------------------------------------------
  Input                                                   Expected behavior
  ------------------------------------------------------- ---------------------------------------------------------------------
  Ice cream causes drowning because both rise in summer   Flag unsupported inference; summer/swimming as possible explanation

  Umbrellas cause rain because they occur together        Flag possible reverse direction/common explanation

  A randomized trial reports an effect                    Assess supplied evidence and scope; do not blindly pass

  Social media causes depression, no source supplied      Insufficient evidence

  Two variables are associated                            Do not flag as causal solely because of association
  -----------------------------------------------------------------------------------------------------------------------------

**Gate:** Each validator returns claim ID, test type, status, rationale, evidence references and limitations; unit tests pass independently. Unknown evidence remains unknown.

## Phase 4 --- Agent orchestration and end-to-end reporting (hours 22--30, P0)

-   [ ] T20 (A/B): Define LangGraph state: report/job IDs, claims, selected checks, results, errors and stage. Wire ingestion → extraction → routing → validators → aggregation → persistence. Bound concurrency and retries; route only applicable checks.
-   [ ] T21 (B/Q): Implement deterministic policy engine: claim fail if any applicable test fails; review if required tests are insufficient/error or none ran; otherwise pass. Release blocked if any claim fails; review if any claim needs review or no claims extracted; pass only when all required checks pass. Job failure is distinct from claim failure.
-   [ ] T22 (B): Persist claims, sources, evidence and test results transactionally; validate evidence IDs belong to claim. Implement `GET /api/v1/reports/{id}` and `GET /api/v1/claims/{id}`. Test ownership and partial provider failures.
-   [ ] T23 (Q/B): Build NetworkX source/claim graph with stable IDs and supports/contradicts/references edges. Implement `GET /api/v1/graph/{id}`. Simulated source withdrawal traverses dependent claims, flags review and identifies alternative evidence; do not label claims false automatically.
-   [ ] T24 (F): Implement authenticated API client and TanStack Query. Submit text/PDF; poll jobs every two seconds while active; stop on terminal status/unmount. Handle 401/403/413/422/429/5xx and retry actions. Render actual stages, not fake progress.
-   [ ] T25 (F): Build report detail page: release verdict, actual counts, filterable claims, original spans, test rationale, evidence drawer, source links, limitations. Add causal panel and hypothetical graph.
-   [ ] T26 (F/Q): Render interactive React Flow dependency graph, source withdrawal simulation and affected claims. Clearly label simulation; do not alter real source status.
-   [ ] T27 (B/F): Build minimal developer console with API documentation and scoped token workflow; demonstrate external Python requests client submitting and polling a real audit. Keep token out of logs and examples.

**P0 release gate:** Real authenticated audit from text and text-based PDF works end-to-end; all four validators run when applicable; report and graph are traceable; external client works; provider errors do not produce a false pass. Do not start P1 until this gate passes.

## Phase 5 --- Differentiators (hours 30--38, P1)

-   [ ] T28 (Q): Source independence detector: normalize DOI/URL, hash exact content and group duplicates. Test five copies of one identified source count once; similarity is not proof of copying. Show raw versus deduplicated counts.
-   [ ] T29 (A): Adversarial agent retrieves plausible contradictory evidence, records actual excerpts or retrieval limitations. Integrate into bounded workflow and report UI.
-   [ ] T30 (B/A): Self-healing: implement `POST /api/v1/correct/{id}` and `POST /api/v1/reverify/{id}`. Suggest evidence-backed edits, create immutable child report version, preserve original, rerun checks at most twice. Unresolved claims stay review/blocked. No automatic publication.
-   [ ] T31 (F): Build correction action and version diff; show original/revised text, rationale, job progress and new verdict. Allow user to inspect changes.
-   [ ] T32 (B/F): Evidence receipts: expose timestamp, method, source, verdict and limitations for each test. Optional SHA-256 digest is integrity aid only, not proof of truth.

**Gate:** Each completed P1 feature has real acceptance tests and UI integration. Skip unfinished P1 rather than weakening P0. Continuous monitoring, OCR, advanced causal statistics, SDK and custom policy builder remain future scope.

## Phase 6 --- Testing, security and evaluation (hours 38--44)

-   [ ] T33 (Q): Build 30--50 manually labelled claims with valid, incorrect and insufficient-evidence examples; include citation, numerical, causal, evidence and mixed cases. Record expected verdicts and source references before running tests.
-   [ ] T34 (All): Run pytest, Ruff, frontend lint/typecheck/build, Vitest and Playwright smoke tests. Test empty input, malformed PDFs, timeouts, missing evidence, duplicate sources, graph traversal, versioning and polling termination.
-   [ ] T35 (B): Verify cross-user access denial, scoped tokens, upload limits, rate limits, restricted CORS, redacted logs, secret handling, prompt injection resistance and blocked arbitrary URL fetching/SSRF. Document retention/deletion limitations.
-   [ ] T36 (Q): Measure actual precision, recall, F1, false-positive rate, latency and API cost where available. Define positive class as known unsupported/incorrect claims and report review/abstention separately. Compare LLM-only vs hybrid if time permits. Never invent metrics.
-   [ ] T37 (All): Fix P0 blockers first; retest; update README and API contracts. Check keyboard navigation, mobile layout and readable status labels.

**Gate:** All critical tests pass; remaining issues documented with severity; no exposed secrets or misleading claims.

## Phase 7 --- Deployment and demo (hours 44--48)

-   [ ] T38 (B): Deploy API and separate worker (proposed Render), configure PostgreSQL, run migrations, set secrets and verify worker persistence/restart behavior. Confirm hosting supports the worker; otherwise document local demo fallback.
-   [ ] T39 (F): Deploy frontend (proposed Vercel), configure API URL, auth redirect URLs, CORS and SPA routing. Verify HTTPS and authenticated end-to-end flow on deployment.
-   [ ] T40 (All): Prepare non-sensitive demo report with 200/1000 = 40%, an unsupported causal inference, and a citation needing verification. Include at least one valid claim and one insufficient-evidence claim.
-   [ ] T41 (All): Rehearse five-minute demo: problem → upload → live tests → evidence and numerical/causal results → dependency graph simulation → external API call → corrections if complete. Label simulations and use real audit results.
-   [ ] T42 (All): Finalize README with setup, environment variables, migration/worker commands, tests, API examples, implemented features and known limitations. Tag demo-ready commit; prepare offline fixtures labelled as such in case providers fail.

## Local run and verification commands

From repository root, after scaffolding and installing dependencies (Windows PowerShell):

``` powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
alembic upgrade head
python -m uvicorn app.main:app --reload
```

In a second backend terminal with the environment activated, run `python -m app.worker` once the worker entry point is implemented. In a frontend terminal:

``` powershell
cd frontend
npm ci
npm run dev
```

Use `npm install` for the initial scaffold before a lockfile exists. Backend checks: `python -m pytest` and `ruff check .`; frontend checks: `npm run lint`, `npx tsc --noEmit`, `npm run build`, `npx vitest run`, `npx playwright test` after configuring the test tools. Verify health with `curl.exe http://localhost:8000/health`. Commands are planned interfaces, not tested against an existing implementation.

## Coding assistant execution prompt

Read all six files in docs/. Identify the first unchecked task whose dependencies are complete. Inspect existing code before editing. Explain the intended changes and acceptance tests. Implement only that task, run the relevant checks, report actual results and blockers, and mark it complete only if the acceptance criteria pass. Do not proceed to the next task until the current task is verified or the team approves a documented exception. Do not add advanced causal inference or fabricate evidence.

## Task status log

  Task   Owner   Status    Test evidence / blocker
  ------ ------- --------- ------------------------------------------
  T01    TBD     Pending   Official PS and team capacity to confirm

Add rows as work progresses. Use pending, in progress, blocked or done. A checked task must have reproducible verification evidence.
