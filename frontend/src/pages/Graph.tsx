import { useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import ReactFlow, { Background, Controls, MiniMap, MarkerType, useNodesState, type Node, type Edge } from 'reactflow'
import 'reactflow/dist/style.css'
import { api } from '@/lib'

type Relation = 'supports' | 'contradicts' | 'references'
const colors: Record<Relation, string> = { supports: '#16a34a', contradicts: '#dc2626', references: '#ca8a04' }
const labels: Record<Relation, string> = { supports: 'Supports', contradicts: 'Contradicts', references: 'Insufficient evidence' }
function safeUrl(value: unknown) {
  if (typeof value !== 'string') return undefined
  try { const u = new URL(value); return ['https:', 'http:'].includes(u.protocol) ? u.href : undefined } catch { return undefined }
}
function sourceLink(data: { url?: unknown; doi?: unknown }) {
  const doi = typeof data.doi === 'string' ? data.doi.trim() : ''
  return (doi.startsWith('10.') ? safeUrl('https://doi.org/' + encodeURI(doi)) : undefined) || safeUrl(data.url)
}
function EvidenceCanvas({ graph }: { graph: Awaited<ReturnType<typeof api.getGraph>> }) {
  const [filters, setFilters] = useState<Record<Relation, boolean>>({ supports: true, contradicts: true, references: true })
  const [selected, setSelected] = useState<{ kind: 'node' | 'edge'; id: string } | null>(null)
  const initialNodes = useMemo<Node[]>(() => {
    const counts = { claim: 0, source: 0 }
    return graph.nodes.map(n => ({ id: n.id, position: { x: n.type === 'source' ? 0 : 440, y: counts[n.type]++ * 115 }, data: { label: <div title={n.type === 'source' ? sourceLink(n.data) || 'Source URL unavailable' : n.label}><strong>{n.type === 'claim' ? 'Claim' : 'Source'}</strong><div>{n.label.slice(0, 110)}{n.label.length > 110 ? '…' : ''}</div>{n.type === 'source' && <div style={{ color: '#4f46e5', marginTop: 6 }}>{sourceLink(n.data) ? 'Open research source ↗' : 'Source URL unavailable'}</div>}</div> }, style: { cursor: n.type === 'source' && sourceLink(n.data) ? 'pointer' : 'grab', width: 270, fontSize: 12, border: `2px solid ${n.type === 'source' ? '#6366f1' : n.data.status === 'fail' ? '#dc2626' : n.data.status === 'pass' ? '#16a34a' : '#ca8a04'}`, background: '#fff', color: '#172033', borderRadius: 10 } }))
  }, [graph])
  const [nodes, , onNodesChange] = useNodesState(initialNodes)
  const edges = useMemo<Edge[]>(() => graph.edges.filter(e => filters[e.type]).map(e => ({ id: e.id, source: e.source, target: e.target, label: labels[e.type], style: { stroke: colors[e.type], strokeWidth: 2, strokeDasharray: e.type === 'references' ? '5 4' : undefined }, markerEnd: { type: MarkerType.ArrowClosed, color: colors[e.type] } })), [graph, filters])
  const node = selected?.kind === 'node' ? graph.nodes.find(n => n.id === selected.id) : undefined
  const edge = selected?.kind === 'edge' ? graph.edges.find(e => e.id === selected.id) : undefined
  const url = node?.type === 'source' ? sourceLink(node.data) : undefined
  return <div className="space-y-4">
    <div className="flex flex-wrap gap-4">{(Object.keys(labels) as Relation[]).map(r => <label key={r} className="flex items-center gap-2"><input type="checkbox" checked={filters[r]} onChange={e => setFilters(old => ({ ...old, [r]: e.target.checked }))}/><span style={{ color: colors[r] }}>{labels[r]} ({graph.edges.filter(e => e.type === r).length})</span></label>)}</div>
    <p className="text-sm opacity-75">Click a source to open its research page in a new tab. Drag nodes, zoom or select a claim or connection to inspect evidence. Filters hide connections, not claims.</p>
    <div className="rounded-xl border overflow-hidden" style={{ height: 600, background: '#f8fafc' }}>
      <ReactFlow nodes={nodes} edges={edges} onNodesChange={onNodesChange} nodesConnectable={false} onNodeClick={(_, n) => { setSelected({ kind: 'node', id: n.id }); const source = graph.nodes.find(item => item.id === n.id && item.type === 'source'); const link = source ? sourceLink(source.data) : undefined; if (link) window.open(link, '_blank', 'noopener,noreferrer') }} onEdgeClick={(_, e) => setSelected({ kind: 'edge', id: e.id })} onPaneClick={() => setSelected(null)} fitView minZoom={0.05} maxZoom={2}><Background/><Controls showInteractive={false}/><MiniMap pannable zoomable/></ReactFlow>
    </div>
    <section className="border rounded-xl p-4 space-y-2 break-words">
      <h2 className="font-semibold text-lg">Evidence inspector</h2>
      {!node && !edge && <p>Select a node or connection to view details.</p>}
      {node && <><p className="font-medium">{node.data.claim_text || node.label}</p>{node.type === 'claim' ? <><p>Status: {node.data.status}</p><p>Category: {node.data.category}</p></> : <><p>DOI: {node.data.doi || 'Not available'}</p><p>Authors: {Array.isArray(node.data.authors) ? node.data.authors.join(', ') || 'Not available' : 'Not available'}</p><p>Published: {node.data.published_at || 'Not available'}</p>{url && <a className="underline text-indigo-500" href={url} target="_blank" rel="noopener noreferrer">Open research source</a>}{!url && <p>Source URL unavailable.</p>}</>}</>}
      {edge && <><p style={{ color: colors[edge.type] }}>{labels[edge.type]}</p><p>Source: {graph.nodes.find(n => n.id === edge.source)?.label}</p><p>Claim: {graph.nodes.find(n => n.id === edge.target)?.label}</p><h3 className="font-medium">Evidence excerpt</h3><p className="whitespace-pre-wrap">{edge.data.excerpt || 'No excerpt available'}</p><h3 className="font-medium">Limitations</h3><p>{edge.data.limitations || 'No limitations recorded'}</p></>}
    </section>
  </div>
}
export function GraphPage() {
  const { reportId } = useParams()
  const { data, error, isPending, refetch } = useQuery({ queryKey: ['graph', reportId], queryFn: () => api.getGraph(reportId!), enabled: Boolean(reportId) })
  return <div className="space-y-4"><Link className="underline text-indigo-500" to={`/reports/${reportId}`}>Back to report</Link><h1 className="text-2xl font-bold">Evidence Knowledge Graph</h1>{!reportId ? <p>Missing report ID.</p> : error ? <div><p>{error.message}</p><button onClick={() => refetch()} className="border rounded px-3 py-2">Retry</button></div> : isPending || !data ? <p>Loading evidence graph…</p> : !data.nodes.length ? <p>No claims or evidence available yet.</p> : <EvidenceCanvas key={reportId + ':' + data.nodes.map(n => n.id).join(',')} graph={data}/>}</div>
}
