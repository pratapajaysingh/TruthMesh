# TruthMesh --- Backend specification

## Architecture

FastAPI validates requests and authorization, persists jobs and invokes a bounded LangGraph workflow. Use a separate lightweight worker with persisted job state for MVP; recover or mark interrupted jobs failed on restart. PostgreSQL is the source of truth. External services are adapters with timeouts, retries and cached metadata.

## Folder structure

    backend/
      app/
        main.py
        api/routes/         # verify, jobs, reports, graph
        core/               # settings, auth, logging
        schemas/            # Pydantic contracts
        models/             # SQLAlchemy models
        agents/             # extraction, evidence, causal, critic
        validators/         # citation, numerical, deduplication
        providers/          # Gemini, Crossref, OpenAlex
        services/           # ingestion, policy, graph, corrections
        workflows/          # LangGraph state and nodes
        worker.py
      migrations/
      tests/
      requirements.txt
      .env.example

## Workflow and validators

1.  Ingest text or extract text from PDF; retain page/span metadata. Reject unsupported/scanned files with clear message (OCR out of scope).
2.  Extract atomic claims using structured LLM output. Validate schema and original spans; classify factual, numerical, causal and citation claims.
3.  Route only applicable tests. Retrieve DOI/title metadata and accessible excerpts. Parallelize independent checks with bounded concurrency.
4.  Citation: DOI exact match or title/author/year comparison. Missing match is insufficient evidence, not proof of fabrication.
5.  Evidence: compare claim with actual excerpts; record supports/contradicts/insufficient. Critic searches for contrary evidence; never invent a quote.
6.  Numerical: parse explicit operands, units and reported result into typed fields. Compute with Decimal and explicit operation allowlist; never eval model output. Compare with stated rounding tolerance; missing operands → insufficient evidence.
7.  Causal: extract cause/effect, evidence type, study design and temporal order (unknown allowed). Flag correlation-only causal inference, possible reverse causality and confounders. Do not automatically reject observational studies. Hypotheses are labelled, not proven causal links. No DoWhy/EconML in MVP.
8.  Source independence: normalize DOI/URL and hash exact text; cluster matching records. Similarity alone does not establish copying.
9.  Aggregate policy and persist audit. Corrections preserve original content, propose evidence-backed edits and rerun at most twice; unresolved items stay review/blocked.

## Decision policy

Test status: pass, fail, insufficient_evidence, not_applicable, error. Claim status: fail if any applicable test fails; review if any required test is insufficient/error or none ran; otherwise pass. Release blocked if any claim fails; review if any claim requires review or no claims extracted; pass only if all claims pass required checks. Pass means passed configured checks, not guaranteed truth. Job status is separate: queued/running/completed/failed.

## API contract

All endpoints require authenticated user or scoped API token except health. IDs are UUIDs. Ownership checked on every read/write.

  -----------------------------------------------------------------------------------------------
  Method                  Path                    Response
  ----------------------- ----------------------- -----------------------------------------------
  GET                     /health                 200 health status

  POST                    /api/v1/verify          202 job_id, report_id, status

  POST                    /api/v1/verify/pdf      202 multipart file + policy/checks

  GET                     /api/v1/jobs/{id}       Job status, stage, report_id, error

  GET                     /api/v1/reports/{id}    Report version, claims, tests, release_status

  GET                     /api/v1/claims/{id}     Claim, evidence and test results

  GET                     /api/v1/graph/{id}      Nodes and edges for report

  POST                    /api/v1/correct/{id}    202 new version job

  POST                    /api/v1/reverify/{id}   202 new audit job
  -----------------------------------------------------------------------------------------------

Example request:

``` json
{"content":"200 out of 1000 represents 40%.","policy":"academic","checks":["numerical","citation","evidence","causal"]}
```

Example completed report fragment (illustrative):

``` json
{"release_status":"blocked","claims":[{"claim_id":"example-id","claim_text":"200 out of 1000 represents 40%.","status":"fail","tests":[{"test_type":"numerical","status":"fail","rationale":"Computed 20%, reported 40%.","evidence_ids":[],"limitations":"Underlying counts not independently verified."}]}]}
```

Production IDs must be UUIDs. Standard error shape: `{"error":{"code":"INVALID_INPUT","message":"..."}}`. Use 401/403 for auth, 404 missing, 413 size limit, 422 validation, 429 quota, 503 provider unavailable where appropriate. Partial provider failures should be recorded per test.

## Database model

  ----------------------------------------------------------------------------------------------------------------------------------------
  Table                               Fields (key subset)
  ----------------------------------- ----------------------------------------------------------------------------------------------------
  users                               id, auth_subject, email, created_at

  reports                             id, user_id FK, parent_report_id FK nullable, version, content, policy, release_status, created_at

  jobs                                id, report_id FK, status, stage, error, timestamps

  claims                              id, report_id FK, claim_text, category, page, span_start, span_end, status

  sources                             id, doi, canonical_url, title, authors, published_at, retrieved_at, content_hash

  evidence                            id, claim_id FK, source_id FK, excerpt, relationship, limitations

  test_results                        id, claim_id FK, test_type, status, rationale, details JSONB, evidence_ids JSONB, created_at

  api_keys                            id, user_id FK, key_hash, scopes, revoked_at
  ----------------------------------------------------------------------------------------------------------------------------------------

Reports have many claims/jobs; claims have many tests/evidence; sources link to claims via evidence. Index foreign keys and normalized DOI/URL; use migrations. Evidence IDs in test JSON must be validated against the claim's evidence. Use immutable version records and transaction boundaries.

## Graph and correction

Graph nodes use stable IDs and type source/claim; edges carry evidence relationship. Build adjacency lists with NetworkX. On simulated source withdrawal, traverse dependent claims, mark review and check alternative evidence; do not assert all affected claims are false. Correction jobs create a child report version, preserve original, record changes and rerun checks. Evidence receipt includes timestamp, method, source and limitations; optional hash detects changes only when compared against a trusted stored digest.

## Security and reliability

Verify JWT signature, issuer, audience and expiry; hash API tokens and scope them. Restrict CORS, rate limit, cap input (proposed 10 MB PDF / 50 pages / 50 claims per job), validate actual file type, clean temporary files, block arbitrary URL fetching or enforce SSRF protections. Treat retrieved text as untrusted and isolate from system instructions. No arbitrary code execution. Use bounded retries, provider timeouts and redacted structured logs. Avoid logging private documents. Store credentials server-side. Document retention and deletion before production.

## Testing and implementation order

Unit tests: arithmetic, unknown values, causal examples, DOI mismatch, deduplication, policy and graph traversal. Integration: real API job lifecycle with mocked providers, provider timeout, ownership, correction versioning. Smoke test real provider calls with non-sensitive fixtures. Build schemas/DB → ingestion/jobs → extraction → validators → policy/report → graph → corrections → external API demo. Measure actual performance; do not claim untested accuracy.
