# TruthMesh AI --- Project specification

**PS-05: AgentForge \| Proposed MVP \| Version 1.0**

## Vision

TruthMesh is a programmable verification gateway for AI-generated research: CI/CD for research claims. It accepts a report, extracts claims, tests them against evidence and deterministic rules, and returns an auditable release decision. It is not a truth oracle or a general research chatbot.

## Problem and users

AI-generated reports can contain invented references, unsupported statements, arithmetic errors, exaggerated conclusions, outdated evidence and correlation--causation mistakes. Multiple citations may repeat the same source. Researchers, AI developers and enterprise teams need a repeatable way to detect these problems before publication.

## End-to-end workflow

1.  Submit pasted text or a text-based PDF through the dashboard or API.
2.  Extract atomic claims, preserving original wording and document location.
3.  Route claims to applicable validators; retrieve source metadata and accessible evidence.
4.  Store each test result with rationale, evidence and limitations.
5.  Aggregate results into PASS, REVIEW or BLOCKED using explicit policy rules.
6.  Display claim details, source relationships and proposed corrections.
7.  Create a revised version and rerun tests; preserve the original and audit history.

## Feature requirements

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Feature                 MVP behavior                                                                                               Acceptance criterion
  ----------------------- ---------------------------------------------------------------------------------------------------------- -------------------------------------------------------------------------------------------------
  Claim extraction        Split report into factual, numerical and causal claims                                                     Each claim maps to a source text span

  Citation validator      Resolve DOI or match title/author/year                                                                     Distinguish found, mismatch and unverified; never equate missing search result with fabrication

  Evidence validator      Compare claim to retrieved passages                                                                        Show passage, source and support/contradiction/insufficient verdict

  Numerical validator     Check explicit ratios, percentages and arithmetic                                                          200/1000 reported as 40% fails with computed 20%

  Causal validator        Flag unsupported causal reasoning, possible confounders and reverse causality; basic study-design checks   Ice cream/drowning example flagged without claiming causality proved

  Source independence     Deduplicate DOI, normalized URL and exact content hash                                                     Five copies of same identified source count once

  Adversarial agent       Retrieve plausible contradictory evidence                                                                  Display counterevidence or explicit retrieval limitation

  Dependency graph        Link sources to claims                                                                                     Simulated source withdrawal flags dependent claims for review

  Self-healing            Suggest evidence-backed edits, maximum two retest attempts                                                 Preserve original and revised versions; unresolved claims remain flagged

  Gateway API             Submit and retrieve verification jobs                                                                      External script can submit and poll a real job

  Evidence receipt        Record method, source, verdict, time and limitations                                                       User can inspect why a test passed or failed
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

## Causal validator: deliberately basic

Extract cause, effect, causal wording, supplied evidence and study design (including unknown). Detect correlation-only reasoning, possible confounders, reverse direction and temporal inconsistencies. Generate a hypothetical graph and qualified correction. Do not infer actual causal effects or reject observational studies automatically. DoWhy/EconML and statistical causal inference are out of MVP.

## Example

Input: "200 of 1,000 students represent 40%. Ice cream causes drowning because both increase in summer." Numerical test returns FAIL (20%); causal test flags unsupported inference and possible seasonal confounding. The underlying observations still require evidence. The gateway blocks release for the arithmetic failure and suggests a correction; it never silently publishes.

## MVP boundary and priorities

P0: ingestion, extraction, citation/evidence/numerical/basic causal checks, report dashboard, graph and API. P1: source deduplication, adversarial retrieval, correction/retest and evidence receipts. If time is short, complete P0 before P1. Future: continuous source monitoring, advanced provenance, SDK, custom policies, statistical causality and scanned PDF OCR.

## Evaluation and demo

Build a manually labelled set of 30--50 claims covering valid, incorrect and insufficient evidence cases. Measure precision, recall, F1, false positives, latency and cost; report actual results only. Demo a flawed report, claim-level results, corrections, graph impact simulation and external API call. Compare LLM-only against hybrid checks if time permits.

## Delivery assumptions

Proposed 48-hour hackathon, four members: frontend; API/database; agents/retrieval; numerical/graph/testing. Hours 0--4 contracts; 4--12 ingestion/UI; 12--22 validators; 22--30 integration; 30--38 differentiators; 38--48 testing and demo. Official PS requirements and team capacity must be confirmed. No feature is claimed implemented yet.

## Non-goals

No guarantee of truth, fabricated citations, automatic publication, unsupported accuracy claims, or world-first claims. Treat source text as untrusted data. Human review remains necessary for critical decisions.
