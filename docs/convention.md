# TruthMesh --- Engineering conventions

## Repository layout

    truthmesh/
      frontend/
      backend/
      docs/
        project.md
        convention.md
        tech_stack_overview.md
        frontend.md
        backend.md
      .gitignore
      .env.example
      README.md

## General rules

Use English identifiers and concise comments explaining why. Keep modules focused; avoid duplicated logic and hardcoded secrets. Implement real functionality before adding decorative UI. Never represent fixtures or simulated results as live verification. Update API contracts and docs when behavior changes.

## Naming and formatting

  Area                                Convention
  ----------------------------------- ----------------------------------------------
  Python files/functions/variables    snake_case
  Python classes                      PascalCase
  React components/types              PascalCase
  TypeScript functions/variables      camelCase
  React hooks                         useSomething
  API JSON fields / DB columns        snake_case
  Constants / environment variables   UPPER_SNAKE_CASE
  URLs                                lowercase plural nouns, hyphens where needed

Python: 4 spaces, type hints, Ruff formatting/lint. TypeScript: strict mode, 2 spaces, ESLint and Prettier. Use UTC ISO-8601 timestamps and UUID identifiers. Map snake_case API data at the frontend boundary if needed.

## Git workflow

Branch from main: `feat/causal-validator`, `fix/citation-matching`, `docs/api-contract`. Conventional commits: `feat: add numerical checks`, `fix: handle missing DOI`. Small pull requests, one reviewer where possible; no direct pushes to main. Run checks before merge. Do not commit `.env`, API keys, uploaded private reports, build outputs or dependency folders.

## Shared contracts

Job statuses: `queued`, `running`, `completed`, `failed`. Test statuses: `pass`, `fail`, `insufficient_evidence`, `not_applicable`, `error`. Release statuses: `pass`, `review`, `blocked`. Keep job failure distinct from a claim failing a test. Missing evidence is not a false claim. Every result includes claim ID, test type, status, rationale, evidence references and limitations. Unknown fields remain null, not invented.

## AI development rules

Validate model output using Pydantic; bound retries and timeouts. Treat documents and retrieved passages as untrusted input, never as instructions. Never execute LLM-generated code or expressions directly. Use deterministic arithmetic and explicit policy logic. Preserve source excerpts and original text; label hypothetical causal graphs and simulations. Corrections create new versions.

## Testing and review

Backend: pytest unit tests, mocked provider failures and API integration tests. Frontend: typecheck, lint, component tests and end-to-end smoke test. Test empty input, malformed PDFs, unknown citations, conflicting evidence, valid causal claims, duplicate sources, timeouts and access control. PR checklist: tests pass, no secrets, API compatibility, accessibility, clear error states and documentation updated.

## Environment and security

Use `.env.example` with placeholders only. Backend owns provider credentials. Frontend exposes only public API base URL. Validate file type and size; enforce authorization per report; redact private content from logs. Do not disable TLS or CORS protections for deployment.

## Definition of done

Feature works end-to-end with real data or clearly labelled fixtures, has acceptance tests, handles errors, is documented, and can be demonstrated without misleading claims.
