import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api, type Report } from '@/lib'
import { Card, CardContent } from '@/components/ui'
import { SelfHealing } from '@/components/SelfHealing'
export function ReportDetailPage() {
 const {reportId}=useParams(); const {data,error,isLoading}=useQuery<Report>({queryKey:['report',reportId],queryFn:()=>api.getReport(reportId!),enabled:!!reportId});
 if(isLoading)return <p>Loading...</p>; if(error)return <p>{error.message}</p>; if(!data)return null;
 return <div className="space-y-4"><h1 className="text-2xl font-bold">Verification report — {data.release_status}</h1><Link to={`/reports/${reportId}/graph`}>View evidence graph</Link><p>{data.total_claims} claims · {data.failed_claims} failed · {data.review_claims} need review</p><SelfHealing key={data.report_id} reportId={data.report_id} version={data.version} />{data.claims.map(c=><Card key={c.claim_id}><CardContent><h2 className="font-bold">{c.claim_text}</h2><p>{c.status}</p>{c.tests.map(t=><div key={t.test_id} className="border-t py-3"><strong>{t.test_type}: {t.status}</strong><p>{t.rationale}</p><pre className="whitespace-pre-wrap text-xs">{JSON.stringify(t.details,null,2)}</pre></div>)}{c.evidence.map(e=><p key={e.evidence_id}>{e.relationship}: {e.excerpt}</p>)}</CardContent></Card>)}{data.sources.map(s=><p key={s.source_id}>{s.title} — {s.canonical_url}</p>)}</div>
}

