/** 与后端 geovoyager/schemas 对应的类型定义 */

export interface ApiResponse<T> {
  success: boolean
  data: T | null
  error: { code: string; message: string; details?: Record<string, unknown> } | null
  request_id?: string | null
}

export interface User {
  id: string
  email: string
  full_name: string | null
  is_active: boolean
  created_at: string
}

export interface Token {
  access_token: string
  refresh_token: string
  token_type: string
}

export type MapStyle = 'dark' | 'light' | 'satellite' | 'custom'

export interface Project {
  id: string
  owner_id: string
  name: string
  description: string | null
  map_style: MapStyle
  is_public: boolean
  view_count: number
  created_at: string
  updated_at: string
}

export interface ProjectList {
  items: Project[]
  total: number
}

export interface Track {
  id: string
  project_id: string
  name: string
  file_path: string
  distance: number // 米
  duration: number // 秒
  elevation_gain: number // 米
  point_count: number
  created_at: string
  updated_at: string
}

export interface TrackPoint {
  lat: number
  lon: number
  ele: number
  time: string | null
}

export interface TrackDetail extends Track {
  points: TrackPoint[]
}
