import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, FileText, X, Loader2 } from 'lucide-react'
import toast from 'react-hot-toast'
import { extractFile } from '../../utils/api'
import { cn } from '../../utils/helpers'

interface Props {
  label: string
  value: string
  onChange: (text: string) => void
  placeholder?: string
}

export function FileDropzone({ label, value, onChange, placeholder }: Props) {
  const [loading, setLoading] = useState(false)
  const [fileName, setFileName] = useState<string | null>(null)

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      const file = acceptedFiles[0]
      if (!file) return
      setLoading(true)
      setFileName(file.name)
      try {
        const result = await extractFile(file)
        onChange(result.text)
        toast.success(`Extracted ${result.word_count.toLocaleString()} words from ${file.name}`)
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'Extraction failed'
        toast.error(msg)
        setFileName(null)
      } finally {
        setLoading(false)
      }
    },
    [onChange]
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    disabled: loading,
  })

  const clearFile = (e: React.MouseEvent) => {
    e.stopPropagation()
    onChange('')
    setFileName(null)
  }

  return (
    <div className="flex flex-col gap-2">
      <label className="text-sm font-semibold text-slate-700 dark:text-slate-300">{label}</label>

      {/* Drop zone */}
      <div
        {...getRootProps()}
        className={cn(
          'relative border-2 border-dashed rounded-xl p-3 cursor-pointer transition-all duration-200',
          isDragActive
            ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20'
            : 'border-slate-200 dark:border-slate-600 hover:border-indigo-400 dark:hover:border-indigo-500 hover:bg-slate-50 dark:hover:bg-slate-800/50'
        )}
      >
        <input {...getInputProps()} />
        <div className="flex items-center gap-3">
          <div className="flex-shrink-0 w-9 h-9 rounded-lg bg-slate-100 dark:bg-slate-700 flex items-center justify-center">
            {loading ? (
              <Loader2 size={16} className="text-indigo-500 animate-spin" />
            ) : fileName ? (
              <FileText size={16} className="text-indigo-500" />
            ) : (
              <Upload size={16} className="text-slate-400" />
            )}
          </div>
          <div className="flex-1 min-w-0">
            {fileName ? (
              <p className="text-sm text-slate-700 dark:text-slate-200 font-medium truncate">{fileName}</p>
            ) : (
              <p className="text-sm text-slate-500 dark:text-slate-400">
                {isDragActive ? 'Drop file here…' : 'Drop PDF / DOCX / TXT or click to browse'}
              </p>
            )}
          </div>
          {fileName && !loading && (
            <button
              onClick={clearFile}
              className="flex-shrink-0 p-1 rounded-md hover:bg-red-50 dark:hover:bg-red-900/20 text-slate-400 hover:text-red-500 transition-colors"
              aria-label="Clear file"
            >
              <X size={14} />
            </button>
          )}
        </div>
      </div>

      {/* Text area */}
      <div className="relative">
        <textarea
          className="textarea-base h-52 font-mono text-xs"
          placeholder={placeholder ?? 'Or paste text directly…'}
          value={value}
          onChange={(e) => { onChange(e.target.value); setFileName(null) }}
          aria-label={label}
        />
        <AnimatePresence>
          {value && (
            <motion.button
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              onClick={() => { onChange(''); setFileName(null) }}
              className="absolute top-2 right-2 p-1 rounded-md bg-white dark:bg-slate-700 text-slate-400 hover:text-red-500 border border-slate-200 dark:border-slate-600 shadow-sm"
              aria-label="Clear text"
            >
              <X size={12} />
            </motion.button>
          )}
        </AnimatePresence>
      </div>

      {value && (
        <p className="text-xs text-slate-400 dark:text-slate-500">
          {value.split(/\s+/).filter(Boolean).length.toLocaleString()} words
        </p>
      )}
    </div>
  )
}
