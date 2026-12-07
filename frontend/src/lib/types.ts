export type UUID = string

export type JobStatus = 'queued' | 'running' | 'completed' | 'failed'
export type JobStage =
  | 'ingesting'
  | 'extracting_claims'
  | 'routing_checks'
  | 'running_validators'
  | 'aggregating'
  | 'persisting'
  | 'completed'
  | 'failed'

export type ReleaseStatus = 'pass' | 'review' | 'blocked'
export type ClaimCategory = 'factual' | 'numerical' | 'causal' | 'citation'
export type ClaimStatus = 'pass' | 'fail' | 'review' | 'insufficient_evidence'
export type TestType = 'citation' | 'numerical' | 'evidence' | 'causal' | 'deduplication'
export type TestStatus = 'pass' | 'fail' | 'insufficient_evidence' | 'not_applicable' | 'error'
export type EvidenceRelationship = 'supports' | 'contradicts' | 'insufficient'

export interface JobStatusResponse {
  job_id: UUID
  report_id: UUID
  status: JobStatus
  stage: JobStage
  error?: string
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface TestResult {
  test_id: UUID
  test_type: TestType
  status: TestStatus
  rationale: string
  details: Record<string, any>
  evidence_ids: UUID[]
  created_at: string
}

export interface Evidence {
  evidence_id: UUID
  source_id: UUID
  excerpt: string
  relationship: EvidenceRelationship
  limitations?: string
}

export interface Claim {
  claim_id: UUID
  claim_text: string
  category: ClaimCategory
  page?: number
  span_start?: number
  span_end?: number
  status: ClaimStatus
  tests: TestResult[]
  evidence: Evidence[]
}

export interface Source {
  source_id: UUID
  doi?: string
  canonical_url?: string
  title?: string
  authors: string[]
  published_at?: string
}

export interface Report {
  report_id: UUID
  version: number
  content: string
  policy: string
  release_status: ReleaseStatus
  created_at: string
  updated_at: string
  claims: Claim[]
  sources: Source[]
  total_claims: number
  passed_claims: number
  failed_claims: number
  review_claims: number
}

export interface GraphNode {
  id: string
  type: 'claim' | 'source'
  label: string
  data: Record<string, any>
}

export interface GraphEdge {
  id: string
  source: string
  target: string
  type: 'supports' | 'contradicts' | 'references'
  data: Record<string, any>
}

export interface GraphResponse {
  report_id: UUID
  nodes: GraphNode[]
  edges: GraphEdge[]
}

export interface APIKey {
  key_id: UUID
  name: string
  description?: string
  scopes: string[]
  prefix: string
  plain_key?: string
  created_at: string
  revoked_at?: string
}

export interface APIKeyListResponse {
  keys: APIKey[]
}

// Error types
export interface ApiError {
  error: {
    code: string
    message: string
    details?: Record<string, any>
  }
}

export function isApiError(error: unknown): error is ApiError {
  return (
    typeof error === 'object' &&
    error !== null &&
    'error' in error &&
    typeof (error as ApiError).error === 'object'
  )
}


export interface CorrectionProposal {
  id: UUID
  claim_id: UUID
  original: string
  replacement: string | null
  start: number | null
  end: number | null
  reason: string
  applicable: boolean
}
export interface CorrectionResponse {
  report_id: UUID
  version: number
  corrections: CorrectionProposal[]
}
