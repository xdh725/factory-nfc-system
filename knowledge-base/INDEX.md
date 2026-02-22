# 知识库索引 - 快速查找指南

> 🎯 通过本索引快速定位所需技术文档

## 📑 按分类索引

### 📡 通信协议 (protocols/)

| 文档名称 | 文件路径 | 关键词 | 重要性 |
|---------|---------|--------|--------|
| RS485通信协议 | protocols/rs485-protocol.md | RS485, 串口, 通信, 总线 | ⭐⭐⭐⭐⭐ |
| MODBUS RTU协议 | protocols/modbus-rtu.md | MODBUS, 寄存器, 功能码 | ⭐⭐⭐⭐⭐ |
| NFC ISO14443A协议 | protocols/nfc-iso14443a.md | NFC, ISO14443A, UID | ⭐⭐⭐⭐ |
| 自定义帧协议 | protocols/custom-protocol.md | 帧格式, 命令集 | ⭐⭐⭐⭐ |

### 🔧 硬件资料 (hardware/)

| 文档名称 | 文件路径 | 关键词 | 重要性 |
|---------|---------|--------|--------|
| NFC读卡器规格 | hardware/nfc-reader.md | 读卡器, 型号, 参数 | ⭐⭐⭐⭐⭐ |
| NFC标签类型 | hardware/nfc-tags.md | Mifare, NTAG, 标签 | ⭐⭐⭐⭐ |
| RS485布线规范 | hardware/rs485-wiring.md | 接线, 终端电阻, 布线 | ⭐⭐⭐⭐⭐ |
| 边缘网关配置 | hardware/edge-gateway.md | 网关, 树莓派, 配置 | ⭐⭐⭐⭐ |
| ZQWL设备配置 | hardware/zqwl-ge300b.md | GE300B, WiFi配置 | ⭐⭐⭐⭐ |

### 💻 软件开发 (software/)

| 文档名称 | 文件路径 | 关键词 | 重要性 |
|---------|---------|--------|--------|
| 本地服务器架构 | software/local-server.md | 微服务, 架构设计 | ⭐⭐⭐⭐⭐ |
| 数据库设计 | software/database.md | PostgreSQL, 表结构 | ⭐⭐⭐⭐⭐ |
| API接口文档 | software/api-reference.md | REST API, 接口 | ⭐⭐⭐⭐⭐ |
| 代码示例 | software/code-examples.md | Python, 代码 | ⭐⭐⭐⭐ |
| NFC集成方案 | software/nfc-integration.md | 借还流程, NFC | ⭐⭐⭐⭐⭐ |

### 🚀 部署运维 (deployment/)

| 文档名称 | 文件路径 | 关键词 | 重要性 |
|---------|---------|--------|--------|
| 安装指南 | deployment/installation.md | 安装, 环境配置 | ⭐⭐⭐⭐⭐ |
| 配置手册 | deployment/configuration.md | 配置文件, 参数 | ⭐⭐⭐⭐ |
| 监控告警 | deployment/monitoring.md | 监控, Prometheus | ⭐⭐⭐ |
| 备份恢复 | deployment/backup-recovery.md | 备份, 恢复 | ⭐⭐⭐⭐ |
| Docker部署 | deployment/docker.md | Docker, Compose | ⭐⭐⭐⭐ |

### 🔧 故障排查 (troubleshooting/)

| 文档名称 | 文件路径 | 关键词 | 重要性 |
|---------|---------|--------|--------|
| 常见问题 | troubleshooting/common-issues.md | FAQ, 问题 | ⭐⭐⭐⭐⭐ |
| 调试工具 | troubleshooting/debug-tools.md | 调试, 工具 | ⭐⭐⭐⭐ |
| 日志分析 | troubleshooting/log-analysis.md | 日志, 分析 | ⭐⭐⭐ |
| 性能优化 | troubleshooting/performance.md | 优化, 性能 | ⭐⭐⭐ |

## 🎯 按场景索引

### 开发场景

| 场景 | 推荐文档 | 优先级 |
|------|---------|--------|
| **新手上路** | 系统架构, 快速开始 | ⭐⭐⭐⭐⭐ |
| **RS485通信开发** | RS485协议, MODBUS协议 | ⭐⭐⭐⭐⭐ |
| **NFC功能开发** | NFC协议, NFC集成, 代码示例 | ⭐⭐⭐⭐⭐ |
| **API开发** | API接口文档 | ⭐⭐⭐⭐⭐ |
| **数据库开发** | 数据库设计 | ⭐⭐⭐⭐ |
| **前端开发** | API接口文档 | ⭐⭐⭐ |

### 配置场景

| 场景 | 推荐文档 | 优先级 |
|------|---------|--------|
| **本地服务器配置** | 安装指南, 配置手册 | ⭐⭐⭐⭐⭐ |
| **边缘网关配置** | 边缘网关配置, ZQWL设备 | ⭐⭐⭐⭐⭐ |
| **RS485网络配置** | RS485布线, 常见问题 | ⭐⭐⭐⭐⭐ |
| **数据库配置** | 数据库设计, 配置手册 | ⭐⭐⭐⭐ |
| **云服务器配置** | 云迁移方案, 配置手册 | ⭐⭐⭐ |

### 故障排查场景

| 场景 | 推荐文档 | 优先级 |
|------|---------|--------|
| **通信故障** | RS485协议, 常见问题 | ⭐⭐⭐⭐⭐ |
| **读卡故障** | NFC协议, 调试工具, 常见问题 | ⭐⭐⭐⭐⭐ |
| **性能问题** | 性能优化, 日志分析 | ⭐⭐⭐⭐ |
| **数据丢失** | 备份恢复, 常见问题 | ⭐⭐⭐⭐⭐ |
| **部署问题** | 安装指南, 常见问题 | ⭐⭐⭐⭐⭐ |

## 🏷️ 按关键词索引

### A-C

| 关键词 | 相关文档 |
|--------|---------|
| API | api-reference.md |
| CRC | modbus-rtu.md, rs485-protocol.md |
| CRC16 | modbus-rtu.md, rs485-protocol.md |
| 布线 | rs485-wiring.md |
| 测试工具 | ../tools/README.md |

### D-F

| 关键词 | 相关文档 |
|--------|---------|
| Docker | docker.md |
| 代码示例 | code-examples.md |
| 读卡器 | nfc-reader.md |
| 读卡 | nfc-iso14443a.md, nfc-integration.md |
| 反馈 | nfc-integration.md, custom-protocol.md |
| 防冲突 | nfc-iso14443a.md |

### G-I

| 关键词 | 相关文档 |
|--------|---------|
| 工具 | debug-tools.md, ../tools/README.md |
| 功能码 | modbus-rtu.md |
| 故障排查 | common-issues.md |
| 规格 | nfc-reader.md |
| 规范 | rs485-protocol.md, modbus-rtu.md |
| 监控 | monitoring.md |

### J-L

| 关键词 | 相关文档 |
|--------|---------|
| 借还流程 | nfc-integration.md |
| 接口 | api-reference.md |
| 接线 | rs485-wiring.md |
| 寄存器 | modbus-rtu.md |
| 架构 | local-server.md |
| 配置 | configuration.md, edge-gateway.md |

### M-O

| 关键词 | 相关文档 |
|--------|---------|
| MODBUS | modbus-rtu.md, custom-protocol.md |
| NFC | nfc-iso14443a.md, nfc-integration.md |
| NFC标签 | nfc-tags.md |
| ISO14443A | nfc-iso14443a.md |
| 安装 | installation.md |
| 常见问题 | common-issues.md |

### P-R

| 关键词 | 相关文档 |
|--------|---------|
| 配置 | configuration.md |
| 部署 | installation.md, docker.md |
| 协议 | rs485-protocol.md, modbus-rtu.md |
| 日志 | log-analysis.md |
| RS485 | rs485-protocol.md, rs485-wiring.md |

### S-U

| 关键词 | 相关文档 |
|--------|---------|
| 数据库 | database.md |
| 数据备份 | backup-recovery.md |
| 调试 | debug-tools.md |
| UID | nfc-iso14443a.md, nfc-integration.md |
| 网关 | edge-gateway.md, zqwl-ge300b.md |

### V-Z

| 关键词 | 相关文档 |
|--------|---------|
| 性能 | performance.md |
| 帧 | custom-protocol.md, rs485-protocol.md |
| 帧格式 | custom-protocol.md, modbus-rtu.md |
| 终端电阻 | rs485-wiring.md |
| 紫引 | INDEX.md (本文件) |

## 📊 文档重要性分级

### ⭐⭐⭐⭐⭐ 核心必读

- RS485通信协议
- MODBUS RTU协议
- NFC集成方案
- 本地服务器架构
- 数据库设计
- API接口文档

### ⭐⭐⭐⭐ 重要参考

- RS485布线规范
- NFC读卡器规格
- 配置手册
- 常见问题
- 安装指南

### ⭐⭐⭐ 可选阅读

- 监控告警
- 性能优化
- 调试工具
- 日志分析
- Docker部署

## 🔍 快速搜索技巧

### 使用命令行搜索

```bash
# 在知识库中搜索关键词
cd factory-nfc-system/knowledge-base
grep -r "关键词" . --include="*.md"

# 搜索特定文档
grep "关键词" protocols/rs485-protocol.md

# 搜索所有Markdown文件
find . -name "*.md" -exec grep -l "关键词" {} \;
```

### 使用编辑器搜索

**VS Code**:
1. 打开知识库文件夹
2. `Ctrl + Shift + F` 打开全局搜索
3. 输入关键词搜索
4. 按文件类型过滤 `*.md`

**其他编辑器**:
- 使用内置的文件搜索功能
- 或者使用`grep`命令行工具

### 按文件路径快速定位

```
通信协议 → protocols/
硬件资料 → hardware/
软件文档 → software/
部署运维 → deployment/
故障排查 → troubleshooting/
```

## 📖 推荐阅读顺序

### 新手入门路线

```
1. README.md (项目总览)
   ↓
2. 02-architecture.md (系统架构)
   ↓
3. protocols/rs485-protocol.md (通信基础)
   ↓
4. protocols/modbus-rtu.md (协议细节)
   ↓
5. software/local-server.md (软件架构)
   ↓
6. tools/README.md (测试工具)
```

### 开发人员路线

```
1. protocols/* (协议文档)
   ↓
2. hardware/rs485-wiring.md (硬件连接)
   ↓
3. software/code-examples.md (代码参考)
   ↓
4. software/api-reference.md (API文档)
   ↓
5. troubleshooting/debug-tools.md (调试方法)
```

### 运维人员路线

```
1. deployment/installation.md (安装部署)
   ↓
2. deployment/configuration.md (配置管理)
   ↓
3. deployment/monitoring.md (监控告警)
   ↓
4. troubleshooting/common-issues.md (常见问题)
   ↓
5. deployment/backup-recovery.md (备份恢复)
```

## 💡 使用提示

### 日常开发建议

1. **遇到问题先查知识库** - 90%的问题都有文档记录
2. **善用文档索引** - 本INDEX.md可以快速定位
3. **阅读示例代码** - code-examples.md有很多实用代码
4. **查看FAQ** - common-issues.md记录了常见问题
5. **关注更新** - 文档会随项目更新

### 与AI配合使用

当向AI提问时，可以：
- 引用具体的文档路径
- 提及文档中的章节
- 复制代码示例
- 说明查看了哪些文档

**示例提问**:
```
"根据 knowledge-base/protocols/rs485-protocol.md
中的CRC16计算方法，如何验证以下数据的CRC是否正确？"
```

---

**最后更新**: 2026-01-28
**维护者**: Claude Code Assistant
**版本**: v1.0
