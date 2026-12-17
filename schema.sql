-- AI 大事件 · 数据库结构（SQLite）
--
-- 由 db.init_db() 在每次启动时执行，所有语句都可重复执行。
-- 注意：外键约束必须每个连接单独打开，见 db.py 的 _connect()。

CREATE TABLE IF NOT EXISTS events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    -- 用 TEXT 存 ISO 日期，排序和按年截取都直接可用
    date       TEXT    NOT NULL CHECK (date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    actor      TEXT    NOT NULL,
    title      TEXT    NOT NULL,
    why        TEXT    NOT NULL,
    source_url TEXT,
    created_at TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- 领域词表：固定 9 类，避免分类失控
CREATE TABLE IF NOT EXISTS fields (
    id   INTEGER PRIMARY KEY,
    name TEXT    NOT NULL UNIQUE
);

INSERT OR IGNORE INTO fields (id, name) VALUES
    (1, '能力'),
    (2, '研究范式'),
    (3, '开源生态'),
    (4, '产业格局'),
    (5, '算力成本'),
    (6, '监管政策'),
    (7, '安全事件'),
    (8, '产品应用'),
    (9, '社会影响');

-- 多对多：一条事件可以属于多个领域
CREATE TABLE IF NOT EXISTS event_fields (
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    field_id INTEGER NOT NULL REFERENCES fields(id) ON DELETE CASCADE,
    PRIMARY KEY (event_id, field_id)
);

-- 列表默认按日期倒序，索引让「按年筛选 + 排序」不必全表扫描
CREATE INDEX IF NOT EXISTS idx_events_date ON events(date DESC);
CREATE INDEX IF NOT EXISTS idx_event_fields_field ON event_fields(field_id);
