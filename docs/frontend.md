# TruthMesh --- Frontend specification

## Goal and design

A calm, human-designed research workspace. Warm white background #F5F5F0, white surface #FFFFFF, forest green #263C34, charcoal text #202420, border #BFC7BE. Use red #A74A40 for failure, amber #956B24 for review and green #397A5E for success; pair colors with text/icons. Inter or system sans, 8px spacing grid, modest 6--10px radii, no excessive gradients or glass effects. This light theme is proposed, not a requirement from the user.

## Pages and routes

  --------------------------------------------------------------------------------------------------------
  Route                   Screen                  Requirements
  ----------------------- ----------------------- --------------------------------------------------------
  /                       Landing                 Explain problem, workflow and CTA

  /login                  Login                   Email/password via auth provider; clear errors

  /dashboard              Overview                Actual counts, recent audits, new audit action

  /audits/new             New audit               Text or PDF input, policy, selected checks

  /audits/:id/run         Live verification       Poll job status, show actual stage progress

  /reports/:id            Report details          Verdict, filters, claims, evidence, correction actions

  /reports/:id/graph      Evidence graph          Source and claim nodes, dependency impact

  /developer              Developer console       API documentation and external request example
  --------------------------------------------------------------------------------------------------------

## User journey

Sign in → create audit → submit content → poll job → view report → inspect claim and evidence → request correction → compare versions → reverify. Preserve original report. If a job fails, show reason and retry action. Do not show invented progress or statistics.

## Report detail layout

Header: title, version, release decision and timestamp. Summary: total claims, passed/failed/review counts. Filterable table: claim text, category, verdict, applicable tests. Detail panel: original text span, evidence excerpt, source link, rationale, limitations and proposed correction. Graph view uses labelled edges (`supports`, `contradicts`, `references`); source withdrawal simulation must be labelled. Causal panel shows cause, effect, possible confounders, study design and hypothetical graph.

## Component and folder structure

    frontend/src/
      app/                 # routes, providers
      pages/               # route screens
      components/ui/       # shared primitives
      features/audits/     # upload, progress
      features/reports/    # claim table, receipts, corrections
      features/graphs/     # React Flow nodes and edges
      features/auth/
      lib/api.ts           # HTTP client
      lib/types.ts         # API types
      styles/

Components: AppShell, Sidebar, AuditForm, FileDropzone, JobProgress, VerdictBadge, ClaimTable, EvidenceDrawer, CausalPanel, DependencyGraph, VersionDiff, ErrorState. Use semantic HTML, keyboard navigation, focus indicators and accessible labels. On mobile collapse sidebar and stack cards; allow graph/table scrolling.

## API integration

Use `VITE_API_BASE_URL` and bearer token from auth provider. POST `/api/v1/verify` for text; POST `/api/v1/verify/pdf` for multipart PDF. Response is 202 with job_id/report_id. Poll GET `/api/v1/jobs/{id}` every 2 seconds while active; stop on terminal status or unmount. Fetch GET `/api/v1/reports/{id}` and `/api/v1/graph/{id}`. POST `/api/v1/correct/{id}` and `/api/v1/reverify/{id}` create new jobs. Handle 401, 403, 413, 422, 429 and 5xx. Never store provider keys in browser. See backend.md for contracts.

## State and testing

TanStack Query for server state; local React state for filters and dialogs. Distinguish loading, empty, partial and error states. Mock API only in development with visible demo label. Test form validation, upload failure, polling completion, claim filtering, graph rendering and correction flow. Acceptance: a user can submit a real audit and inspect traceable results without opening developer tools.

## MVP build order

App shell and routes → upload form → API client and job polling → report table/evidence drawer → graph and causal panel → correction/version view → developer console. Prioritize report and graph over landing-page polish.
