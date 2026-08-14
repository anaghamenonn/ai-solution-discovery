import { LayoutGrid, MonitorSmartphone, Users, Workflow } from 'lucide-react'
import type { BusinessAnalysis } from '../types/analysis'
import { AnalysisCard } from './AnalysisCard'
import { ProcessFlow } from './ProcessFlow'

interface Props {
  analysis: BusinessAnalysis
}

/** The proposed application structure: roles, modules, screens, flow. */
export function SolutionBlueprint({ analysis }: Props) {
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <AnalysisCard
        title="User Roles"
        icon={Users}
        isEmpty={analysis.user_roles.length === 0}
        emptyMessage="No user roles identified."
      >
        <ul className="space-y-2">
          {analysis.user_roles.map((role) => (
            <li key={role.name} className="rounded-lg bg-slate-50 p-3">
              <p className="font-medium text-slate-900">{role.name}</p>
              {role.description && <p className="text-sm text-slate-600">{role.description}</p>}
            </li>
          ))}
        </ul>
      </AnalysisCard>

      <AnalysisCard
        title="Modules"
        icon={LayoutGrid}
        isEmpty={analysis.modules.length === 0}
        emptyMessage="No modules identified."
      >
        <ul className="space-y-2">
          {analysis.modules.map((module) => (
            <li key={module.name} className="rounded-lg bg-slate-50 p-3">
              <p className="font-medium text-slate-900">{module.name}</p>
              {module.description && <p className="text-sm text-slate-600">{module.description}</p>}
            </li>
          ))}
        </ul>
      </AnalysisCard>

      <AnalysisCard
        title="Screens"
        icon={MonitorSmartphone}
        isEmpty={analysis.screens.length === 0}
        emptyMessage="No screens identified."
      >
        <ul className="space-y-2">
          {analysis.screens.map((screen) => (
            <li key={screen.name} className="rounded-lg bg-slate-50 p-3">
              <p className="font-medium text-slate-900">{screen.name}</p>
              {screen.description && <p className="text-sm text-slate-600">{screen.description}</p>}
            </li>
          ))}
        </ul>
      </AnalysisCard>

      <AnalysisCard
        title="Application Flow"
        icon={Workflow}
        isEmpty={analysis.application_flow.length === 0}
        emptyMessage="No application flow identified."
      >
        <ProcessFlow steps={analysis.application_flow} variant="proposed" />
      </AnalysisCard>
    </div>
  )
}
