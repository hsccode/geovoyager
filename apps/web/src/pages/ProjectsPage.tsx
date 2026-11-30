import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../lib/api'
import type { MapStyle, Project, ProjectList } from '../lib/types'

const STYLE_LABEL: Record<MapStyle, string> = {
  dark: '暗黑',
  light: '明亮',
  satellite: '卫星',
  custom: '自定义',
}

export default function ProjectsPage() {
  const qc = useQueryClient()
  const [creating, setCreating] = useState(false)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [mapStyle, setMapStyle] = useState<MapStyle>('dark')

  const { data, isLoading, error } = useQuery({
    queryKey: ['projects'],
    queryFn: () => api.get<ProjectList>('/projects?page=1&page_size=50'),
  })

  const createProject = useMutation({
    mutationFn: () =>
      api.post<Project>('/projects', {
        name,
        description: description || null,
        map_style: mapStyle,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['projects'] })
      setCreating(false)
      setName('')
      setDescription('')
    },
  })

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <h2 className="text-xl font-bold">我的项目</h2>
        <button
          onClick={() => setCreating((v) => !v)}
          className="rounded-lg bg-cyan-600 px-4 py-2 text-sm font-semibold hover:bg-cyan-500"
        >
          {creating ? '取消' : '+ 新建项目'}
        </button>
      </div>

      {creating && (
        <form
          onSubmit={(e) => {
            e.preventDefault()
            createProject.mutate()
          }}
          className="mb-6 space-y-3 rounded-xl border border-slate-800 bg-slate-900 p-4"
        >
          <input
            required
            placeholder="项目名称"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-sm outline-none focus:border-cyan-500"
          />
          <textarea
            placeholder="项目描述（可选）"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={2}
            className="w-full rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-sm outline-none focus:border-cyan-500"
          />
          <div className="flex items-center gap-3">
            <select
              value={mapStyle}
              onChange={(e) => setMapStyle(e.target.value as MapStyle)}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-sm"
            >
              {Object.entries(STYLE_LABEL).map(([k, v]) => (
                <option key={k} value={k}>
                  底图：{v}
                </option>
              ))}
            </select>
            <button
              type="submit"
              disabled={createProject.isPending}
              className="rounded-lg bg-cyan-600 px-4 py-2 text-sm font-semibold hover:bg-cyan-500 disabled:opacity-50"
            >
              创建
            </button>
          </div>
          {createProject.error && (
            <p className="text-sm text-red-400">{createProject.error.message}</p>
          )}
        </form>
      )}

      {isLoading && <p className="text-slate-400">加载中…</p>}
      {error && <p className="text-red-400">{(error as Error).message}</p>}

      {data && data.items.length === 0 && !creating && (
        <p className="text-slate-500">还没有项目，点击右上角新建一个吧。</p>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {data?.items.map((p) => (
          <Link
            key={p.id}
            to={`/projects/${p.id}`}
            className="group rounded-xl border border-slate-800 bg-slate-900 p-5 transition hover:border-cyan-500"
          >
            <h3 className="font-semibold group-hover:text-cyan-400">{p.name}</h3>
            <p className="mt-1 line-clamp-2 min-h-10 text-sm text-slate-400">
              {p.description ?? '暂无描述'}
            </p>
            <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
              <span>{STYLE_LABEL[p.map_style as MapStyle] ?? p.map_style}模式</span>
              <span>👁 {p.view_count}</span>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
