import { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { api } from '@/lib'
import { Card, CardContent } from '@/components/ui'

export function SelfHealing({ reportId, version }: { reportId: string; version: number }) {
  const navigate = useNavigate()
  const [opened, setOpened] = useState(false)
  const [selected, setSelected] = useState<string[]>([])
  const query = useQuery({
    queryKey: ['corrections', reportId],
    queryFn: () => api.getCorrections(reportId),
    enabled: opened,
    retry: false,
  })
  const proposals = query.data?.corrections ?? []
  const approved = proposals.filter(p => p.applicable && p.replacement !== null && selected.includes(p.id)).map(p => p.id)
  const heal = useMutation({
    mutationFn: () => api.healReport(reportId, approved),
    onSuccess: result => navigate(`/audits/${result.job_id}/run`),
    retry: false,
  })
  const busy = heal.isPending || heal.isSuccess
  return <Card><CardContent>
    <section className="space-y-4 py-3">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div><h2 className="text-xl font-bold">Self-Healing Engine</h2><p className="text-sm">Report version {version}. Review corrections before applying them.</p></div>
        <button className="btn-secondary" disabled={query.isFetching || busy} onClick={() => { setSelected([]); heal.reset(); if (opened) void query.refetch(); else setOpened(true) }}> {query.isFetching ? 'Checking...' : opened ? 'Refresh corrections' : 'Find corrections'} </button>
      </div>
      {opened && query.isFetching && <p role="status">Checking available corrections...</p>}
      {query.isError && <p role="alert" className="text-red-600">{query.error.message}</p>}
      {opened && query.isSuccess && !query.isFetching && <>
        <p className="text-sm">{proposals.filter(p => p.applicable).length} automatic proposals · {proposals.filter(p => !p.applicable).length} manual review issues</p>
        {proposals.length === 0 && <p>No correction proposals available.</p>}
        {proposals.map(p => <div key={p.id} className="rounded-lg border border-border p-4 space-y-2">
          <span className={p.applicable ? 'badge-success' : 'badge-warning'}>{p.applicable ? 'Correction available' : 'Manual review'}</span>
          <p className="text-xs font-semibold">Original claim</p><p className="whitespace-pre-wrap break-words">{p.original}</p>
          {p.applicable && p.replacement !== null && <><p className="text-xs font-semibold">Proposed correction</p><p className="whitespace-pre-wrap break-words text-green-700">{p.replacement}</p></>}
          <p className="text-sm">{p.reason}</p>
          {p.applicable && p.replacement !== null && <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={selected.includes(p.id)} disabled={busy || version >= 3} onChange={e => setSelected(old => e.target.checked ? [...old, p.id] : old.filter(id => id !== p.id))} />Approve this correction</label>}
        </div>)}
        {version >= 3 && <p>Maximum two healing iterations reached.</p>}
        {heal.isError && <p role="alert" className="text-red-600">{heal.error.message}</p>}
        <button className="btn-primary disabled:opacity-50" disabled={busy || approved.length === 0 || version >= 3} onClick={() => heal.mutate()}>{busy ? 'Creating corrected report...' : `Apply ${approved.length} correction(s) & Re-verify`}</button>
        <p className="text-xs">The original report stays unchanged. Approved corrections create a new report and verification job.</p>
      </>}
    </section>
  </CardContent></Card>
}
