# 工厂NFC工具管理系统 - API接口文档

## 1. API概述

### 1.1 基本信息

- **协议**: HTTP/HTTPS
- **数据格式**: JSON
- **字符编码**: UTF-8
- **基础路径**: `/api/v1`
- **认证方式**: JWT Bearer Token

### 1.2 通用响应格式

**成功响应**:
```json
{
    "success": true,
    "data": {},
    "message": "操作成功",
    "timestamp": "2026-01-27T10:30:00Z"
}
```

**错误响应**:
```json
{
    "success": false,
    "error": {
        "code": "ERROR_CODE",
        "message": "错误描述",
        "details": {}
    },
    "timestamp": "2026-01-27T10:30:00Z"
}
```

### 1.3 HTTP状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 禁止访问 |
| 404 | 资源不存在 |
| 409 | 资源冲突 |
| 500 | 服务器错误 |

### 1.4 错误码定义

| 错误码 | 说明 |
|--------|------|
| AUTH_001 | Token无效或过期 |
| AUTH_002 | 用户名或密码错误 |
| USER_001 | 用户不存在 |
| USER_002 | 用户已禁用 |
| TOOL_001 | 工具不存在 |
| TOOL_002 | 工具已被借出 |
| TOOL_003 | 工具未归还 |
| OP_001 | 操作失败 |
| OP_002 | 会话超时 |

## 2. 认证接口

### 2.1 用户登录

**请求**:
```
POST /api/v1/auth/login
Content-Type: application/json

{
    "username": "admin",
    "password": "password123"
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "user": {
            "id": 1,
            "username": "admin",
            "name": "管理员",
            "role": "admin"
        },
        "expires_at": "2026-01-27T18:30:00Z"
    }
}
```

### 2.2 Token刷新

**请求**:
```
POST /api/v1/auth/refresh
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "token": "new_token_here...",
        "expires_at": "2026-01-27T19:30:00Z"
    }
}
```

### 2.3 用户登出

**请求**:
```
POST /api/v1/auth/logout
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "message": "登出成功"
}
```

## 3. 用户管理接口

### 3.1 获取用户列表

**请求**:
```
GET /api/v1/users?page=1&page_size=20&role=user&status=active
Authorization: Bearer {token}
```

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | integer | 否 | 页码, 默认1 |
| page_size | integer | 否 | 每页数量, 默认20 |
| role | string | 否 | 角色筛选 |
| status | string | 否 | 状态筛选 |
| search | string | 否 | 搜索关键词 |

**响应**:
```json
{
    "success": true,
    "data": {
        "total": 150,
        "page": 1,
        "page_size": 20,
        "items": [
            {
                "id": 1,
                "employee_id": "EMP001",
                "name": "张三",
                "department": "生产部",
                "role": "user",
                "status": "active",
                "last_login_at": "2026-01-27T09:00:00Z",
                "created_at": "2026-01-01T00:00:00Z"
            }
        ]
    }
}
```

### 3.2 创建用户

**请求**:
```
POST /api/v1/users
Authorization: Bearer {token}
Content-Type: application/json

{
    "employee_id": "EMP002",
    "name": "李四",
    "department": "生产部",
    "role": "user",
    "uid": "04123456789ABCDEF"
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "id": 2,
        "employee_id": "EMP002",
        "name": "李四",
        "department": "生产部",
        "role": "user",
        "status": "active",
        "created_at": "2026-01-27T10:30:00Z"
    },
    "message": "用户创建成功"
}
```

### 3.3 获取用户详情

**请求**:
```
GET /api/v1/users/{user_id}
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "id": 1,
        "employee_id": "EMP001",
        "name": "张三",
        "department": "生产部",
        "role": "user",
        "status": "active",
        "statistics": {
            "borrow_count": 45,
            "return_count": 43,
            "overdue_count": 2
        },
        "last_login_at": "2026-01-27T09:00:00Z",
        "created_at": "2026-01-01T00:00:00Z"
    }
}
```

### 3.4 更新用户

**请求**:
```
PUT /api/v1/users/{user_id}
Authorization: Bearer {token}
Content-Type: application/json

{
    "name": "张三丰",
    "department": "生产一部"
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "id": 1,
        "employee_id": "EMP001",
        "name": "张三丰",
        "department": "生产一部"
    },
    "message": "用户更新成功"
}
```

### 3.5 禁用/启用用户

**请求**:
```
PATCH /api/v1/users/{user_id}/status
Authorization: Bearer {token}
Content-Type: application/json

{
    "status": "disabled"
}
```

**响应**:
```json
{
    "success": true,
    "message": "用户已禁用"
}
```

### 3.6 删除用户

**请求**:
```
DELETE /api/v1/users/{user_id}
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "message": "用户删除成功"
}
```

## 4. 工具管理接口

### 4.1 获取工具列表

**请求**:
```
GET /api/v1/tools?page=1&page_size=20&status=available&category=手动工具
Authorization: Bearer {token}
```

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | integer | 否 | 页码 |
| page_size | integer | 否 | 每页数量 |
| status | string | 否 | 状态筛选 |
| category | string | 否 | 分类筛选 |
| zone_id | integer | 否 | 区域筛选 |
| search | string | 否 | 搜索关键词 |

**响应**:
```json
{
    "success": true,
    "data": {
        "total": 500,
        "page": 1,
        "page_size": 20,
        "items": [
            {
                "id": 1,
                "name": "扳手10号",
                "model": "BW-10",
                "category": "手动工具",
                "zone": {
                    "id": 1,
                    "name": "区域A"
                },
                "location": "工具柜1-层3",
                "status": "available",
                "current_user": null,
                "borrow_count": 15
            }
        ]
    }
}
```

### 4.2 创建工具

**请求**:
```
POST /api/v1/tools
Authorization: Bearer {token}
Content-Type: application/json

{
    "name": "扳手12号",
    "model": "BW-12",
    "category": "手动工具",
    "zone_id": 1,
    "location": "工具柜1-层4",
    "uid": "04FEDCBA98765432"
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "id": 2,
        "name": "扳手12号",
        "model": "BW-12",
        "status": "available",
        "created_at": "2026-01-27T10:30:00Z"
    },
    "message": "工具创建成功"
}
```

### 4.3 获取工具详情

**请求**:
```
GET /api/v1/tools/{tool_id}
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "id": 1,
        "name": "扳手10号",
        "model": "BW-10",
        "category": "手动工具",
        "zone": {
            "id": 1,
            "name": "区域A"
        },
        "location": "工具柜1-层3",
        "status": "borrowed",
        "current_user": {
            "id": 1,
            "name": "张三",
            "employee_id": "EMP001"
        },
        "borrowed_at": "2026-01-27T08:00:00Z",
        "borrowed_from": "区域A-工具柜1",
        "borrow_count": 15,
        "created_at": "2026-01-01T00:00:00Z"
    }
}
```

### 4.4 更新工具

**请求**:
```
PUT /api/v1/tools/{tool_id}
Authorization: Bearer {token}
Content-Type: application/json

{
    "location": "工具柜2-层1",
    "status": "maintenance"
}
```

**响应**:
```json
{
    "success": true,
    "message": "工具更新成功"
}
```

### 4.5 删除工具

**请求**:
```
DELETE /api/v1/tools/{tool_id}
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "message": "工具删除成功"
}
```

## 5. 借还操作接口

### 5.1 借出工具

**请求**:
```
POST /api/v1/operations/borrow
Authorization: Bearer {token}
Content-Type: application/json

{
    "user_uid": "04123456789ABCDEF",
    "tool_uid": "04FEDCBA98765432",
    "reader_address": 1,
    "zone_id": 1
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "operation_id": 1234,
        "user": {
            "id": 1,
            "name": "张三"
        },
        "tool": {
            "id": 1,
            "name": "扳手10号"
        },
        "borrowed_at": "2026-01-27T10:30:00Z",
        "zone": "区域A",
        "reader_address": 1
    },
    "message": "工具借出成功"
}
```

### 5.2 归还工具

**请求**:
```
POST /api/v1/operations/return
Authorization: Bearer {token}
Content-Type: application/json

{
    "user_uid": "04123456789ABCDEF",
    "tool_uid": "04FEDCBA98765432",
    "reader_address": 1,
    "zone_id": 1
}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "operation_id": 1235,
        "user": {
            "id": 1,
            "name": "张三"
        },
        "tool": {
            "id": 1,
            "name": "扳手10号"
        },
        "returned_at": "2026-01-27T11:30:00Z",
        "borrow_duration": 3600,
        "zone": "区域A"
    },
    "message": "工具归还成功"
}
```

## 6. 操作记录接口

### 6.1 查询操作记录

**请求**:
```
GET /api/v1/operations/logs?page=1&page_size=20&user_id=1&operation_type=borrow&start_date=2026-01-01&end_date=2026-01-27
Authorization: Bearer {token}
```

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | integer | 否 | 页码 |
| page_size | integer | 否 | 每页数量 |
| user_id | integer | 否 | 用户ID筛选 |
| tool_id | integer | 否 | 工具ID筛选 |
| operation_type | string | 否 | 操作类型: borrow/return |
| zone_id | integer | 否 | 区域ID筛选 |
| start_date | string | 否 | 开始日期 (YYYY-MM-DD) |
| end_date | string | 否 | 结束日期 (YYYY-MM-DD) |

**响应**:
```json
{
    "success": true,
    "data": {
        "total": 1500,
        "page": 1,
        "page_size": 20,
        "items": [
            {
                "id": 1234,
                "user": {
                    "id": 1,
                    "name": "张三",
                    "employee_id": "EMP001"
                },
                "tool": {
                    "id": 1,
                    "name": "扳手10号",
                    "model": "BW-10"
                },
                "operation_type": "borrow",
                "zone": {
                    "id": 1,
                    "name": "区域A"
                },
                "reader_address": 1,
                "success": true,
                "operation_time": "2026-01-27T10:30:00Z"
            }
        ]
    }
}
```

### 6.2 导出操作记录

**请求**:
```
GET /api/v1/operations/logs/export?format=csv&start_date=2026-01-01&end_date=2026-01-27
Authorization: Bearer {token}
```

**响应**:
```
Content-Type: text/csv
Content-Disposition: attachment; filename="operation_logs_20260127.csv"

操作时间,用户姓名,工号,工具名称,操作类型,区域
2026-01-27 10:30:00,张三,EMP001,扳手10号,借出,区域A
2026-01-27 11:30:00,张三,EMP001,扳手10号,归还,区域A
```

## 7. 统计报表接口

### 7.1 工具借用统计

**请求**:
```
GET /api/v1/statistics/tools?start_date=2026-01-01&end_date=2026-01-27
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "total_tools": 500,
        "available_tools": 420,
        "borrowed_tools": 75,
        "maintenance_tools": 5,
        "top_borrowed_tools": [
            {
                "id": 1,
                "name": "扳手10号",
                "borrow_count": 150
            }
        ],
        "borrow_by_category": {
            "手动工具": 300,
            "电动工具": 120,
            "测量工具": 80
        }
    }
}
```

### 7.2 用户使用统计

**请求**:
```
GET /api/v1/statistics/users?start_date=2026-01-01&end_date=2026-01-27&top=10
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "total_active_users": 120,
        "top_users": [
            {
                "id": 1,
                "name": "张三",
                "employee_id": "EMP001",
                "borrow_count": 45,
                "return_count": 43,
                "avg_borrow_duration": 7200
            }
        ]
    }
}
```

### 7.3 区域热度统计

**请求**:
```
GET /api/v1/statistics/zones?start_date=2026-01-01&end_date=2026-01-27
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "zones": [
            {
                "id": 1,
                "name": "区域A",
                "operation_count": 1500,
                "unique_users": 50,
                "unique_tools": 200
            }
        ]
    }
}
```

## 8. 设备管理接口

### 8.1 获取读卡器列表

**请求**:
```
GET /api/v1/readers?status=online
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "items": [
            {
                "id": 1,
                "address": 1,
                "name": "读卡器-区域A-1",
                "zone": {
                    "id": 1,
                    "name": "区域A"
                },
                "status": "online",
                "last_heartbeat": "2026-01-27T10:29:00Z"
            }
        ]
    }
}
```

### 8.2 更新读卡器状态

**请求**:
```
PATCH /api/v1/readers/{reader_id}/status
Authorization: Bearer {token}
Content-Type: application/json

{
    "status": "offline",
    "last_heartbeat": "2026-01-27T10:30:00Z"
}
```

**响应**:
```json
{
    "success": true,
    "message": "读卡器状态更新成功"
}
```

## 9. 系统配置接口

### 9.1 获取系统配置

**请求**:
```
GET /api/v1/config
Authorization: Bearer {token}
```

**响应**:
```json
{
    "success": true,
    "data": {
        "session_timeout": 30,
        "allow_cross_return": false,
        "max_borrow_duration": 28800,
        "reader_poll_interval": 1000,
        "data_retention_days": 365,
        "enable_alerts": true
    }
}
```

### 9.2 更新系统配置

**请求**:
```
PUT /api/v1/config
Authorization: Bearer {token}
Content-Type: application/json

{
    "session_timeout": 60,
    "allow_cross_return": true
}
```

**响应**:
```json
{
    "success": true,
    "message": "配置更新成功"
}
```

## 10. WebSocket接口

### 10.1 连接

```
WS /api/v1/ws?token={jwt_token}
```

### 10.2 消息格式

**服务端推送**:
```json
{
    "type": "operation",
    "data": {
        "operation_type": "borrow",
        "user": {
            "name": "张三"
        },
        "tool": {
            "name": "扳手10号"
        },
        "timestamp": "2026-01-27T10:30:00Z"
    }
}
```

**消息类型**:
- `operation`: 借还操作事件
- `device_status`: 设备状态变化
- `alert`: 告警信息
- `heartbeat`: 心跳包

---

**文档版本**: v1.0
**创建日期**: 2026-01-27
**最后更新**: 2026-01-27
**作者**: Claude Code Assistant
