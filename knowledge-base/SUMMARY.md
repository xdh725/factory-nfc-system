# 知识库文档摘要

> 快速了解知识库中每个文档的核心内容

## 📋 文档摘要列表

### 📚 总览类

| 文档 | 核心内容 | 适用场景 |
|------|---------|---------|
| **README.md** | 知识库使用说明、目录结构、查找指南 | 了解知识库 |
| **INDEX.md** | 按分类/场景/关键词的快速索引 | 快速查找文档 |
| **.metadata.json** | 所有文档的元数据（关键词、优先级） | AI检索用 |

### 📡 协议类

| 文档 | 核心内容 | 关键信息 |
|------|---------|---------|
| **protocols/nfc-reader-modbus-spec.md** | NFC读卡器MODBUS协议规范 | • 功能码：03/06/10<br>• 寄存器映射表<br>• CRC校验<br>• 8个核心功能 |
| **protocols/rs485-protocol.md** | RS485通信协议详解 | • 帧格式<br>• CRC算法<br>• Python/C实现<br>• 时序图 |
| **protocols/nfc-iso14443a.md** | NFC ISO14443A协议 | • 防冲突机制<br>• UID格式<br>• 标签类型 |

### 🔧 硬件类

| 文档 | 核心内容 | 关键参数 |
|------|---------|---------|
| **hardware/nfc-reader.md** | NFC读卡器规格 | • 型号、接口<br>• 性能指标<br>• 电气特性 |
| **hardware/nfc-tags.md** | NFC标签类型 | • Mifare/NTAG对比<br>• 选型建议<br>• 价格范围 |
| **hardware/rs485-wiring.md** | RS485布线规范 | • 接线图<br>• 终端电阻<br>• 拓扑结构 |
| **hardware/edge-gateway.md** | 边缘网关配置 | • 树莓派配置<br>• RS485驱动<br>• 数据转发 |
| **hardware/zqwl-ge300b.md** | ZQWL-GE300B配置 | • WiFi配置<br>• TCP模式<br>• Web界面 |

### 💻 软件类

| 文档 | 核心内容 | 技术栈 |
|------|---------|--------|
| **software/local-server.md** | 本地服务器架构 | • 微服务<br>• Python/FastAPI<br>• 模块划分 |
| **software/database.md** | 数据库设计 | • PostgreSQL<br>• 表结构<br>• 索引优化 |
| **software/api-reference.md** | API接口文档 | • RESTful API<br>• 认证方式<br>• 错误码 |
| **software/code-examples.md** | 代码示例 | • Python<br>• C语言<br>• CRC校验 |
| **software/nfc-integration.md** | NFC集成方案 | • 借还流程<br>• 数据加密<br>• 异常处理 |

### 🚀 部署类

| 文档 | 核心内容 | 平台 |
|------|---------|------|
| **deployment/installation.md** | 安装指南 | • Ubuntu<br>• Docker |
| **deployment/configuration.md** | 配置手册 | • YAML配置<br>• 参数调优 |
| **deployment/monitoring.md** | 监控告警 | • Prometheus<br>• Grafana |
| **deployment/backup-recovery.md** | 备份恢复 | • 数据备份<br>• 灾难恢复 |
| **deployment/docker.md** | Docker部署 | • Docker Compose<br>• 容器化 |

### 🔍 故障排查类

| 文档 | 核心内容 | 解决问题 |
|------|---------|---------|
| **troubleshooting/common-issues.md** | 常见问题 | • 通信失败<br>• 读卡失败<br>• 配置错误 |
| **troubleshooting/debug-tools.md** | 调试工具 | • 抓包工具<br>• 日志分析<br>• 测试工具 |
| **troubleshooting/log-analysis.md** | 日志分析 | • 日志格式<br>• 错误定位<br>• 性能分析 |
| **troubleshooting/performance.md** | 性能优化 | • 数据库优化<br>• 缓存策略<br>• 查询优化 |

---

## 🎯 按场景速查

### 场景1：我要实现NFC读卡功能

**必读文档**:
1. `protocols/nfc-reader-modbus-spec.md` - 协议规范
2. `software/nfc-integration.md` - 集成方案
3. `software/code-examples.md` - 代码示例

**关键章节**:
- 寄存器地址：0xB000
- 功能码：0x03
- 示例代码包含完整实现

### 场景2：RS485设备无法连接

**必读文档**:
1. `troubleshooting/common-issues.md` - 常见问题
2. `hardware/rs485-wiring.md` - 布线规范
3. `protocols/rs485-protocol.md` - 协议规范

**检查项**:
- 终端电阻是否安装
- A/B线是否接反
- 波特率是否一致
- 设备地址是否正确

### 场景3：需要设计数据库表

**必读文档**:
1. `software/database.md` - 数据库设计
2. `software/nfc-integration.md` - 业务逻辑
3. `software/local-server.md` - 架构设计

**关键表**:
- users - 用户表
- tools - 工具表
- operation_logs - 操作日志表
- readers - 读卡器表

### 场景4：配置ZQWL-GE300B

**必读文档**:
1. `hardware/zqwl-ge300b.md` - 设备配置
2. `hardware/rs485-wiring.md` - 接线图

**关键配置**:
- WiFi模式：Station
- 工作模式：TCP Client
- 目标IP：本地服务器IP
- 目标端口：8000

---

## 📊 知识库统计

| 分类 | 文档数量 | 优先级5+ |
|------|---------|----------|
| 总览 | 3 | 3 |
| 协议 | 4 | 4 |
| 硬件 | 5 | 4 |
| 软件 | 5 | 4 |
| 部署 | 5 | 3 |
| 故障排查 | 4 | 3 |
| **总计** | **26** | **21** |

---

## 🔑 关键概念速查表

### MODBUS协议

| 概念 | 值/说明 | 文档 |
|------|---------|------|
| 功能码 | 03(读)/06(写单)/10(写多) | protocols/nfc-reader-modbus-spec.md |
| CRC校验 | CRC-16/MODBUS，高位在前 | protocols/nfc-reader-modbus-spec.md |
| 字节序 | 大端模式（高位在前） | protocols/nfc-reader-modbus-spec.md |
| 寄存器地址 | 0xB000 (UID) | protocols/nfc-reader-modbus-spec.md |

### RS485通信

| 参数 | 值 | 文档 |
|------|-----|------|
| 波特率 | 9600/115200 | protocols/rs485-protocol.md |
| 数据位 | 8 | protocols/rs485-protocol.md |
| 停止位 | 1 | protocols/rs485-protocol.md |
| 终端电阻 | 120Ω | hardware/rs485-wiring.md |

### NFC标签

| 类型 | 容量 | 文档 |
|------|------|------|
| Mifare Classic 1K | 1KB | hardware/nfc-tags.md |
| NTAG213 | 144字节 | hardware/nfc-tags.md |
| NTAG216 | 888字节 | hardware/nfc-tags.md |

---

## 💡 使用建议

### 新手入门路线

```
第一周：了解系统
├─ README.md (项目总览)
├─ 02-architecture.md (系统架构)
└─ knowledge-base/README.md (知识库总览)

第二周：学习协议
├─ protocols/rs485-protocol.md
├─ protocols/nfc-reader-modbus-spec.md
└─ protocols/nfc-iso14443a.md

第三周：硬件配置
├─ hardware/rs485-wiring.md
├─ hardware/edge-gateway.md
└─ hardware/zqwl-ge300b.md

第四周：软件开发
├─ software/nfc-integration.md
├─ software/code-examples.md
└─ tools/README.md
```

### 快速问题解决

```
遇到问题
    ↓
查阅 INDEX.md
    ↓
找到相关文档
    ↓
查看 troubleshooting/common-issues.md
    ↓
按照文档步骤解决
```

---

**文档版本**: v1.0
**创建日期**: 2026-01-28
**维护者**: Claude Code Assistant
