import { useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api, type JobStatusResponse } from '@/lib'
import { Card, CardHeader, CardTitle, CardContent, Badge, LoadingSpinner, Button } from '@/components/ui'
import { Loader2, CheckCircle, XCircle, AlertTriangle, ChevronRight, RefreshCw } from 'lucide-react'
import { formatRelativeTime } from '@/lib/utils'

export function AuditRunPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()

  const { data: job, isLoading, error, refetch } = useQuery({
    queryKey: ['job', jobId],
    queryFn: () => api.getJobStatus(jobId!),
    enabled: !!jobId,
    refetchInterval: (query) => {
      const data = query.state.data
      if (!data) return 2000
      return data.status === 'queued' || data.status === 'running' ? 2000 : false
    },
  })

  useEffect(() => {
    if (job && (job.status === 'completed' || job.status === 'failed')) {
      // Stop polling
    }
  }, [job])

  const statusConfig = {
    queued: { icon: Loader2, color: 'neutral' as const, label: 'Queued' },
    running: { icon: Loader2, color: 'warning' as const, label: 'Running' },
    completed: { icon: CheckCircle, color: 'success' as const, label: 'Completed' },
    failed: { icon: XCircle, color: 'error' as const, label: 'Failed' },
  }

  const stageLabels: Record<string, string> = {
    ingesting: 'Ingesting document',
    extracting_claims: 'Extracting claims',
    routing_checks: 'Routing checks',
    running_validators: 'Running validators',
    aggregating: 'Aggregating results',
    persisting: 'Saving results',
    completed: 'Completed',
    failed: 'Failed',
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  if (error) {
    return (
      <Card>
        <CardContent className="py-12 text-center">
          <XCircle className="mx-auto h-12 w-12 text-error-500" />
          <h3 className="mt-4 text-lg font-medium text-charcoal-500">Failed to load job status</h3>
          <Button variant="secondary" onClick={() => refetch()} className="mt-4">
            <RefreshCw className="h-4 w-4 mr-2" />Retry
          </Button>
        </CardContent>
      </Card>
    )
  }

  if (!job) return null

  const config = statusConfig[job.status as keyof typeof statusConfig]

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-charcoal-500">Verification Running</h1>
        <p className="text-gray-500 mt-1">Job ID: {job.job_id.slice(0, 8)}...</p>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Status: {config.label}</CardTitle>
            <Badge variant={config.color}>
              <config.icon className="h-3 w-3 mr-1 animate-spin" />
              {config.label}
            </Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="p-4 rounded-lg bg-warm-50">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-forest-500/10">
                <config.icon className="h-5 w-5 text-forest-600" />
              </div>
              <div>
                <p className="font-medium text-charcoal-500">{stageLabels[job.stage] || job.stage}</p>
                <p className="text-sm text-gray-500">Stage: {job.stage.replace('_', ' ')}</p>
              </div>
            </div>
            {job.error && (
              <div className="mt-3 p-3 rounded-lg bg-error-500/10 text-error-600 text-sm">
                Error: {job.error}
              </div>
            )}
          </div>

          <div className="grid gap-4 sm:grid-cols-3 text-center">
            <div className="p-3 rounded-lg border border-border">
              <p className="text-2xl font-bold text-charcoal-500">{job.status === 'completed' ? 'Done' : job.status === 'running' ? 'Running' : 'Waiting'}</p>
              <p className="text-sm text-gray-500">Status</p>
            </div>
            <div className="p-3 rounded-lg border border-border">
              <p className="text-sm text-gray-500">Created</p>
              <p className="font-medium text-charcoal-500">{formatRelativeTime(job.created_at)}</p>
            </div>
            <div className="p-3 rounded-lg border border-border">
              <p className="text-sm text-gray-500">{job.started_at ? 'Started' : 'Pending'}</p>
              <p className="font-medium text-charcoal-500">{job.started_at ? formatRelativeTime(job.started_at) : '\u2014'}</p>
            </div>
          </div>

          {job.status === 'completed' && (
            <div className="pt-4 border-t border-border">
              <Button className="w-full" size="lg" onClick={() => navigate(`/reports/${job.report_id}`)}>
                <CheckCircle className="h-4 w-4 mr-2" />
                View Report
              </Button>
            </div>
          )}

          {job.status === 'failed' && (
            <div className="pt-4 border-t border-border space-y-2">
              <Button className="w-full" variant="secondary" onClick={() => refetch()}>
                <RefreshCw className="h-4 w-4 mr-2" />
                Retry
              </Button>
              <Button className="w-full" variant="ghost" onClick={() => navigate('/dashboard')}>
                Back to Dashboard
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
