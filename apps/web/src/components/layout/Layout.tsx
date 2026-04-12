import { useState, useEffect } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import { useModelStore } from '@/stores/modelStore'
import { motion, AnimatePresence } from 'framer-motion'
import { LayoutDashboard, PenTool, Layers, Sliders, Settings, LogOut, Menu, X, Cpu, RefreshCw } from 'lucide-react'

const navItems = [
  { path: '/', label: 'Dashboard', icon: <LayoutDashboard size={20} /> },
  { path: '/studio', label: 'Design Studio', icon: <PenTool size={20} /> },
  { path: '/collection', label: 'Collection Board', icon: <Layers size={20} /> },
  { path: '/simulator', label: 'Simulator', icon: <Sliders size={20} /> },
  { path: '/admin', label: 'Admin', icon: <Settings size={20} /> },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()
  const { user, logout } = useAuthStore()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const {
    imageModels,
    selectedImageModel,
    setSelectedImageModel,
    fetchModels,
    loading: modelsLoading,
  } = useModelStore()

  useEffect(() => {
    fetchModels()
  }, [])

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden font-sans">
      {/* Mobile overlay */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-30 lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 bg-slate-900 text-slate-100 flex flex-col transform transition-transform duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] lg:static lg:translate-x-0 shadow-xl lg:shadow-none ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="p-6 border-b border-white/10 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold bg-gradient-to-r from-purple-400 to-brand-400 bg-clip-text text-transparent">Creative OS</h1>
            <p className="text-xs text-slate-400 mt-1 font-medium tracking-wide uppercase">Intelligence Platform</p>
          </div>
          <button
            className="lg:hidden text-slate-400 hover:text-white p-1 rounded-md hover:bg-white/10 transition-colors"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={20} />
          </button>
        </div>

        {/* Model Selector */}
        <div className="px-4 py-3 border-b border-white/10 bg-black/20">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-400 uppercase tracking-wider">
              <Cpu size={12} />
              Active AI Model
            </div>
            <button
              onClick={() => fetchModels()}
              disabled={modelsLoading}
              className="text-slate-500 hover:text-slate-300 transition-colors"
              title="Refresh online models"
            >
              <RefreshCw size={12} className={modelsLoading ? 'animate-spin' : ''} />
            </button>
          </div>

          {modelsLoading && imageModels.length === 0 ? (
            <div className="text-xs text-slate-500 py-1 animate-pulse">Fetching online models…</div>
          ) : imageModels.length === 0 ? (
            <div className="text-xs text-slate-500 py-1">No image models online</div>
          ) : (
            <select
              value={selectedImageModel?.provider_id ?? ''}
              onChange={(e) => {
                const found = imageModels.find(m => m.provider_id === e.target.value)
                setSelectedImageModel(found ?? null)
              }}
              className="w-full bg-slate-800 border border-white/10 rounded-lg px-2 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-brand-500 cursor-pointer"
            >
              {imageModels.map(m => (
                <option key={m.provider_id} value={m.provider_id}>
                  {m.display_name} {m.is_local ? '(local)' : ''}
                </option>
              ))}
            </select>
          )}

          {selectedImageModel && (
            <div className="flex items-center gap-1.5 mt-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 shadow-[0_0_6px_rgba(52,211,153,0.7)]" />
              <span className="text-[10px] text-emerald-400 font-medium">Online</span>
            </div>
          )}
        </div>

        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          {navItems.map((item) => {
            const active = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                  active
                    ? 'bg-gradient-to-r from-brand-600 to-purple-600 text-white shadow-md shadow-brand-500/20'
                    : 'text-slate-300 hover:bg-white/5 hover:text-white'
                }`}
              >
                <span className={`${active ? 'text-white' : 'text-slate-400'}`}>{item.icon}</span>
                {item.label}
              </Link>
            )
          })}
        </nav>

        <div className="p-5 border-t border-white/10 bg-black/20">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-brand-600 hidden sm:flex items-center justify-center text-xs font-bold text-white shadow-inner">
              {user?.email?.charAt(0).toUpperCase() || 'U'}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium text-slate-200 truncate">{user?.email || 'user@example.com'}</div>
              <div className="text-xs text-brand-400 capitalize font-medium">{user?.role || 'Designer'}</div>
            </div>
          </div>
          <button
            onClick={logout}
            className="mt-4 flex items-center gap-2 text-xs text-slate-400 hover:text-red-400 transition-colors font-medium w-full px-2"
          >
            <LogOut size={14} />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0 bg-slate-50/50">
        {/* Mobile header */}
        <header className="lg:hidden glass-panel px-4 py-3 flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="p-2 rounded-lg hover:bg-slate-100 text-slate-600 transition-colors"
            >
              <Menu size={20} />
            </button>
            <span className="font-bold text-slate-800 tracking-tight">Creative OS</span>
          </div>
          {/* Mobile model badge */}
          {selectedImageModel && (
            <div className="flex items-center gap-1.5 bg-emerald-50 border border-emerald-200 rounded-full px-2 py-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
              <span className="text-[10px] text-emerald-700 font-semibold">{selectedImageModel.display_name}</span>
            </div>
          )}
        </header>

        <main className="flex-1 overflow-x-hidden overflow-y-auto relative">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.3, ease: 'easeOut' }}
              className="p-4 sm:p-6 lg:p-8 w-full max-w-7xl mx-auto"
            >
              {children}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  )
}

