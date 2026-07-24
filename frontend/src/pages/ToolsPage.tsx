import { Wrench, Calculator, Search, BarChart3, Database } from 'lucide-react'

interface Tool {
  name: string
  description: string
  tool_type: string
  icon: typeof Wrench
}

const BUILTIN_TOOLS: Tool[] = [
  {
    name: '计算器',
    description: '计算数学表达式，如 2 + 3 * 4',
    tool_type: 'calculator',
    icon: Calculator,
  },
  {
    name: '网络搜索',
    description: '搜索网络获取实时信息',
    tool_type: 'search',
    icon: Search,
  },
  {
    name: '数据分析',
    description: '分析CSV数据文件',
    tool_type: 'data_analysis',
    icon: BarChart3,
  },
  {
    name: '知识库检索',
    description: '从企业知识库中检索相关文档',
    tool_type: 'knowledge',
    icon: Database,
  },
]

export default function ToolsPage() {
  const getToolTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      calculator: '计算器',
      search: '搜索',
      data_analysis: '数据分析',
      knowledge: '知识库',
    }
    return labels[type] || type
  }

  return (
    <div className="h-full overflow-y-auto p-6">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold text-white">工具管理</h1>
          <div className="text-sm text-gray-400">
            共 {BUILTIN_TOOLS.length} 个内置工具
          </div>
        </div>

        <div className="space-y-3">
          {BUILTIN_TOOLS.map((tool) => {
            const Icon = tool.icon
            return (
              <div
                key={tool.name}
                className="bg-gray-800/50 border border-gray-700 rounded-xl p-4 flex items-center gap-4"
              >
                <div className="w-10 h-10 bg-primary-600/20 rounded-lg flex items-center justify-center flex-shrink-0">
                  <Icon size={18} className="text-primary-400" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <h3 className="text-sm font-semibold text-white">{tool.name}</h3>
                    <span className="px-2 py-0.5 bg-gray-700 text-gray-400 text-xs rounded-full">
                      {getToolTypeLabel(tool.tool_type)}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 mt-0.5">{tool.description}</p>
                </div>
                <div className="flex-shrink-0">
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-900/30 text-green-400">
                    ✓ 已启用
                  </span>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
