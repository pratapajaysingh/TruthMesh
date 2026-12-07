import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { api } from '@/lib'
import { Button, Textarea, Card, CardHeader, CardTitle, CardDescription, CardContent, FileDropzone, Badge } from '@/components/ui'
import { FileText, Send, ChevronRight, CheckCircle, AlertTriangle } from 'lucide-react'
import { cn } from '@/lib/utils'

const CHECK_OPTIONS = [
  { id: 'citation', name: 'Citation Check', desc: 'Verify DOIs and reference metadata' },
  { id: 'numerical', name: 'Numerical Check', desc: 'Validate arithmetic and percentages' },
  { id: 'evidence', name: 'Evidence Check', desc: 'Compare claims against source excerpts' },
  { id: 'causal', name: 'Causal Check', desc: 'Flag unsupported causal reasoning' },
  { id: 'deduplication', name: 'Source Deduplication', desc: 'Detect duplicate sources' },
]

const POLICY_OPTIONS = [
  { id: 'academic', name: 'Academic', desc: 'Standard academic verification' },
  { id: 'strict', name: 'Strict', desc: 'Higher evidence threshold' },
  { id: 'lenient', name: 'Lenient', desc: 'Lower evidence threshold' },
]

export function NewAuditPage() {
  const navigate = useNavigate()
  const [inputType, setInputType] = useState<'text' | 'pdf'>('text')
  const [content, setContent] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [policy, setPolicy] = useState('academic')
  const [selectedChecks, setSelectedChecks] = useState<string[]>(['citation', 'numerical', 'evidence', 'causal'])
  const [error, setError] = useState('')

  const submitMutation = useMutation({
    mutationFn: async () => {
      if (inputType === 'text') {
        return api.verifyText({ content, policy, checks: selectedChecks })
      } else {
        if (!file) throw new Error('No file selected')
        return api.verifyPdf(file, policy, selectedChecks)
      }
    },
    onSuccess: (data) => {
      navigate(`/audits/${data.job_id}/run`)
    },
    onError: (err: Error & { status?: number; code?: string }) => {
      setError(err.message || 'Failed to start verification')
    },
  })

  const handleTextChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setContent(e.target.value)
    setError('')
  }

  const handleFileSelect = (selectedFile: File) => {
    setFile(selectedFile)
    setError('')
  }

  const handleCheckToggle = (checkId: string) => {
    setSelectedChecks((prev) =>
      prev.includes(checkId)
        ? prev.filter((c) => c !== checkId)
        : [...prev, checkId]
    )
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (inputType === 'text' && !content.trim()) {
      setError('Please enter some text to verify')
      return
    }
    if (inputType === 'pdf' && !file) {
      setError('Please select a PDF file')
      return
    }
    if (selectedChecks.length === 0) {
      setError('Please select at least one check')
      return
    }
    submitMutation.mutate()
  }

  return (
    <div className='max-w-3xl mx-auto space-y-6'>
      <div>
        <h1 className='text-2xl font-bold text-charcoal-500'>New Audit</h1>
        <p className='text-gray-500 mt-1'>Submit text or PDF for verification</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Input</CardTitle>
          <CardDescription>Choose input type and provide content to verify</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className='space-y-6'>
            <div className='flex gap-2 bg-warm-100 p-1 rounded-lg' role='tablist'>
              <button
                type='button'
                role='tab'
                aria-selected={inputType === 'text'}
                onClick={() => { setInputType('text'); setFile(null); setError('') }}
                className={cn(
                  'flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors',
                  inputType === 'text'
                    ? 'bg-surface text-charcoal-500 shadow-sm'
                    : 'text-gray-600 hover:text-charcoal-500'
                )}
              >
                <FileText className='h-4 w-4 mr-2 inline' /> Text
              </button>
              <button
                type='button'
                role='tab'
                aria-selected={inputType === 'pdf'}
                onClick={() => { setInputType('pdf'); setContent(''); setError('') }}
                className={cn(
                  'flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors',
                  inputType === 'pdf'
                    ? 'bg-surface text-charcoal-500 shadow-sm'
                    : 'text-gray-600 hover:text-charcoal-500'
                )}
              >
                PDF
              </button>
            </div>

            {inputType === 'text' && (
              <Textarea
                label='Content'
                value={content}
                onChange={handleTextChange}
                placeholder='Paste your research text here...'
                rows={10}
                error={error}
                helperText={`${content.length} / 500,000 characters`}
              />
            )}

            {inputType === 'pdf' && (
              <FileDropzone
                onFileSelect={handleFileSelect}
                acceptedTypes={['application/pdf']}
                maxSizeMB={10}
                disabled={submitMutation.isPending}
              />
            )}

            {error && (
              <div className='p-3 rounded-lg bg-error-500/10 text-error-600 text-sm' role='alert'>
                {error}
              </div>
            )}

            <div>
              <label className='label'>Policy</label>
              <select
                value={policy}
                onChange={(e) => setPolicy(e.target.value)}
                className='input'
                disabled={submitMutation.isPending}
              >
                {POLICY_OPTIONS.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
              <p className='mt-1 text-sm text-gray-500'>
                {POLICY_OPTIONS.find(p => p.id === policy)?.desc}
              </p>
            </div>

            <div>
              <label className='label'>Checks to Run</label>
              <div className='grid gap-2 sm:grid-cols-2'>
                {CHECK_OPTIONS.map((check) => (
                  <label
                    key={check.id}
                    className={cn(
                      'flex items-start gap-3 p-3 rounded-lg border transition-all cursor-pointer',
                      selectedChecks.includes(check.id)
                        ? 'border-forest-500 bg-forest-500/5'
                        : 'border-border hover:border-forest-300'
                    )}
                  >
                    <input
                      type='checkbox'
                      checked={selectedChecks.includes(check.id)}
                      onChange={() => handleCheckToggle(check.id)}
                      className='mt-1 h-4 w-4 rounded border-border text-forest-500 focus:ring-forest-500'
                      disabled={submitMutation.isPending}
                    />
                    <div className='flex-1'>
                      <p className='font-medium text-charcoal-500'>{check.name}</p>
                      <p className='text-sm text-gray-500'>{check.desc}</p>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            <Button
              type='submit'
              className='w-full'
              size='lg'
              loading={submitMutation.isPending}
              disabled={submitMutation.isPending}
            >
              <Send className='h-4 w-4 mr-2' />
              Start Verification
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card className='border-warning-200 bg-warning-500/5'>
        <CardContent className='pt-0'>
          <div className='flex items-start gap-3'>
            <AlertTriangle className='h-5 w-5 text-warning-500 flex-shrink-0 mt-0.5' />
            <div className='text-sm text-gray-600 space-y-1'>
              <p className='font-medium text-warning-600'>Limits</p>
              <p>� Text: 500,000 characters max</p>
              <p>� PDF: 10 MB, 50 pages max</p>
              <p>� Claims: 50 per job max</p>
              <p>� Results are async - you'll be redirected to monitor progress</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
