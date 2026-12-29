# AI 大事件

在线版：<https://cwgxy.github.io/ai-events/>

个人维护的 AI 大事记：记录 2017 年 Transformer 以来改变 AI 走向的节点。

- 数据存在 SQLite（`ai_events.db`），FastAPI 提供接口，原生 JS 渲染时间线
- 页面支持按年份 / 领域筛选，全文搜索，增删改
- Apple 风格界面，适配手机，跟随系统浅色 / 深色模式
- 单用户、本机使用，无鉴权；以后要公网部署再补

## 快速开始

```bash
cd ai-events
python3 -m venv .venv          # 只需一次
source .venv/bin/activate
pip install -r requirements.txt
python3 seed.py               # 首次导入 47 条种子数据
uvicorn main:app --reload --port 8000
```

打开：

- 时间线页面：<http://127.0.0.1:8000/>
- 接口文档（可现场发请求）：<http://127.0.0.1:8000/docs>

已经建好 `.venv` 的环境，之后每次只需：

```bash
source .venv/bin/activate
uvicorn main:app --reload --port 8000
```

## 判定标准

只收开创性或颠覆性的节点，宁缺毋滥。

**准入（满足任一）：**

1. **开创**：首次出现的新能力、新范式、新路线，或把某条路线推到临界点（Transformer、CoT、o1、AlphaFold、DeepSeek R1）
2. **颠覆**：改变行业格局、成本结构或交互方式，且影响持续（ChatGPT、Llama 2、GPT-4o、Sora）
3. **分水岭**：规则或社会认知出现不可逆变化（中国 AI 内容标识办法、Anthropic 知识垄断抵制）

**排除：** 常规版本迭代与小步更新、一般性模型发布、行业峰会与宣言、普通融资 / IPO / 人事变动、一般诉讼与口水战、小幅 SOTA、同一事件的多方报道（只留最早一手来源）。

**不分级：** 够格就收，不够格的不收；拿不准就删。每条事件权重相同，靠日期、领域和判断理由体现差异。

**分段口径：** 2017–2021 是研究主导期，按技术脉络精选；2022 之后只保留真正改变走向的节点，常规迭代一律不收。

## 覆盖范围

- 已收录 **2017-06-12 至 2026-12-28，共 47 条**
- 2025-06 至 2026-12 的 18 条整理并核实于 2026-12-17（其中 2026-12-15 至 2026-12-28 的 5 条补录并核实于 2026-12-29）；包含 DeepSeek、Qwen、Kimi、GLM、Seedance 等国内主线，以及中国 AI 内容标识办法；部分事件没有易获取的一手页面，来源使用权威媒体报道（AP、Reuters、Guardian、BBC、CNBC、The Verge、SCMP 等）
- 少数原始公告已下线，来源改用权威媒体或官方产品页：新 Bing（The Verge）、Gemini 2.0（DeepMind 产品页）、DeepSeek 市场冲击（CNBC）
- 所有来源链接于 2026-12-17 校验，2026-12-29 补录的 5 条来源链接已校验；Meta、Guardian、AP、CISA 等站点会拦截脚本（400/401/403），但浏览器可正常打开

## 发布只读静态版（任意静态托管）

`export_static.py` 把当前数据库导出为 `dist/`：数据内嵌在 `data.js` 里，筛选在浏览器本地完成，页面没有增删改入口，不依赖后端。

```bash
python3 export_static.py
```

**更新流程：** 本地改数据（页面里编辑，或改 `seed.py` 后 `python3 seed.py --reset`）→ `python3 export_static.py` → 上传 `dist/`。静态站用相对路径引用资源，可直接部署在 GitHub Pages 的 `/ai-events/` 子路径下。

**上传方式（任选其一）：**

1. **GitHub Pages（已带自动部署 workflow）**：把仓库推到 GitHub → 仓库 Settings → Pages → Build and deployment → Source 选「GitHub Actions」；之后每次 `git push` 自动跑 `.github/workflows/pages.yml`（`python3 export_static.py` → 部署 `dist/`），地址为 `https://<用户名>.github.io/<仓库名>/`
2. **Netlify Drop（不需要账号、无需配置）**：打开 <https://app.netlify.com/drop>，把 `dist/` 文件夹（或 `ai-events-static.zip`）拖进去，立刻拿到链接
3. **Cloudflare Pages**：`npx wrangler pages deploy dist --project-name ai-events`（首次先 `npx wrangler login`）；或在 Worker & Pages 控制台连 Git 仓库，构建命令留空、输出目录填 `dist`
4. 临时分享（不用账号）：`cloudflared tunnel --url http://127.0.0.1:8000`（Quick Tunnel，地址每次重启都会变，电脑要开着）

## 目录结构

```
ai-events/
├── README.md            # 本文件：标准、用法、架构说明
├── requirements.txt
├── schema.sql           # 建表语句 + 领域词表（DDL）
├── db.py                # 数据访问层：所有 SQL 都在这里
├── main.py              # API 层：路由、校验、状态码
├── seed.py              # 种子数据导入
├── export_static.py     # 导出只读静态站
├── dist/                # 静态站产物（export 后生成，可上传）
├── ai_events.db         # SQLite 数据库（首次运行后生成）
└── static/
    ├── index.html       # 页面骨架
    ├── app.js           # fetch API、筛选、渲染、编辑器
    └── style.css
```

## 数据模型

三张表，一条事件可以属于多个领域（标准的多对多）：

```
events ──< event_fields >── fields
```

| 表 | 作用 | 关键列 |
|---|---|---|
| `events` | 事件本体 | `id` 主键、`date`、`actor`、`title`、`why`、`source_url` |
| `fields` | 领域词表，固定 9 类 | `id`、`name`（UNIQUE） |
| `event_fields` | 事件与领域的关联 | 复合主键 `(event_id, field_id)`，双外键 |

领域词表：`能力`、`研究范式`、`开源生态`、`产业格局`、`算力成本`、`监管政策`、`安全事件`、`产品应用`、`社会影响`。

## API

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/api/events?year=&field=&q=` | 列表 + 筛选 + 搜索 |
| GET | `/api/events/{id}` | 单条 |
| POST | `/api/events` | 新增，返回 201 |
| PUT | `/api/events/{id}` | 修改 |
| DELETE | `/api/events/{id}` | 删除，返回 204 |
| GET | `/api/stats` | 按年统计（GROUP BY） |
| GET | `/api/fields` | 领域词表 |

请求体示例：

```json
{
  "date": "2026-01-15",
  "actor": "OpenAI",
  "title": "一句话事件",
  "why": "它改变了什么",
  "source_url": "https://example.com",
  "fields": [1, 8]
}
```

## 数据库学习地图

| 概念 | 在项目里看哪里 |
|---|---|
| 表 / 行 / 列 | `schema.sql` 的 `events` 表 |
| 主键 / 自增 | `events.id INTEGER PRIMARY KEY AUTOINCREMENT` |
| CHECK 约束 | 日期格式 GLOB（`schema.sql` 的 `events.date`） |
| 外键 + 级联删除 | `event_fields.event_id REFERENCES events(id) ON DELETE CASCADE` |
| 多对多 | `events ↔ event_fields ↔ fields` |
| JOIN | `db._fields_by_event()` |
| GROUP BY 计数 | `db.stats()` 里按年 `COUNT(*)` |
| 索引 | `idx_events_date`、`idx_event_fields_field` |
| 参数化查询 | 全部 SQL 用 `?` 占位符，挡住 SQL 注入 |
| 事务 | `db.create_event()`：插事件 + 插关联，失败整体回滚 |
| N+1 问题 | `_fields_by_event()` 用一条 `IN (...)` 批量查，而不是每条事件查一次 |

## 维护节奏

- **每周**：花 15 分钟扫一手源（各公司官方博客、arXiv、监管公告），在页面上点「记录事件」
- **每月**：复盘一次分类和判断理由，补漏
- **每年 1 月**：回看全年，写年度综述；顺便把上一年漏掉的条目补齐

## 备份

数据库就是一个文件，备份即拷贝：

```bash
cp ai_events.db ai_events.db.bak
```
