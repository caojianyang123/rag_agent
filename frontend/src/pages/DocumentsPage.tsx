import { useState, useEffect, useRef } from 'react'
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { documentsAPI } from '../api'
import toast from 'react-hot-toast'

interface Document {
  id: number
  filename: string
  created_at: string
}

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([])
  const [uploading, setUploading] = useState(false)
  const [dragOver, setDragOver] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const loadDocs = () => {
    documentsAPI.list().then((res) => setDocuments(res.data)).catch(() => {})
  }

  useEffect(() => {
    loadDocs()
  }, [])

  const handleUpload = async (file: File) => {
    const allowed = ['.txt', '.md', '.pdf']
    const ext = '.' + file.name.split('.').pop()?.toLowerCase()
    if (!allowed.includes(ext)) {
      toast.error(`不支持的文件类型，仅支持: ${allowed.join(', ')}`)
      return
    }

    setUploading(true)
    try {
      const { data } = await documentsAPI.upload(file)
      toast.success(data.message)
      loadDocs()
    } catch (err: any) {
      toast.error(err.response?.data?.detail || '上传失败')
    } finally {
      setUploading(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file) handleUpload(file)
  }

  return (
    <div className="h-full overflow-y-auto p-6">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-2xl font-bold text-white mb-6">文档管理</h1>

        {/* Upload area */}
        <div
          onDragOver={(e) => {
            e.preventDefault()
            setDragOver(true)
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors mb-8 ${
            dragOver
              ? 'border-primary-500 bg-primary-600/5'
              : 'border-gray-700 hover:border-gray-600 bg-gray-800/30'
          }`}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".txt,.md,.pdf"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0]
              if (file) handleUpload(file)
              e.target.value = ''
            }}
          />
          {uploading ? (
            <Loader2 size={40} className="mx-auto text-primary-400 animate-spin mb-3" />
          ) : (
            <Upload size={40} className="mx-auto text-gray-500 mb-3" />
          )}
          <p className="text-gray-400 text-sm">
            {uploading ? '正在上传并处理文档...' : '拖拽文件到此处，或点击选择文件'}
          </p>
          <p className="text-gray-600 text-xs mt-2">支持 .txt、.md、.pdf 格式</p>
        </div>

        {/* Document list */}
        <div className="bg-gray-800/50 border border-gray-700 rounded-xl overflow-hidden">
          <div className="px-5 py-3 border-b border-gray-700 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">已上传文档</h2>
            <span className="text-xs text-gray-500">{documents.length} 个文件</span>
          </div>

          {documents.length === 0 ? (
            <div className="py-12 text-center text-gray-500 text-sm">
              <FileText size={32} className="mx-auto mb-2 opacity-30" />
              暂无文档，请上传文件开始构建知识库
            </div>
          ) : (
            <div className="divide-y divide-gray-700">
              {documents.map((doc) => (
                <div
                  key={doc.id}
                  className="flex items-center gap-3 px-5 py-3 hover:bg-gray-700/30 transition-colors"
                >
                  <FileText size={18} className="text-primary-400 flex-shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-white truncate">{doc.filename}</p>
                    <p className="text-xs text-gray-500">
                      {new Date(doc.created_at).toLocaleString('zh-CN')}
                    </p>
                  </div>
                  <CheckCircle size={16} className="text-green-500 flex-shrink-0" />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
