import { createClient } from '@supabase/supabase-js'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

class ApiClient {
  private token: string | null = null

  setToken(token: string | null) {
    this.token = token
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    if (this.token) {
      ;(headers as Record<string, string>)['Authorization'] = `Bearer ${this.token}`
    }

    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    })

    if (!response.ok) {
      let errorData: { error?: { code: string; message: string } } = {}
      try {
        errorData = await response.json()
      } catch {
        // Ignore parse errors
      }

      const error = new Error(
        errorData.error?.message || (typeof (errorData as { detail?: unknown }).detail === "string" ? (errorData as { detail: string }).detail : undefined) || `HTTP ${response.status}: ${response.statusText}`
      ) as Error & { status: number; code?: string }
      error.status = response.status
      error.code = errorData.error?.code
      throw error
    }

    if (response.status === 204) {
      return undefined as T
    }

    return response.json()
  }

  // Auth
  async verifyText(data: { content: string; policy: string; checks: string[] }) {
    return this.request<{ job_id: string; report_id: string; status: string }>('/api/v1/verify', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async verifyPdf(file: File, policy: string, checks: string[]) {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('policy', policy)
    formData.append('checks', checks.join(','))

    const headers: HeadersInit = {}
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    const response = await fetch(`${API_BASE}/api/v1/verify/pdf`, {
      method: 'POST',
      headers,
      body: formData,
    })

    if (!response.ok) {
      let errorData: { error?: { code: string; message: string } } = {}
      try {
        errorData = await response.json()
      } catch {}
      const error = new Error(
        errorData.error?.message || `HTTP ${response.status}`
      ) as Error & { status: number; code?: string }
      error.status = response.status
      error.code = errorData.error?.code
      throw error
    }

    return response.json()
  }

  // Jobs
  async getJobStatus(jobId: string) {
    return this.request<{
      job_id: string
      report_id: string
      status: string
      stage: string
      error?: string
      created_at: string
      started_at?: string
      completed_at?: string
    }>(`/api/v1/jobs/${jobId}`)
  }

  async listReports() { return this.request<import("./types").Report[]>("/api/v1/reports") }
  // Reports
  async getReport(reportId: string) {
    return this.request<any>(`/api/v1/reports/${reportId}`)
  }

  async getClaim(claimId: string) {
    return this.request<any>(`/api/v1/claims/${claimId}`)
  }

  // Graph
  async getGraph(reportId: string) {
    return this.request<{
      report_id: string
      nodes: Array<{
        id: string
        type: 'claim' | 'source'
        label: string
        data: Record<string, any>
      }>
      edges: Array<{
        id: string
        source: string
        target: string
        type: 'supports' | 'contradicts' | 'references'
        data: Record<string, any>
      }>
    }>(`/api/v1/graph/${reportId}`)
  }

  async getCorrections(reportId: string) {
    return this.request<import('./types').CorrectionResponse>(`/api/v1/reports/${reportId}/corrections`)
  }

  async healReport(reportId: string, correctionIds: string[]) {
    return this.request<{ job_id: string; report_id: string; status: string }>(
      `/api/v1/reports/${reportId}/heal`,
      { method: 'POST', body: JSON.stringify({ correction_ids: correctionIds }) }
    )
  }

  // Corrections
  async createCorrection(reportId: string) {
    return this.request<{ job_id: string; report_id: string; status: string }>(
      `/api/v1/correct/${reportId}`,
      { method: 'POST' }
    )
  }

  async reverifyReport(reportId: string) {
    return this.request<{ job_id: string; report_id: string; status: string }>(
      `/api/v1/reverify/${reportId}`,
      { method: 'POST' }
    )
  }

  // API Keys
  async createApiKey(data: { name: string; description?: string; scopes: string[] }) {
    return this.request<any>('/api/v1/api-keys', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async listApiKeys() {
    return this.request<any>('/api/v1/api-keys')
  }

  async revokeApiKey(keyId: string) {
    return this.request<void>(`/api/v1/api-keys/${keyId}`, {
      method: 'DELETE',
    })
  }

  // Health
  async healthCheck() {
    return this.request<{ status: string; version: string; environment: string; database: string }>('/health')
  }
}

export const api = new ApiClient()

// Supabase client for auth
export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL!,
  import.meta.env.VITE_SUPABASE_ANON_KEY!
)

