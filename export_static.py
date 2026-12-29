"""把 ai_events.db 导出为只读静态站到 dist/（供 Cloudflare Pages 等静态托管）。

用法：
    python3 export_static.py

dist/ 不依赖后端：数据内嵌在 data.js，app.js 检测到 window.__AI_EVENTS__ 后走本地筛选，
并隐藏全部编辑入口。
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path

import db

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DIST_DIR = BASE_DIR / "dist"
COPY_FILES = ("app.js", "style.css", "favicon.svg", "og-image.png")


def main() -> None:
    db.init_db()
    payload = {
        "fields": db.list_fields(),
        "events": db.list_events(),
        "stats": db.stats(),
    }

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    for name in COPY_FILES:
        shutil.copy2(STATIC_DIR / name, DIST_DIR / name)

    data_text = "window.__AI_EVENTS__ = " + json.dumps(payload, ensure_ascii=False) + ";\n"
    (DIST_DIR / "data.js").write_text(data_text, encoding="utf-8")
    data_version = hashlib.sha256(data_text.encode("utf-8")).hexdigest()[:8]

    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    script = re.search(r'<script src="[^"]*app\.js[^"]*"></script>', html)
    if script is None:
        raise SystemExit("index.html 里找不到 app.js 的 script 标签，无法注入 data.js")
    html = (
        html[: script.start()]
        + f'<script src="data.js?v={data_version}"></script>\n'
        + html[script.start() :]
    )
    (DIST_DIR / "index.html").write_text(html, encoding="utf-8")

    # Cloudflare Pages 的响应头（可选，安全默认）
    (DIST_DIR / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n",
        encoding="utf-8",
    )

    print(f"已导出静态站：{DIST_DIR}")
    print(f"  事件 {len(payload['events'])} 条 · 领域 {len(payload['fields'])} 个")
    print("上传：npx wrangler pages deploy dist --project-name ai-events")


if __name__ == "__main__":
    main()
