import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api, type Report } from '@/lib'
import { Button, Card, CardHeader, CardTitle, CardContent, Badge, LoadingSpinner } from '@/components/ui'
import { Plus, FileText, Clock, CheckCircle, XCircle, AlertTriangle, ChevronRight } from 'lucide-react'
import { formatRelativeTime, cn } from '@/lib/utils'

export function DashboardPage() {
  const { data: reports, isLoading, error, refetch } = useQuery({
    queryKey: ['reports'],
    queryFn: () => api.listReports(),
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-500">Dashboard</h1>
          <p className="text-gray-500 mt-1">Manage and monitor your verification audits</p>
        </div>
        <Link to="/audits/new">
          <Button size="lg"><Plus className="h-4 w-4 mr-2" />New Audit</Button>
        </Link>
      </div>

      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <Card key={i} className="animate-pulse">
              <CardContent className="space-y-4">
                <div className="h-4 bg-warm-100 rounded w-3/4" />
                <div className="h-4 bg-warm-100 rounded w-1/2" />
                <div className="h-4 bg-warm-100 rounded w-1/4" />
              </CardContent>
            </Card>
          ))}
        </div>
      ) : error ? (
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-error-500">Failed to load reports</p>
            <Button variant="secondary" onClick={() => refetch()} className="mt-4">Retry</Button>
          </CardContent>
        </Card>
      ) : reports && reports.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <FileText className="mx-auto h-12 w-12 text-gray-300" />
            <h3 className="mt-4 text-lg font-medium text-charcoal-500">No audits yet</h3>
            <p className="mt-2 text-gray-500">Create your first verification audit</p>
            <Link to="/audits/new">
              <Button className="mt-4"><Plus className="h-4 w-4 mr-2" />New Audit</Button>
            </Link>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {(reports ?? []).map((report) => (
            <ReportCard key={report.report_id} report={report} />
          ))}
        </div>
      )}
    </div>
  )
}

function ReportCard({ report }: { report: Report }) {
  const statusConfig = {
    pass: { icon: CheckCircle, color: 'success', label: 'Pass' },
    review: { icon: AlertTriangle, color: 'warning', label: 'Review' },
    blocked: { icon: XCircle, color: 'error', label: 'Blocked' },
  } as const

  const config = statusConfig[report.release_status]

  return (
    <Link to={`/reports/${report.report_id}`} className="block">
      <Card className="hover:shadow-md transition-shadow cursor-pointer">
        <CardHeader className="pb-2">
          <div className="flex items-start justify-between">
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-charcoal-500 truncate">
                {truncate(report.content, 80)}
              </p>
              <p className="mt-1 text-xs text-gray-500">
                {formatRelativeTime(report.created_at)} • v{report.version}
              </p>
            </div>
            <Badge variant={config.color}>
              <config.icon className="h-3 w-3 mr-1" /> {config.label}
            </Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center gap-4 text-sm text-gray-500">
            <span className="flex items-center gap-1">
              <FileText className="h-3.5 w-3.5" />
              {report.total_claims} claims
            </span>
            <span className="flex items-center gap-1 text-success-600">
              <CheckCircle className="h-3.5 w-3.5" />
              {report.passed_claims} pass
            </span>
            <span className="flex items-center gap-1 text-error-600">
              <XCircle className="h-3.5 w-3.5" />
              {report.failed_claims} fail
            </span>
            {report.review_claims > 0 && (
              <span className="flex items-center gap-1 text-warning-600">
                <AlertTriangle className="h-3.5 w-3.5" />
                {report.review_claims} review
              </span>
            )}
          </div>

          <div className="flex items-center justify-between pt-2 border-t border-border">
            <span className="text-xs text-gray-400">View details</span>
            <ChevronRight className="h-4 w-4 text-gray-400" />
          </div>
        </CardContent>
      </Card>
    </Link>
  )
}

function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength - 3) + '...'
}