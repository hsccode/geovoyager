# GeoVoyager Web 前端

技术栈：**Vite + React 19 + TypeScript + Tailwind CSS v4 + Bun**，地图渲染使用 Leaflet，数据请求使用 TanStack Query。

## 为什么选 Vite + React 而不是 Next.js

- 本项目是纯 SPA（登录后看自己的项目/轨迹），不需要 SEO / SSR
- 后端已有完整 REST API，Next.js 的服务端能力用不上，反而增加部署复杂度
- Vite 构建快、心智负担小，产物是纯静态文件，可直接丢 Nginx / CDN

## 开发

```bash
bun install        # 安装依赖（使用 bun.lock）
bun run dev        # 启动 http://localhost:5173
```

> 需要后端 FastAPI 运行在 `localhost:8000`，vite.config.ts 已配置 `/api` 代理。

## 构建

```bash
bun run build      # tsc 类型检查 + 打包到 dist/
bun run preview    # 本地预览生产构建
```

## 目录结构

```
src/
├── components/    # Layout（顶栏）、TrackMap（Leaflet 轨迹地图封装）
├── pages/         # LoginPage / ProjectsPage / ProjectDetailPage
├── hooks/         # useAuth（JWT 登录态 Context）
└── lib/           # api.ts（fetch 封装 + ApiResponse 解包）、types.ts（与后端 schema 对齐）
```

## 已实现页面

| 路由 | 功能 | 对应后端接口 |
|---|---|---|
| `/login` | 登录 / 注册 | `POST /auth/login`、`POST /auth/register` |
| `/` | 我的项目列表 + 新建项目 | `GET/POST /projects` |
| `/projects/:id` | 上传 GPX、轨迹列表、地图渲染、统计信息 | `POST /tracks/projects/{id}/upload`、`GET /tracks/projects/{id}/list`、`GET /tracks/{id}/points` |

底图样式跟随项目的 `map_style` 字段（dark/light/satellite）。
