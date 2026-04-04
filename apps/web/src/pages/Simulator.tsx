import { useState } from 'react'
import type { ScenarioResult } from '@/types/design'

export default function Simulator() {
  const [constraints, setConstraints] = useState({
    total_skus: 45,
    target_margin_pct: 42,
    target_hit_rate_pct: 70,
    novelty_ratio_min: 0.20,
    markdown_tolerance: 0.15,
  })
  const [scenarios, setScenarios] = useState<ScenarioResult[]>([])
  const [running, setRunning] = useState(false)

  const runSimulation = async () => {
    setRunning(true)
    // Mock simulation (in real app, calls collection simulate endpoint)
    await new Promise((r) => setTimeout(r, 1500))

    setScenarios([
      {
        name: 'Conservative',
        total_skus: Math.round(constraints.total_skus * 0.78),
        projected_margin_pct: constraints.target_margin_pct + 2,
        projected_hit_rate_pct: constraints.target_hit_rate_pct - 2,
        projected_markdown_risk: 8,
        projected_revenue: Math.round(constraints.total_skus * 0.78 * 300 * 680),
        mix: { hero: 5, core: 16, test: 9, editorial: 5 },
      },
      {
        name: 'Base',
        total_skus: constraints.total_skus,
        projected_margin_pct: constraints.target_margin_pct,
        projected_hit_rate_pct: constraints.target_hit_rate_pct,
        projected_markdown_risk: 15,
        projected_revenue: Math.round(constraints.total_skus * 300 * 700),
        mix: { hero: 7, core: 20, test: 12, editorial: 6 },
      },
      {
        name: 'Aggressive',
        total_skus: Math.round(constraints.total_skus * 1.22),
        projected_margin_pct: constraints.target_margin_pct - 3,
        projected_hit_rate_pct: constraints.target_hit_rate_pct + 2,
        projected_markdown_risk: 22,
        projected_revenue: Math.round(constraints.total_skus * 1.22 * 300 * 720),
        mix: { hero: 8, core: 25, test: 14, editorial: 8 },
      },
    ])
    setRunning(false)
  }

  const scenarioColors: Record<string, string> = {
    Conservative: 'border-blue-300 bg-blue-50',
    Base: 'border-green-300 bg-green-50',
    Aggressive: 'border-orange-300 bg-orange-50',
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Scenario Simulator</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 lg:gap-8">
        {/* Constraints */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="font-semibold mb-4">Collection Constraints</h2>
          <div className="space-y-4">
            {[
              { key: 'total_skus', label: 'Total SKUs', min: 10, max: 100, step: 1 },
              { key: 'target_margin_pct', label: 'Target Margin %', min: 20, max: 60, step: 1 },
              { key: 'target_hit_rate_pct', label: 'Target Hit Rate %', min: 40, max: 90, step: 1 },
              { key: 'novelty_ratio_min', label: 'Min Novelty Ratio', min: 0, max: 0.5, step: 0.05 },
              { key: 'markdown_tolerance', label: 'Markdown Tolerance', min: 0, max: 0.4, step: 0.05 },
            ].map(({ key, label, min, max, step }) => (
              <div key={key}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-600">{label}</span>
                  <span className="font-medium">
                    {key.includes('ratio') || key.includes('tolerance')
                      ? `${((constraints as Record<string, number>)[key] * 100).toFixed(0)}%`
                      : key.includes('pct')
                      ? `${(constraints as Record<string, number>)[key]}%`
                      : (constraints as Record<string, number>)[key]}
                  </span>
                </div>
                <input
                  type="range"
                  min={min}
                  max={max}
                  step={step}
                  value={(constraints as Record<string, number>)[key]}
                  onChange={(e) => setConstraints({ ...constraints, [key]: parseFloat(e.target.value) })}
                  className="w-full accent-brand-600"
                />
              </div>
            ))}

            <button
              onClick={runSimulation}
              disabled={running}
              className="w-full mt-4 py-2.5 bg-brand-600 text-white rounded-lg font-medium hover:bg-brand-700 disabled:opacity-50"
            >
              {running ? 'Running Optimizer...' : 'Run Simulation'}
            </button>
          </div>
        </div>

        {/* Scenarios */}
        <div className="col-span-2">
          {scenarios.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
              {scenarios.map((s) => (
                <div key={s.name} className={`rounded-xl border-2 p-5 ${scenarioColors[s.name] || 'bg-gray-50'}`}>
                  <h3 className="font-bold text-lg mb-3">{s.name}</h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">SKUs</span>
                      <span className="font-semibold">{s.total_skus}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Margin</span>
                      <span className="font-semibold">{s.projected_margin_pct.toFixed(1)}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Hit Rate</span>
                      <span className="font-semibold">{s.projected_hit_rate_pct.toFixed(1)}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Markdown Risk</span>
                      <span className="font-semibold">{s.projected_markdown_risk.toFixed(1)}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Revenue</span>
                      <span className="font-semibold">${(s.projected_revenue / 1000000).toFixed(1)}M</span>
                    </div>
                    <hr className="my-2" />
                    <div className="text-xs">
                      <p className="font-medium mb-1">Mix:</p>
                      <div className="flex gap-2 flex-wrap">
                        <span className="px-2 py-0.5 bg-white/50 rounded">{s.mix.hero} Hero</span>
                        <span className="px-2 py-0.5 bg-white/50 rounded">{s.mix.core} Core</span>
                        <span className="px-2 py-0.5 bg-white/50 rounded">{s.mix.test} Test</span>
                        <span className="px-2 py-0.5 bg-white/50 rounded">{s.mix.editorial} Editorial</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex items-center justify-center h-full text-gray-400">
              Configure constraints and run the simulation
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
