import { Boxes, FileStack, MonitorSmartphone, Sparkles, Workflow } from 'lucide-react'
import { Fragment } from 'react'
import { Link, NavLink, Route, Routes, useLocation, useParams } from 'react-router-dom'
import { AnalysisPage } from './pages/AnalysisPage'
import { DiscoveryPage } from './pages/DiscoveryPage'
import { POCPage } from './pages/POCPage'

const STAGES = [
  { label: 'Client Inputs', icon: FileStack },
  { label: 'AI Business Understanding', icon: Sparkles },
  { label: 'Improved Process', icon: Workflow },
  { label: 'Solution Blueprint', icon: Boxes },
  { label: 'Working POC', icon: MonitorSmartphone },
] as const

function useActiveStageIndex(): number {
  const location = useLocation()
  if (location.pathname.endsWith('/poc')) return 4
  if (location.pathname.endsWith('/analysis')) return 3
  return 0
}

function PipelineRibbon() {
  const activeIndex = useActiveStageIndex()
  return (
    <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-1 px-4 py-2 text-xs text-slate-400 sm:gap-2">
      {STAGES.map((stage, index) => {
        const Icon = stage.icon
        const isReached = index <= activeIndex
        return (
          <Fragment key={stage.label}>
            <div className={`flex items-center gap-1.5 ${isReached ? 'text-indigo-600' : 'text-slate-300'}`}>
              <Icon size={14} />
              <span className={`hidden font-medium sm:inline ${isReached ? '' : 'text-slate-400'}`}>
                {stage.label}
              </span>
            </div>
            {index < STAGES.length - 1 && (
              <span className={isReached && index < activeIndex ? 'text-indigo-300' : 'text-slate-200'}>
                &rarr;
              </span>
            )}
          </Fragment>
        )
      })}
    </div>
  )
}

function ProjectNav() {
  const { projectId } = useParams<{ projectId: string }>()
  if (!projectId) return null

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `border-b-2 px-1 py-2.5 text-sm font-medium ${
      isActive ? 'border-indigo-600 text-indigo-600' : 'border-transparent text-slate-500 hover:text-slate-800'
    }`

  return (
    <nav className="mx-auto flex max-w-5xl gap-6 border-b border-slate-200 px-4">
      <NavLink to={`/projects/${projectId}`} end className={linkClass}>
        Discovery
      </NavLink>
      <NavLink to={`/projects/${projectId}/analysis`} className={linkClass}>
        Analysis
      </NavLink>
      <NavLink to={`/projects/${projectId}/poc`} className={linkClass}>
        POC
      </NavLink>
    </nav>
  )
}

function App() {
  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <Link to="/" className="flex items-center gap-2 font-semibold text-slate-900">
            <Sparkles size={18} className="text-indigo-600" />
            AI Solution Discovery
          </Link>
          <span className="text-xs text-slate-400">Business Discovery &rarr; POC</span>
        </div>
        <PipelineRibbon />
        <Routes>
          <Route path="/projects/:projectId/*" element={<ProjectNav />} />
        </Routes>
      </header>

      <main className="px-4">
        <Routes>
          <Route path="/" element={<DiscoveryPage />} />
          <Route path="/projects/:projectId" element={<DiscoveryPage />} />
          <Route path="/projects/:projectId/analysis" element={<AnalysisPage />} />
          <Route path="/projects/:projectId/poc" element={<POCPage />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
