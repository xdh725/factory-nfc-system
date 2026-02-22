# 工厂NFC工具管理系统 - 知识库

> 📚 项目技术知识库 - 集中管理所有技术文档和参考资料

## 📖 知识库说明

本知识库整理了项目开发过程中涉及的所有技术文档、协议规范、硬件资料等，便于快速查阅和参考。

### 适用场景

- ✅ 开发时查询协议细节
- ✅ 硬件配置时查看规范
- ✅ 故障排查时查找解决方案
- ✅ 新人入职时学习系统架构
- ✅ AI回答时提供上下文参考

## 🗂️ 知识库目录

```
knowledge-base/
├── README.md                    # 本文件 - 知识库总览
├── INDEX.md                     # 知识库索引 - 快速查找
│
├── protocols/                   # 通信协议
│   ├── rs485-protocol.md       # RS485通信协议
│   ├── modbus-rtu.md           # MODBUS RTU协议
│   ├── nfc-iso14443a.md        # NFC ISO14443A协议
│   └── custom-protocol.md      # 自定义帧协议
│
├── hardware/                    # 硬件资料
│   ├── nfc-reader.md           # NFC读卡器规格
│   ├── nfc-tags.md             # NFC标签类型
│   ├── rs485-wiring.md         # RS485布线规范
│   └── edge-gateway.md         # 边缘网关配置
│
├── software/                    # 软件开发
│   ├── local-server.md         # 本地服务器架构
│   ├── database.md              # 数据库设计
│   ├── api-reference.md        # API接口文档
│   └── code-examples.md        # 代码示例
│
├── deployment/                  # 部署运维
│   ├── installation.md         # 安装指南
│   ├── configuration.md        # 配置手册
│   ├── monitoring.md           # 监控告警
│   └── backup-recovery.md      # 备份恢复
│
└── troubleshooting/             # 故障排查
    ├── common-issues.md        # 常见问题
    ├── debug-tools.md          # 调试工具
    └── log-analysis.md         # 日志分析
```

## 🔍 快速查找

### 按主题查找

| 主题 | 相关文档 |
|------|---------|
| **RS485通信** | `protocols/rs485-protocol.md`, `hardware/rs485-wiring.md` |
| **MODBUS协议** | `protocols/modbus-rtu.md`, `protocols/custom-protocol.md` |
| **NFC技术** | `protocols/nfc-iso14443a.md`, `hardware/nfc-tags.md` |
| **硬件配置** | `hardware/edge-gateway.md`, `hardware/nfc-reader.md` |
| **软件开发** | `software/local-server.md`, `software/api-reference.md` |
| **部署上线** | `deployment/installation.md`, `deployment/configuration.md` |
| **故障排查** | `troubleshooting/common-issues.md`, `troubleshooting/debug-tools.md` |

### 按角色查找

| 角色 | 推荐文档 |
|------|---------|
| **后端开发** | `protocols/*`, `software/local-server.md`, `software/database.md` |
| **硬件工程师** | `hardware/*`, `protocols/rs485-protocol.md` |
| **运维人员** | `deployment/*`, `troubleshooting/*` |
| **测试工程师** | `tools/README.md`, `troubleshooting/debug-tools.md` |
| **项目经理** | `../01-requirements.md`, `../02-architecture.md` |

## 📚 核心文档速查

### 必读文档（新人入门）

1. **项目概述** → `../README.md`
   - 系统功能介绍
   - 技术栈说明
   - 快速开始指南

2. **系统架构** → `../02-architecture.md`
   - 整体架构设计
   - 模块划分
   - 数据流程

3. **RS485协议** → `protocols/rs485-protocol.md`
   - 通信规范
   - 帧格式
   - 错误处理

4. **MODBUS协议** → `protocols/modbus-rtu.md`
   - 功能码说明
   - 寄存器映射
   - CRC校验

### 常用文档（日常开发）

1. **API接口** → `software/api-reference.md`
2. **数据库设计** → `software/database.md`
3. **配置手册** → `deployment/configuration.md`
4. **故障排查** → `troubleshooting/common-issues.md`

## 🎯 使用建议

### 开发流程

```
1. 需求分析阶段
   └─> 查阅: ../01-requirements.md

2. 系统设计阶段
   └─> 查阅: ../02-architecture.md, protocols/*

3. 开发实施阶段
   └─> 查阅: software/*, hardware/*

4. 测试调试阶段
   └─> 查阅: troubleshooting/*, tools/*

5. 部署上线阶段
   └─> 查阅: deployment/*
```

### 问题排查流程

```
1. 确认问题类型
   └─> 查看: troubleshooting/common-issues.md

2. 查找相关协议
   └─> 查看: protocols/*

3. 检查配置
   └─> 查看: deployment/configuration.md

4. 分析日志
   └─> 查看: troubleshooting/log-analysis.md

5. 使用调试工具
   └─> 查看: troubleshooting/debug-tools.md
```

## 🔗 外部参考

### 官方文档

- [MODBUS协议规范](https://modbus.org/specifications)
- [ISO/IEC 14443标准](https://www.iso.org/standard/75010.html)
- [RS485标准](https://www.tiaonline.org/)
- [PostgreSQL文档](https://www.postgresql.org/docs/)

### 工具文档

- [Python pyserial](https://pyserial.readthedocs.io/)
- [FastAPI文档](https://fastapi.tiangolo.com/)
- [Docker文档](https://docs.docker.com/)

### 硬件文档

- [ZQWL-GE300B手册](../docs/zqwl-ge300b-config.md)
- [NFC读卡器规范](../docs/MODBUS设备规范(v1.5).pdf)

## 📝 更新记录

| 日期 | 版本 | 更新内容 |
|------|------|---------|
| 2026-01-28 | v1.0 | 初始版本，建立知识库结构 |

## 💡 贡献指南

### 如何添加新文档

1. 确定文档所属分类（protocols/hardware/software/deployment/troubleshooting）
2. 创建Markdown文件，使用清晰的文件名
3. 按照现有文档格式编写内容
4. 更新本README和INDEX.md
5. 提交版本控制

### 文档命名规范

- 使用小写字母和连字符
- 名称应清晰描述内容
- 示例：`rs485-protocol.md`, `common-issues.md`

### 文档编写规范

- 使用Markdown格式
- 包含代码示例
- 添加表格和图表
- 提供实际案例
- 保持更新及时

## 🆘 获取帮助

### 文档问题

- 查看知识库索引：`INDEX.md`
- 查看故障排查：`troubleshooting/common-issues.md`
- 查看FAQ：`../docs/faq.md`

### 联系方式

- 技术支持：support@example.com
- 文档维护：doc@example.com
- GitHub Issues：https://github.com/your-repo/issues

---

**知识库维护者**: Claude Code Assistant
**最后更新**: 2026-01-28
**版本**: v1.0
