import { useEffect, useRef } from 'react'
import L from 'leaflet'
import type { TrackPoint } from '../lib/types'

// Leaflet 默认 marker 图标在打包后路径失效，这里用 CDN 版本兜底
delete (L.Icon.Default.prototype as unknown as { _getIconUrl?: unknown })
  ._getIconUrl
L.Icon.Default.mergeOptions({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

// MapTiler 需要免费 API key（https://cloud.maptiler.com），未配置时自动回退到免密钥的 OSM/CARTO 瓦片
const MAPTILER_KEY = import.meta.env.VITE_MAPTILER_KEY as string | undefined

type LayerCfg = { url: string; attribution: string }

const FREE_LAYERS: Record<string, LayerCfg> = {
  dark: {
    url: 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
    attribution: '&copy; OpenStreetMap &copy; CARTO',
  },
  light: {
    url: 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
    attribution: '&copy; OpenStreetMap &copy; CARTO',
  },
  satellite: {
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attribution: '&copy; Esri',
  },
}

const MAPTILER_LAYERS: Record<string, LayerCfg> = {
  dark: {
    url: `https://api.maptiler.com/maps/dataviz-dark/{z}/{x}/{y}p.png?key=${MAPTILER_KEY}`,
    attribution: '&copy; MapTiler &copy; OpenStreetMap',
  },
  light: {
    url: `https://api.maptiler.com/maps/dataviz/{z}/{x}/{y}p.png?key=${MAPTILER_KEY}`,
    attribution: '&copy; MapTiler &copy; OpenStreetMap',
  },
  satellite: FREE_LAYERS.satellite, // 卫星图继续用 Esri，无需密钥
}

function resolveLayer(style: string): LayerCfg {
  if (MAPTILER_KEY) return MAPTILER_LAYERS[style] ?? MAPTILER_LAYERS.dark
  return FREE_LAYERS[style] ?? FREE_LAYERS.dark
}

interface Props {
  points: TrackPoint[]
  mapStyle?: string
  className?: string
}

/**
 * 纯 Leaflet 封装：渲染轨迹折线 + 起终点标记，自动 fitBounds
 */
export default function TrackMap({ points, mapStyle = 'dark', className }: Props) {
  const containerRef = useRef<HTMLDivElement>(null)
  const mapRef = useRef<L.Map | null>(null)
  const layerRef = useRef<L.LayerGroup | null>(null)
  const tileRef = useRef<L.TileLayer | null>(null)

  // 初始化地图（仅一次）
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return
    const map = L.map(containerRef.current, { zoomControl: true }).setView(
      [35, 105],
      4,
    )
    mapRef.current = map
    layerRef.current = L.layerGroup().addTo(map)
    return () => {
      map.remove()
      mapRef.current = null
      layerRef.current = null
      tileRef.current = null
    }
  }, [])

  // 切换底图样式
  useEffect(() => {
    const map = mapRef.current
    if (!map) return
    if (tileRef.current) map.removeLayer(tileRef.current)
    const cfg = resolveLayer(mapStyle)
    tileRef.current = L.tileLayer(cfg.url, { attribution: cfg.attribution ?? cfg.attribution, maxZoom: 19 }).addTo(map)
  }, [mapStyle])

  // 渲染轨迹
  useEffect(() => {
    const map = mapRef.current
    const group = layerRef.current
    if (!map || !group) return
    group.clearLayers()
    if (points.length === 0) return

    const latlngs = points.map((p) => [p.lat, p.lon] as [number, number])
    L.polyline(latlngs, { color: '#22d3ee', weight: 4, opacity: 0.85 }).addTo(group)
    L.marker(latlngs[0]).addTo(group).bindTooltip('起点')
    L.marker(latlngs[latlngs.length - 1]).addTo(group).bindTooltip('终点')
    map.fitBounds(L.latLngBounds(latlngs), { padding: [40, 40] })
  }, [points])

  return <div ref={containerRef} className={className ?? 'h-full w-full'} />
}
