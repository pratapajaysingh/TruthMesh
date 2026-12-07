import { useCallback, useState, DragEvent, ChangeEvent } from 'react'
import { cn } from '@/lib/utils'
import { Upload, FileText, X } from 'lucide-react'

interface FileDropzoneProps {
  onFileSelect: (file: File) => void
  acceptedTypes?: string[]
  maxSizeMB?: number
  disabled?: boolean
  className?: string
}

export function FileDropzone({
  onFileSelect,
  acceptedTypes = ['application/pdf'],
  maxSizeMB = 10,
  disabled = false,
  className,
}: FileDropzoneProps) {
  const [isDragActive, setIsDragActive] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const validateFile = useCallback((file: File): boolean => {
    if (!acceptedTypes.includes(file.type)) {
      setError(`File type not supported. Accepted: ${acceptedTypes.join(', ')}`)
      return false
    }

    const maxSizeBytes = maxSizeMB * 1024 * 1024
    if (file.size > maxSizeBytes) {
      setError(`File size exceeds ${maxSizeMB}MB limit`)
      return false
    }

    setError(null)
    return true
  }, [acceptedTypes, maxSizeMB])

  const handleDrag = useCallback((e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    if (!disabled) {
      setIsDragActive(e.type === 'dragenter' || e.type === 'dragover')
    }
  }, [disabled])

  const handleDrop = useCallback((e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragActive(false)

    if (disabled) return

    const file = e.dataTransfer.files[0]
    if (file && validateFile(file)) {
      onFileSelect(file)
    }
  }, [disabled, onFileSelect, validateFile])

  const handleChange = useCallback((e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file && validateFile(file)) {
      onFileSelect(file)
    }
    e.target.value = ''
  }, [validateFile, onFileSelect])

  const removeFile = useCallback(() => {
    setError(null)
  }, [])

  return (
    <div className="relative">
      <div
        className={cn(
          'relative border-2 border-dashed rounded-xl p-8 text-center transition-all',
          'cursor-pointer',
          isDragActive && !disabled && 'border-forest-500 bg-forest-500/5',
          disabled && 'opacity-50 cursor-not-allowed',
          !isDragActive && !disabled && 'border-border hover:border-forest-400',
          className
        )}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        role="button"
        tabIndex={disabled ? -1 : 0}
        onKeyDown={(e) => {
          if ((e.key === 'Enter' || e.key === ' ') && !disabled) {
            e.preventDefault()
            document.getElementById('file-input')?.click()
          }
        }}
      >
        <input
          id="file-input"
          type="file"
          accept={acceptedTypes.join(',')}
          onChange={handleChange}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
          disabled={disabled}
          aria-label="Upload PDF file"
        />

        <Upload className="mx-auto h-12 w-12 text-gray-400" />
        <p className="mt-4 text-lg font-medium text-charcoal-500">
          {isDragActive ? 'Drop the PDF here' : 'Drag & drop a PDF, or click to browse'}
        </p>
        <p className="mt-1 text-sm text-gray-500">
          Up to {maxSizeMB}MB • PDF only
        </p>

        {error && (
          <p className="mt-3 text-sm text-error-500" role="alert">
            {error}
          </p>
        )}
      </div>
    </div>
  )
}