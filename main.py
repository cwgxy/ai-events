"""API 层：只负责 HTTP 相关的事。

职责边界：
  - 本文件：校验请求、调用 db、返回 JSON / 状态码。不写 SQL。
  - db.py：写 SQL、管事务。不碰 HTTP。
"""

from __future__ import annotations

import sqlite3
from contextlib import asynccontextmanager
from datetime import date as date_cls
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

import db

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()  # 启动时建表（语句可重复执行）
    yield


app = FastAPI(
    title="AI 大事件",
    description="记录 2017 年 Transformer 以来改变 AI 走向的节点。",
    version="0.1.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def no_cache_static(request, call_next):
    """本地开发用：HTML/CSS/JS 每次都向服务端确认，避免改完样式刷新不生效。"""
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.endswith((".html", ".css", ".js")):
        response.headers["Cache-Control"] = "no-cache, must-revalidate"
    return response


class EventIn(BaseModel):
    """新增/修改事件的请求体。Pydantic 负责第一层校验。"""

    date: str = Field(description="YYYY-MM-DD")
    actor: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=200)
    why: str = Field(min_length=1, max_length=500)
    source_url: str | None = Field(default=None, max_length=500)
    fields: list[int] = Field(default_factory=list, description="领域 id 列表")

    @field_validator("date")
    @classmethod
    def _check_date(cls, value: str) -> str:
        try:
            date_cls.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("日期格式必须是 YYYY-MM-DD") from exc
        return value


@app.get("/api/fields")
def api_fields():
    return db.list_fields()


@app.get("/api/stats")
def api_stats():
    return db.stats()


@app.get("/api/events")
def api_list_events(
    year: str | None = Query(default=None, description="四位年份，如 2024"),
    field: int | None = Query(default=None, description="领域 id"),
    q: str | None = Query(default=None, description="搜索标题、主体、判断理由"),
):
    return db.list_events(year=year, field_id=field, q=q)


@app.get("/api/events/{event_id}")
def api_get_event(event_id: int):
    event = db.get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="事件不存在")
    return event


@app.post("/api/events", status_code=201)
def api_create_event(payload: EventIn):
    try:
        return db.create_event(payload.model_dump())
    except sqlite3.IntegrityError as exc:
        # 例如传了不存在的领域 id，外键会拒绝
        raise HTTPException(status_code=400, detail=f"数据不合法：{exc}") from exc


@app.put("/api/events/{event_id}")
def api_update_event(event_id: int, payload: EventIn):
    try:
        event = db.update_event(event_id, payload.model_dump())
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=400, detail=f"数据不合法：{exc}") from exc
    if event is None:
        raise HTTPException(status_code=404, detail="事件不存在")
    return event


@app.delete("/api/events/{event_id}", status_code=204)
def api_delete_event(event_id: int):
    if not db.delete_event(event_id):
        raise HTTPException(status_code=404, detail="事件不存在")


# 静态页面挂在最后，/* 的挂载不会吞掉前面注册的 /api 与 /docs
app.mount("/", StaticFiles(directory=str(BASE_DIR / "static"), html=True), name="static")
