"""数据访问层：项目里所有 SQL 都写在这个文件。

main.py 只调用这里的函数，不知道 SQLite 的存在；
这里只接收普通 Python 参数，不知道 HTTP 的存在。
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "ai_events.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def _connect() -> sqlite3.Connection:
    """每次操作开一个新连接。SQLite 很轻，这样最简单也最不容易出错。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # 查询结果可以按列名取值
    conn.execute("PRAGMA foreign_keys = ON")  # SQLite 默认关闭外键，必须手动打开
    return conn


@contextmanager
def get_conn():
    """连接 + 自动提交/回滚。

    正常结束 -> COMMIT；抛异常 -> ROLLBACK，然后把异常继续往上抛。
    用法：with get_conn() as conn: ...
    """
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """建表 + 写入领域词表。可重复执行。"""
    with get_conn() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def list_fields() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT id, name FROM fields ORDER BY id").fetchall()
    return [dict(row) for row in rows]


def _fields_by_event(conn: sqlite3.Connection, event_ids: list[int]) -> dict[int, list[dict]]:
    """一次把多条事件的领域查出来，避免「每条事件查一次」的 N+1 问题。"""
    if not event_ids:
        return {}
    placeholders = ",".join("?" * len(event_ids))
    rows = conn.execute(
        f"""
        SELECT ef.event_id, f.id, f.name
        FROM event_fields ef
        JOIN fields f ON f.id = ef.field_id
        WHERE ef.event_id IN ({placeholders})
        ORDER BY f.id
        """,
        event_ids,
    ).fetchall()

    result: dict[int, list[dict]] = {event_id: [] for event_id in event_ids}
    for row in rows:
        result[row["event_id"]].append({"id": row["id"], "name": row["name"]})
    return result


def list_events(
    year: str | None = None,
    field_id: int | None = None,
    q: str | None = None,
) -> list[dict]:
    """按年份、领域、关键词筛选事件，日期倒序。"""
    where: list[str] = []
    params: list[object] = []

    if year:
        where.append("substr(e.date, 1, 4) = ?")
        params.append(year)
    if field_id:
        where.append(
            "EXISTS (SELECT 1 FROM event_fields ef "
            "WHERE ef.event_id = e.id AND ef.field_id = ?)"
        )
        params.append(field_id)
    if q:
        like = f"%{q}%"
        where.append("(e.title LIKE ? OR e.actor LIKE ? OR e.why LIKE ?)")
        params.extend([like, like, like])

    sql = "SELECT e.* FROM events e"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY e.date DESC, e.id DESC"

    with get_conn() as conn:
        events = [dict(row) for row in conn.execute(sql, params).fetchall()]
        tag_map = _fields_by_event(conn, [event["id"] for event in events])

    for event in events:
        event["fields"] = tag_map.get(event["id"], [])
    return events


def get_event(event_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        if row is None:
            return None
        event = dict(row)
        event["fields"] = _fields_by_event(conn, [event_id]).get(event_id, [])
    return event


def _replace_fields(conn: sqlite3.Connection, event_id: int, field_ids: list[int]) -> None:
    """重设一条事件的领域关联。去重，避免主键冲突。"""
    conn.execute("DELETE FROM event_fields WHERE event_id = ?", (event_id,))
    unique_ids = list(dict.fromkeys(field_ids))
    conn.executemany(
        "INSERT INTO event_fields (event_id, field_id) VALUES (?, ?)",
        [(event_id, field_id) for field_id in unique_ids],
    )


def create_event(data: dict) -> dict:
    """新增事件 + 领域关联，同一个事务：任何一步失败都整体回滚。"""
    with get_conn() as conn:
        cursor = conn.execute(
            """
            INSERT INTO events (date, actor, title, why, source_url)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                data["date"],
                data["actor"],
                data["title"],
                data["why"],
                data.get("source_url") or None,
            ),
        )
        event_id = cursor.lastrowid
        _replace_fields(conn, event_id, data.get("fields", []))

    event = get_event(event_id)
    assert event is not None
    return event


def update_event(event_id: int, data: dict) -> dict | None:
    with get_conn() as conn:
        cursor = conn.execute(
            """
            UPDATE events
               SET date = ?, actor = ?, title = ?, why = ?, source_url = ?
             WHERE id = ?
            """,
            (
                data["date"],
                data["actor"],
                data["title"],
                data["why"],
                data.get("source_url") or None,
                event_id,
            ),
        )
        if cursor.rowcount == 0:
            return None
        _replace_fields(conn, event_id, data.get("fields", []))

    return get_event(event_id)


def delete_event(event_id: int) -> bool:
    with get_conn() as conn:
        cursor = conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    return cursor.rowcount > 0  # event_fields 由外键 ON DELETE CASCADE 一并删除


def stats() -> list[dict]:
    """按年统计：GROUP BY。"""
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT substr(date, 1, 4) AS year,
                   COUNT(*)            AS total
              FROM events
             GROUP BY year
             ORDER BY year
            """
        ).fetchall()
    return [dict(row) for row in rows]
