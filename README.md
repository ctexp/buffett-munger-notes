# 芒格巴菲特精读库

每周六精选 Buffett / Munger 文档，详细中文精读笔记 + 中文音频导读。
原文来自 [advantageousdivergence.com](https://advantageousdivergence.com/)，笔记为中文概括与拆解，只引用少量短句并附原文链接。

## 部署（Cloudflare Pages）

- Framework preset: None
- Build command: （留空，仓库直接包含构建好的 `dist/`）
- Build output directory: `dist`

## 结构

- `episodes.json` — 每期元数据
- `episodes/<date>/notes.md` — 每期精读笔记源稿
- `audio/<date>.mp3` — 每期音频导读
- `build.py` — 生成 `dist/` 静态站
- `dist/` — 构建产物（CF Pages 发布目录）
