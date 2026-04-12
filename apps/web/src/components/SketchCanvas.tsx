import React, { useRef, useState, useCallback } from 'react'
import { Stage, Layer, Line } from 'react-konva'
import { Undo2, Trash2, Download, Check } from 'lucide-react'

interface SketchCanvasProps {
  onSave: (dataUrl: string) => void
}

type DrawLine = {
  tool: string
  points: number[]
  color: string
  width: number
}

export default function SketchCanvas({ onSave }: SketchCanvasProps) {
  const [lines, setLines] = useState<DrawLine[]>([])
  const [isDrawing, setIsDrawing] = useState(false)
  const [color, setColor] = useState('#0f172a')
  const [width, setWidth] = useState(3)
  const [tool, setTool] = useState('pen') // pen or eraser

  const stageRef = useRef<any>(null)

  const handleMouseDown = (e: any) => {
    isDrawing.valueOf() // dummy
    setIsDrawing(true)
    const pos = e.target.getStage().getPointerPosition()
    setLines([...lines, { tool, points: [pos.x, pos.y], color: tool === 'eraser' ? '#ffffff' : color, width }])
  }

  const handleMouseMove = (e: any) => {
    if (!isDrawing) return
    const stage = e.target.getStage()
    const point = stage.getPointerPosition()
    let lastLine = lines[lines.length - 1]
    
    // add point
    lastLine.points = lastLine.points.concat([point.x, point.y])
    
    // replace last
    lines.splice(lines.length - 1, 1, lastLine)
    setLines(lines.concat())
  }

  const handleMouseUp = () => {
    setIsDrawing(false)
  }

  const undo = () => {
    if (lines.length === 0) return
    setLines(lines.slice(0, lines.length - 1))
  }

  const clear = () => {
    setLines([])
  }

  const handleExport = () => {
    if (stageRef.current) {
      const uri = stageRef.current.toDataURL({ pixelRatio: 2, bg: '#ffffff' })
      onSave(uri)
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center gap-4 bg-white p-3 rounded-xl border border-slate-200 shadow-sm">
        <div className="flex flex-col gap-1">
          <span className="text-xs text-slate-500 font-medium ml-1">Tool</span>
          <div className="flex gap-2">
            <button
              onClick={() => setTool('pen')}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                tool === 'pen' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              Pen
            </button>
            <button
              onClick={() => setTool('eraser')}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                tool === 'eraser' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              Eraser
            </button>
          </div>
        </div>

        <div className="h-8 w-px bg-slate-200 mx-2" />

        <div className="flex flex-col gap-1">
          <span className="text-xs text-slate-500 font-medium ml-1">Color</span>
          <div className="flex gap-1.5">
            {['#0f172a', '#e11d48', '#2563eb', '#16a34a', '#d97706'].map((c) => (
              <button
                key={c}
                onClick={() => setColor(c)}
                className={`w-8 h-8 rounded-full border-2 transition-transform ${
                  color === c && tool !== 'eraser' ? 'border-indigo-500 scale-110' : 'border-transparent'
                }`}
                style={{ backgroundColor: c }}
              />
            ))}
            <input
              type="color"
              value={color}
              onChange={(e) => setColor(e.target.value)}
              className="w-8 h-8 rounded-full border-0 p-0 overflow-hidden cursor-pointer"
            />
          </div>
        </div>

        <div className="h-8 w-px bg-slate-200 mx-2" />

        <div className="flex flex-col gap-1 w-24">
          <span className="text-xs text-slate-500 font-medium ml-1">Thickness: {width}px</span>
          <input
            type="range"
            min="1"
            max="20"
            value={width}
            onChange={(e) => setWidth(parseInt(e.target.value, 10))}
            className="w-full accent-slate-900"
          />
        </div>

        <div className="flex-1" />

        <button
          onClick={undo}
          disabled={lines.length === 0}
          className="p-2 text-slate-500 hover:text-slate-900 hover:bg-slate-100 rounded-lg transition-colors disabled:opacity-30"
          title="Undo"
        >
          <Undo2 size={18} />
        </button>
        <button
          onClick={clear}
          disabled={lines.length === 0}
          className="p-2 text-red-500 hover:text-red-700 hover:bg-red-50 rounded-lg transition-colors disabled:opacity-30"
          title="Clear Canvas"
        >
          <Trash2 size={18} />
        </button>
      </div>

      <div className="border-2 border-slate-200 rounded-xl overflow-hidden bg-white cursor-crosshair shadow-sm relative">
        <Stage
          width={600}
          height={600}
          onMouseDown={handleMouseDown}
          onMousemove={handleMouseMove}
          onMouseup={handleMouseUp}
          onMouseLeave={handleMouseUp}
          ref={stageRef}
          style={{ width: '100%', aspectRatio: '1/1' }}
        >
          <Layer>
            {/* White background to ensure correct PNG export */}
            <Line
              points={[0, 0, 1000, 0, 1000, 1000, 0, 1000]}
              fill="#ffffff"
              closed
            />
            {lines.map((line, i) => (
              <Line
                key={i}
                points={line.points}
                stroke={line.color}
                strokeWidth={line.width}
                tension={0.5}
                lineCap="round"
                lineJoin="round"
                globalCompositeOperation={
                  line.tool === 'eraser' ? 'destination-out' : 'source-over'
                }
              />
            ))}
          </Layer>
        </Stage>
      </div>

      <button
        onClick={handleExport}
        className="flex items-center justify-center gap-2 w-full py-3 bg-slate-900 text-white rounded-xl font-medium hover:bg-slate-800 transition-colors shadow-md hover:shadow-lg"
      >
        <Check size={18} />
        Use This Sketch
      </button>
    </div>
  )
}
