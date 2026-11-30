import { useRef, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../lib/api'
import TrackMap from '../components/TrackMap'
import type { Project, Track, TrackDetail } from '../lib/types'

function fmtDistance(m: number) {
  return m >= 1000 ? `${(m / 1000).toFixed(2)} km` : `${m.toFixed(0)} m`
}

function fmtDuration(s: number) {
  const h = Math.floor(s / 3600)
  const min = Math.floor((s % 3600) / 60)
  return h > 0 ? `${h}h ${min}min` : `${min}min`
}

export default function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>()
  const qc = useQueryClient()
  const fileRef = useRef<HTMLInputElement>(null)
  const [activeTrackId, setActiveTrackId] = useState<string | null>(null)
  const [uploadError, setUploadError] = useState('')

  const { data: project } = useQuery({
    queryKey: ['project', id],
    queryFn: () => api.get<Project>(`/projects/${id}`),
    enabled: !!id,
  })

  const { data: tracks, isLoading: tracksLoading } = useQuery({
    queryKey: ['tracks', id],
    queryFn: () => api.get<Track[]>(`/tracks/projects/${id}/list`),
    enabled: !!id,
  })

  // 默认展示第一条轨迹
  const selected =
    tracks?.find((t) => t.id === activeTrackId) ?? tracks?.[0] ?? null

  const { data: detail } = useQuery({
    queryKey: ['track', selected?.id],
    queryFn: () => api.get<TrackDetail>(`/tracks/${selected!.id}/points`),
    enabled: !!selected,
  })

  const upload = useMutation({
    mutationFn: async (file: File) => {
      const form = new FormData()
      form.append('file', file)
      return api.upload<Track>(`/tracks/projects/${id}/upload`, form)
    },
    onSuccess: (track) => {
      qc.invalidateQueries({ queryKey: ['tracks', id] })
      setActiveTrackId(track.id)
      setUploadError('')
    },
    onError: (err) => setUploadError(err.message),
  })

  return (
    <div>
      <Link to="/" className="text-sm text-slate-400 hover:text-cyan-400">
        ← 返回项目列表
      </Link>
      <div className="mt-2 mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold">{project?.name ?? '加载中…'}</h2>
          {project?.description && (
            <p className="text-sm text-slate-400">{project.description}</p>
          )}
        </div>
        <div>
          <input
            ref={fileRef}
            type="file"
            accept=".gpx,application/gpx+xml"
            className="hidden"
            onChange={(e) => {
              const f = e.target.files?.[0]
              if (f) upload.mutate(f)
              e.target.value = ''
            }}
          />
          <button
            onClick={() => fileRef.current?.click()}
            disabled={upload.isPending}
            className="rounded-lg bg-cyan-600 px-4 py-2 text-sm font-semibold hover:bg-cyan-500 disabled:opacity-50"
          >
            {upload.isPending ? '解析中…' : '⬆ 上传 GPX'}
          </button>
        </div>
      </div>
      {uploadError && <p className="mb-3 text-sm text-red-400">{uploadError}</p>}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[320px_1fr]">
        {/* 左侧：轨迹列表 */}
        <aside className="space-y-2">
          <h3 className="text-sm font-semibold text-slate-400">
            轨迹（{tracks?.length ?? 0}）
          </h3>
          {tracksLoading && <p className="text-sm text-slate-500">加载中…</p>}
          {tracks?.length === 0 && (
            <p className="text-sm text-slate-500">还没有轨迹，点击右上角上传 GPX 文件。</p>
          )}
          {tracks?.map((t) => (
            <button
              key={t.id}
              onClick={() => setActiveTrackId(t.id)}
              className={`w-full rounded-lg border p-3 text-left text-sm transition ${
                selected?.id === t.id
                  ? 'border-cyan-500 bg-cyan-500/10'
                  : 'border-slate-800 bg-slate-900 hover:border-slate-600'
              }`}
            >
              <div className="font-medium">{t.name}</div>
              <div className="mt-1 flex gap-3 text-xs text-slate-400">
                <span>{fmtDistance(t.distance)}</span>
                <span>{fmtDuration(t.duration)}</span>
                <span>↑{t.elevation_gain.toFixed(0)}m</span>
              </div>
            </button>
          ))}
        </aside>

        {/* 右侧：地图 + 统计 */}
        <section className="overflow-hidden rounded-xl border border-slate-800">
          <div className="h-[560px]">
            {detail && detail.points.length > 0 ? (
              <TrackMap points={detail.points} mapStyle={project?.map_style} />
            ) : (
              <div className="flex h-full items-center justify-center bg-slate-900 text-slate-500">
                {selected ? '加载轨迹数据…' : '选择或上传一条轨迹以查看地图'}
              </div>
            )}
          </div>
          {selected && (
            <div className="grid grid-cols-4 divide-x divide-slate-800 border-t border-slate-800 bg-slate-900 text-center text-sm">
              <div className="p-3">
                <div className="text-lg font-bold text-cyan-400">
                  {fmtDistance(selected.distance)}
                </div>
                <div className="text-xs text-slate-500">距离</div>
              </div>
              <div className="p-3">
                <div className="text-lg font-bold text-cyan-400">
                  {fmtDuration(selected.duration)}
                </div>
                <div className="text-xs text-slate-500">时长</div>
              </div>
              <div className="p-3">
                <div className="text-lg font-bold text-cyan-400">
                  ↑ {selected.elevation_gain.toFixed(0)} m
                </div>
                <div className="text-xs text-slate-500">累计爬升</div>
              </div>
              <div className="p-3">
                <div className="text-lg font-bold text-cyan-400">
                  {selected.point_count}
                </div>
                <div className="text-xs text-slate-500">轨迹点</div>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
