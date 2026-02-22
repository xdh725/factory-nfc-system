# 工厂NFC工具管理系统 - 数据库设计

## 1. 数据库概述

### 1.1 技术选型

**数据库**: PostgreSQL 13+
**理由**:
- 开源免费, 功能强大
- ACID事务保证
- 支持JSON数据类型
- 丰富的索引类型
- 优秀的并发性能
- 成熟的主从复制方案

### 1.2 命名规范

| 对象类型 | 命名规则 | 示例 |
|---------|---------|------|
| 表名 | 小写蛇形命名法 | `operation_logs` |
| 字段名 | 小写蛇形命名法 | `created_at` |
| 主键 | `id` | `id BIGSERIAL PRIMARY KEY` |
| 外键 | `{表名}_id` | `user_id`, `tool_id` |
| 索引 | `idx_{表名}_{字段}` | `idx_tools_uid` |
| 唯一约束 | `uniq_{表名}_{字段}` | `uniq_users_uid` |

## 2. 数据库表设计

### 2.1 用户表 (users)

```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    uid_encrypted VARCHAR(255) NOT NULL,       -- 加密的UID
    uid_hash VARCHAR(64) NOT NULL UNIQUE,      -- UID哈希(用于快速查找)
    employee_id VARCHAR(50) UNIQUE,            -- 工号
    name VARCHAR(100) NOT NULL,                -- 姓名
    department VARCHAR(100),                   -- 部门
    role VARCHAR(20) NOT NULL DEFAULT 'user',  -- 角色: user/admin/maintenance
    status VARCHAR(20) NOT NULL DEFAULT 'active', -- 状态: active/disabled
    last_login_at TIMESTAMP,                   -- 最后登录时间
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 索引
CREATE INDEX idx_users_employee_id ON users(employee_id);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_role ON users(role);

-- 注释
COMMENT ON TABLE users IS '用户表';
COMMENT ON COLUMN users.uid_encrypted IS '加密存储的NFC标签UID';
COMMENT ON COLUMN users.uid_hash IS 'UID的SHA256哈希,用于快速查找';
```

### 2.2 工具表 (tools)

```sql
CREATE TABLE tools (
    id BIGSERIAL PRIMARY KEY,
    uid_encrypted VARCHAR(255) NOT NULL,
    uid_hash VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,               -- 工具名称
    model VARCHAR(100),                       -- 型号
    category VARCHAR(100),                    -- 分类
    zone_id BIGINT REFERENCES zones(id),      -- 所属区域
    location VARCHAR(200),                    -- 具体位置描述
    status VARCHAR(20) NOT NULL DEFAULT 'available', -- available/borrowed/maintenance/scrapped
    current_user_id BIGINT REFERENCES users(id), -- 当前借用人
    borrowed_at TIMESTAMP,                    -- 借出时间
    borrowed_from VARCHAR(200),               -- 借出位置
    returned_at TIMESTAMP,                    -- 归还时间
    borrow_count INTEGER DEFAULT 0,           -- 借用次数
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 索引
CREATE INDEX idx_tools_uid ON tools(uid_hash);
CREATE INDEX idx_tools_status ON tools(status);
CREATE INDEX idx_tools_category ON tools(category);
CREATE INDEX idx_tools_zone ON tools(zone_id);
CREATE INDEX idx_tools_current_user ON tools(current_user_id);

-- 全文搜索索引
CREATE INDEX idx_tools_name_fts ON tools USING gin(to_tsvector('simple', name));

COMMENT ON TABLE tools IS '工具表';
COMMENT ON COLUMN tools.status IS '工具状态: available(在库)/borrowed(已借出)/maintenance(维修中)/scrapped(已报废)';
```

### 2.3 操作日志表 (operation_logs)

```sql
CREATE TABLE operation_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    tool_id BIGINT NOT NULL REFERENCES tools(id),
    operation_type VARCHAR(20) NOT NULL,      -- borrow/return/register/maintenance
    zone_id BIGINT REFERENCES zones(id),
    reader_address INTEGER,                   -- 读卡器地址
    success BOOLEAN NOT NULL DEFAULT true,
    error_message TEXT,
    operation_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB                            -- 额外元数据
);

-- 索引
CREATE INDEX idx_operation_logs_user ON operation_logs(user_id);
CREATE INDEX idx_operation_logs_tool ON operation_logs(tool_id);
CREATE INDEX idx_operation_logs_time ON operation_logs(operation_time DESC);
CREATE INDEX idx_operation_logs_type ON operation_logs(operation_type);
CREATE INDEX idx_operation_logs_zone ON operation_logs(zone_id);

-- 分区表 (按月分区, 提升查询性能)
-- CREATE TABLE operation_logs_y2024m01 PARTITION OF operation_logs
--     FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

COMMENT ON TABLE operation_logs IS '操作日志表';
COMMENT ON COLUMN operation_logs.operation_type IS '操作类型: borrow(借出)/return(归还)/register(注册)/maintenance(维护)';
COMMENT ON COLUMN operation_logs.metadata IS 'JSON格式存储额外信息, 如 {"borrow_duration": 3600}';
```

### 2.4 区域表 (zones)

```sql
CREATE TABLE zones (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,        -- 区域名称
    description TEXT,
    location VARCHAR(200),                    -- 位置描述
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_zones_name ON zones(name);

COMMENT ON TABLE zones IS '区域表';
```

### 2.5 读卡器表 (readers)

```sql
CREATE TABLE readers (
    id BIGSERIAL PRIMARY KEY,
    address INTEGER NOT NULL UNIQUE,          -- RS485地址 (1-30)
    name VARCHAR(100) NOT NULL,
    zone_id BIGINT REFERENCES zones(id),
    model VARCHAR(100),
    status VARCHAR(20) NOT NULL DEFAULT 'online', -- online/offline/fault
    ip_address VARCHAR(50),                   -- 边缘网关IP
    last_heartbeat TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_readers_address ON readers(address);
CREATE INDEX idx_readers_zone ON readers(zone_id);
CREATE INDEX idx_readers_status ON readers(status);

COMMENT ON TABLE readers IS 'NFC读卡器表';
```

### 2.6 系统配置表 (system_config)

```sql
CREATE TABLE system_config (
    id BIGSERIAL PRIMARY KEY,
    key VARCHAR(100) NOT NULL UNIQUE,
    value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 默认配置
INSERT INTO system_config (key, value, description) VALUES
('session_timeout', '30', '会话超时时间(秒)'),
('allow_cross_return', 'false', '是否允许跨用户归还'),
('max_borrow_duration', '28800', '最大借用时长(秒), 默认8小时'),
('reader_poll_interval', '1000', '读卡器轮询间隔(毫秒)'),
('data_retention_days', '365', '数据保留天数'),
('enable_alerts', 'true', '是否启用告警');

COMMENT ON TABLE system_config IS '系统配置表';
```

### 2.7 告警记录表 (alerts)

```sql
CREATE TABLE alerts (
    id BIGSERIAL PRIMARY KEY,
    alert_type VARCHAR(50) NOT NULL,          -- tool_overdue/device_offline/abnormal_operation
    severity VARCHAR(20) NOT NULL,            -- info/warning/error/critical
    title VARCHAR(200) NOT NULL,
    message TEXT,
    entity_type VARCHAR(50),                  -- user/tool/reader
    entity_id BIGINT,
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_alerts_type ON alerts(alert_type);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_resolved ON alerts(resolved);
CREATE INDEX idx_alerts_created ON alerts(created_at DESC);

COMMENT ON TABLE alerts IS '告警记录表';
```

### 2.8 会话表 (sessions)

```sql
CREATE TABLE sessions (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    reader_address INTEGER NOT NULL,
    zone_id BIGINT REFERENCES zones(id),
    session_start TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    session_end TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'active', -- active/completed/timeout
    ip_address INET,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_sessions_user ON sessions(user_id);
CREATE INDEX idx_sessions_reader ON sessions(reader_address);
CREATE INDEX idx_sessions_status ON sessions(status);
CREATE INDEX idx_sessions_start ON sessions(session_start DESC);

-- 自动清理过期会话(24小时)
CREATE INDEX idx_sessions_expiry ON sessions(session_start)
    WHERE session_end IS NULL;

COMMENT ON TABLE sessions IS '用户会话表';
```

## 3. ER图

```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│    users    │         │    tools    │         │    zones    │
├─────────────┤         ├─────────────┤         ├─────────────┤
│ id (PK)     │         │ id (PK)     │         │ id (PK)     │
│ uid_hash    │         │ uid_hash    │         │ name        │
│ employee_id │         │ name        │         │ description │
│ name        │         │ status      │         └──────┬──────┘
│ role        │         │ zone_id (FK)│────┐         │
│ status      │         │ current_user │    │         │
└──────┬──────┘         └──────┬───────┘    │         │
       │                       │            │         │
       │                       │            │         │
       │              ┌────────┴─────┐      │         │
       │              │              │      │         │
       ▼              ▼              ▼      ▼         ▼
┌─────────────────────────────────────────────────────┐
│               operation_logs                         │
├─────────────────────────────────────────────────────┤
│ id (PK)                                            │
│ user_id (FK)                                       │
│ tool_id (FK)                                       │
│ operation_type                                     │
│ zone_id (FK)                                       │
│ operation_time                                     │
└─────────────────────────────────────────────────────┘
```

## 4. 数据库函数与触发器

### 4.1 自动更新 updated_at

```sql
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 为需要的表添加触发器
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tools_updated_at
    BEFORE UPDATE ON tools
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_zones_updated_at
    BEFORE UPDATE ON zones
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

### 4.2 工具借出触发器

```sql
CREATE OR REPLACE FUNCTION log_tool_borrow()
RETURNS TRIGGER AS $$
BEGIN
    -- 当工具状态变为borrowed时, 记录日志
    IF NEW.status = 'borrowed' AND OLD.status != 'borrowed' THEN
        INSERT INTO operation_logs (user_id, tool_id, operation_type, zone_id, reader_address)
        VALUES (NEW.current_user_id, NEW.id, 'borrow',
                (SELECT zone_id FROM readers WHERE address = NEW.borrowed_from),
                CAST(NEW.borrowed_from AS INTEGER));
    END IF;

    -- 当工具状态变为available时, 记录归还日志
    IF NEW.status = 'available' AND OLD.status = 'borrowed' THEN
        INSERT INTO operation_logs (user_id, tool_id, operation_type, zone_id)
        VALUES (OLD.current_user_id, NEW.id, 'return', NEW.zone_id);
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_tool_status_change
    AFTER UPDATE ON tools
    FOR EACH ROW
    EXECUTE FUNCTION log_tool_borrow();
```

### 4.3 获取工具状态函数

```sql
CREATE OR REPLACE FUNCTION get_tool_status(p_tool_id BIGINT)
RETURNS TABLE(
    tool_name VARCHAR,
    status VARCHAR,
    current_user VARCHAR,
    borrowed_duration INTERVAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        t.name,
        t.status,
        u.name,
        CURRENT_TIMESTAMP - t.borrowed_at
    FROM tools t
    LEFT JOIN users u ON t.current_user_id = u.id
    WHERE t.id = p_tool_id;
END;
$$ LANGUAGE plpgsql;
```

## 5. 视图设计

### 5.1 工具详情视图

```sql
CREATE VIEW v_tool_details AS
SELECT
    t.id,
    t.name,
    t.model,
    t.category,
    z.name AS zone_name,
    t.location,
    t.status,
    u.name AS current_user_name,
    u.employee_id AS current_user_employee_id,
    t.borrowed_at,
    t.borrow_count,
    t.created_at
FROM tools t
LEFT JOIN zones z ON t.zone_id = z.id
LEFT JOIN users u ON t.current_user_id = u.id;
```

### 5.2 用户操作统计视图

```sql
CREATE VIEW v_user_statistics AS
SELECT
    u.id,
    u.name,
    u.employee_id,
    u.department,
    COUNT(CASE WHEN ol.operation_type = 'borrow' THEN 1 END) AS borrow_count,
    COUNT(CASE WHEN ol.operation_type = 'return' THEN 1 END) AS return_count,
    MAX(ol.operation_time) AS last_operation_time
FROM users u
LEFT JOIN operation_logs ol ON u.id = ol.user_id
GROUP BY u.id, u.name, u.employee_id, u.department;
```

### 5.3 区域热度视图

```sql
CREATE VIEW v_zone_heatmap AS
SELECT
    z.id,
    z.name,
    COUNT(ol.id) AS operation_count,
    COUNT(DISTINCT ol.user_id) AS unique_users,
    COUNT(DISTINCT ol.tool_id) AS unique_tools,
    DATE_TRUNC('day', ol.operation_time) AS operation_date
FROM zones z
LEFT JOIN operation_logs ol ON z.id = ol.zone_id
WHERE ol.operation_time >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY z.id, z.name, DATE_TRUNC('day', ol.operation_time);
```

## 6. 数据库优化

### 6.1 索引优化策略

```sql
-- 复合索引 (常用查询组合)
CREATE INDEX idx_operation_logs_user_time
    ON operation_logs(user_id, operation_time DESC);

CREATE INDEX idx_operation_logs_tool_time
    ON operation_logs(tool_id, operation_time DESC);

CREATE INDEX idx_tools_status_zone
    ON tools(status, zone_id) WHERE status = 'available';

-- 部分索引 (只索引活跃数据)
CREATE INDEX idx_active_sessions
    ON sessions(user_id, session_start)
    WHERE status = 'active' AND session_end IS NULL;

-- 表达式索引
CREATE INDEX idx_tools_name_lower
    ON tools(LOWER(name));
```

### 6.2 查询优化示例

```sql
-- 使用EXPLAIN ANALYZE分析查询
EXPLAIN ANALYZE
SELECT t.name, u.name
FROM tools t
JOIN users u ON t.current_user_id = u.id
WHERE t.status = 'borrowed'
  AND t.zone_id = 1;

-- 创建适当的物化视图用于复杂报表
CREATE MATERIALIZED VIEW mv_daily_statistics AS
SELECT
    DATE(operation_time) AS stat_date,
    COUNT(*) FILTER (WHERE operation_type = 'borrow') AS daily_borrows,
    COUNT(*) FILTER (WHERE operation_type = 'return') AS daily_returns,
    COUNT(DISTINCT user_id) AS active_users
FROM operation_logs
GROUP BY DATE(operation_time);

-- 定期刷新物化视图
REFRESH MATERIALIZED VIEW mv_daily_statistics;
```

### 6.3 数据归档策略

```sql
-- 归档一年前的操作日志
CREATE TABLE operation_logs_archive (LIKE operation_logs INCLUDING ALL);

-- 移动旧数据
INSERT INTO operation_logs_archive
SELECT * FROM operation_logs
WHERE operation_time < CURRENT_DATE - INTERVAL '1 year';

-- 删除已归档数据
DELETE FROM operation_logs
WHERE operation_time < CURRENT_DATE - INTERVAL '1 year';

-- 或使用分区表自动管理
-- ALTER TABLE operation_logs DETACH PARTITION operation_logs_y2023m01;
```

## 7. 数据字典

### 7.1 用户表字典

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| id | BIGINT | 主键ID | 1001 |
| uid_encrypted | VARCHAR(255) | 加密UID | gAAAAABh... |
| uid_hash | VARCHAR(64) | UID哈希 | a1b2c3d4... |
| employee_id | VARCHAR(50) | 工号 | EMP001 |
| name | VARCHAR(100) | 姓名 | 张三 |
| department | VARCHAR(100) | 部门 | 生产部 |
| role | VARCHAR(20) | 角色 | user |
| status | VARCHAR(20) | 状态 | active |

### 7.2 工具表字典

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| id | BIGINT | 主键ID | 2001 |
| uid_hash | VARCHAR(64) | UID哈希 | e5f6g7h8... |
| name | VARCHAR(200) | 工具名称 | 扳手10号 |
| model | VARCHAR(100) | 型号 | BW-10 |
| category | VARCHAR(100) | 分类 | 手动工具 |
| status | VARCHAR(20) | 状态 | available |
| current_user_id | BIGINT | 当前借用人ID | 1001 |
| borrow_count | INTEGER | 借用次数 | 15 |

## 8. 备份与恢复

### 8.1 备份策略

```bash
# 全量备份 (每天凌晨2点)
pg_dump -h localhost -U postgres -d factory_nfc -Fc -f /backup/factory_nfc_$(date +%Y%m%d).dump

# 增量备份 (基于WAL归档)
# postgresql.conf 配置:
# wal_level = replica
# archive_mode = on
# archive_command = 'cp %p /backup/wal/%f'
```

### 8.2 恢复流程

```bash
# 恢复全量备份
pg_restore -h localhost -U postgres -d factory_nfc_new /backup/factory_nfc_20240127.dump

# 恢复WAL日志
# 配置 recovery.conf 指向WAL归档目录
```

---

**文档版本**: v1.0
**创建日期**: 2026-01-27
**最后更新**: 2026-01-27
**作者**: Claude Code Assistant
