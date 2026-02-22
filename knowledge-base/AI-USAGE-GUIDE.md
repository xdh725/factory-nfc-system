# AI使用知识库指南

> 🤖 如何让AI智能地使用项目知识库来回答问题

## 📖 前言

本项目配置了完整的知识库系统，AI（Claude Code）会自动参考知识库中的技术文档来回答问题。

**核心优势**：
- ✅ AI回答基于项目实际文档
- ✅ 提供准确的技术细节
- ✅ 包含代码示例和配置
- ✅ 推荐相关文档阅读

---

## 🎯 核心机制

### AI如何使用知识库

```
用户提出问题
    ↓
AI检查 .claude/PROJECT_CONTEXT.md
    ↓
AI读取知识库元数据 (knowledge-base/.metadata.json)
    ↓
AI查询快速索引 (knowledge-base/INDEX.md)
    ↓
AI读取相关文档内容
    ↓
AI基于文档回答问题
    ↓
引用文档路径和具体章节
```

---

## 💬 如何获得最佳回答效果

### 方法一：明确指定文档（推荐）

当您知道问题涉及哪个文档时，可以直接指定：

```
❌ 不好的提问：
"如何读取NFC卡的UID？"

✅ 好的提问：
"根据 knowledge-base/protocols/nfc-reader-modbus-spec.md
第2.6节，如何使用MODBUS协议读取ISO14443A卡的UID？
请提供Python代码示例。"
```

**优势**：
- AI直接读取指定文档
- 提供精准的章节内容
- 包含文档中的代码示例

### 方法二：使用关键词触发

即使不指定文档，AI也能通过关键词自动定位：

```
✅ 包含关键词的问题：
"如何设置ZQWL-GE300B的TCP模式？"
  → AI自动查询 hardware/zqwl-ge300b.md

"RS485终端电阻如何配置？"
  → AI自动查询 hardware/rs485-wiring.md

"如何实现借还流程？"
  → AI自动查询 software/nfc-integration.md
```

### 方法三：提供上下文信息

```
✅ 完整的提问：
"我正在使用Python开发NFC读卡功能，使用pyserial库。
请参考 knowledge-base/protocols/nfc-reader-modbus-spec.md
和 knowledge-base/software/code-examples.md，
帮我实现读取UID的功能。
当前环境：Ubuntu 20.04, Python 3.9, 波特率9600"
```

**优势**：
- AI提供更贴合的代码示例
- 考虑您的技术栈和环境
- 提供完整的实现方案

---

## 🎓 实用示例

### 示例1：协议规范查询

**问题**：
```
"根据 knowledge-base/protocols/nfc-reader-modbus-spec.md，
MODBUS协议中读取保持寄存器的帧格式是什么？"
```

**AI会**：
1. 读取指定文档
2. 找到"1.1 读保持寄存器"章节
3. 引用帧格式表格
4. 提供实际数据示例
5. 包含计算CRC的代码

### 示例2：硬件配置查询

**问题**：
```
"请参考 knowledge-base/hardware/zqwl-ge300b.md
和 knowledge-base/hardware/rs485-wiring.md，
帮我配置ZQWL-GE300B连接到本地服务器。

当前配置：
- 读卡器地址：0x01
- 服务器IP：192.168.1.10
- 服务器端口：8000"
```

**AI会**：
1. 读取两个配置文档
2. 提供Web配置步骤
3. 提供RS485接线图
4. 给出验证方法
5. 列出常见错误

### 示例3：综合开发查询

**问题**：
```
"我需要实现NFC工具借还功能。

请参考以下文档：
- knowledge-base/protocols/nfc-reader-modbus-spec.md
- knowledge-base/software/nfc-integration.md
- knowledge-base/software/database.md
- knowledge-base/software/api-reference.md

功能需求：
1. 用户刷身份卡进入借出模式
2. 刷工具卡完成借出
3. 记录到数据库
4. 返回声光反馈

技术栈：Python + FastAPI + PostgreSQL"
```

**AI会**：
1. 综合多个文档
2. 设计借还流程
3. 提供数据库表设计
4. 提供完整代码实现
5. 包含错误处理
6. 推荐测试方法

---

## 🔑 知识库使用技巧

### 技巧1：利用INDEX.md快速定位

**当你不确定哪个文档有用时**：

```
"请参考 knowledge-base/INDEX.md，
帮我找到所有与'RS485'相关的文档。"
```

**AI会**：
1. 读取INDEX.md
2. 搜索"RS485"关键词
3. 列出所有相关文档
4. 简要说明每个文档的作用

### 技巧2：要求代码示例

```
"根据 knowledge-base/protocols/nfc-reader-modbus-spec.md，
请提供Python代码示例，要求：
1. 实现CRC16校验
2. 发送读卡命令
3. 解析响应数据
4. 包含错误处理
5. 可以直接运行"
```

### 技巧3：对比查询

```
"请对比以下文档中的CRC计算方法：
- knowledge-base/protocols/rs485-protocol.md
- knowledge-base/protocols/nfc-reader-modbus-spec.md

它们有什么异同点？"
```

### 技巧4：故障排查引导

```
"我的NFC读卡器无法读取卡片。

请参考知识库中的故障排查文档：
1. 常见问题（troubleshooting/common-issues.md）
2. 调试工具（troubleshooting/debug-tools.md）

帮我诊断问题。"
```

---

## 📊 文档优先级参考

### 核心文档（优先级5）

AI在回答技术问题时，**优先查阅**以下文档：

1. `protocols/nfc-reader-modbus-spec.md` - NFC协议
2. `protocols/rs485-protocol.md` - RS485协议
3. `software/nfc-integration.md` - NFC集成
4. `software/api-reference.md` - API文档
5. `software/database.md` - 数据库
6. `troubleshooting/common-issues.md` - FAQ

### 重要文档（优先级4）

- `hardware/rs485-wiring.md` - 布线规范
- `hardware/zqwl-ge300b.md` - 设备配置
- `software/local-server.md` - 服务器架构
- `tools/README.md` - 测试工具

---

## 🎯 不同角色的使用建议

### 后端开发人员

**常用文档**：
- `protocols/nfc-reader-modbus-spec.md` - 协议规范
- `software/nfc-integration.md` - 集成方案
- `software/api-reference.md` - API文档

**提问模板**：
```
"作为后端开发，我需要实现[功能]。
请参考 knowledge-base/protocols/[相关协议].md
和 knowledge-base/software/[相关文档].md，
提供实现方案和代码。"
```

### 硬件工程师

**常用文档**：
- `hardware/rs485-wiring.md` - 布线规范
- `hardware/nfc-tags.md` - 标签类型
- `hardware/zqwl-ge300b.md` - 设备配置

**提问模板**：
```
"作为硬件工程师，我需要配置[设备]。
请参考 knowledge-base/hardware/[相关文档].md，
提供配置步骤和验证方法。"
```

### 运维人员

**常用文档**：
- `deployment/configuration.md` - 配置手册
- `troubleshooting/common-issues.md` - 常见问题
- `troubleshooting/debug-tools.md` - 调试工具

**提问模板**：
```
"系统出现[故障现象]。
请参考 knowledge-base/troubleshooting/[相关文档].md，
帮我排查问题并提供解决方案。"
```

### 测试工程师

**常用文档**：
- `protocols/nfc-reader-modbus-spec.md` - 协议规范
- `tools/README.md` - 测试工具
- `troubleshooting/debug-tools.md` - 调试工具

**提问模板**：
```
"我需要测试[功能]。
请参考 knowledge-base/protocols/[协议文档].md
和 knowledge-base/tools/README.md，
提供测试方法和用例。"
```

---

## 💡 高级用法

### 用法1：学习新知识

```
"我是新加入的团队成员，需要学习NFC系统。

请参考 knowledge-base/README.md
和 knowledge-base/SUMMARY.md，
为我制定一个2周的学习计划。
重点关注：协议规范、硬件配置、软件开发。"
```

### 用法2：跨文档分析

```
"请综合分析以下文档：
1. knowledge-base/protocols/nfc-reader-modbus-spec.md (2.6节)
2. knowledge-base/software/nfc-integration.md (借还流程)
3. knowledge-base/software/database.md (数据表)

帮我设计一个完整的NFC借还功能，包括：
- MODBUS命令发送
- 数据库操作
- API接口设计"
```

### 用法3：代码审查

```
"请帮我审查以下代码 [粘贴代码]。

参考标准：
- knowledge-base/protocols/nfc-reader-modbus-spec.md
- knowledge-base/software/code-examples.md

检查：
1. 协议实现是否正确
2. 代码风格是否规范
3. 是否有潜在bug
4. 优化建议"
```

---

## 🚫 避免的错误用法

### ❌ 不要这样做

```
❌ "如何读取NFC卡？"（太宽泛）
✅ "根据 knowledge-base/protocols/nfc-reader-modbus-spec.md，
   第2.6节，如何读取NFC卡UID？"

❌ "配置ZQWL设备"（缺少上下文）
✅ "根据 knowledge-base/hardware/zqwl-ge300b.md，
   如何配置TCP客户端模式连接到192.168.1.10？"

❌ "给我写个API"（信息不足）
✅ "参考 knowledge-base/software/api-reference.md，
   帮我设计一个借还工具的API接口"
```

---

## 📈 知识库演进

### 当前版本

- 文档数量：26+
- 核心文档：21个（优先级5+）
- 覆盖率：协议、硬件、软件、部署、故障排查

### 后续扩展

- 随着项目发展添加新文档
- 根据用户反馈更新内容
- 定期整理和优化结构

---

## 🎓 学习资源

### 推荐学习路径

**初学者**：
1. `README.md` (项目总览)
2. `knowledge-base/README.md` (知识库介绍)
3. `knowledge-base/SUMMARY.md` (文档摘要)

**开发人员**：
1. `knowledge-base/INDEX.md` (快速索引)
2. `protocols/*` (协议文档)
3. `software/*` (软件文档)

**运维人员**：
1. `deployment/installation.md` (安装)
2. `deployment/configuration.md` (配置)
3. `troubleshooting/*` (故障排查)

---

## 🆘 获取帮助

### 当AI无法回答时

1. **检查文档是否完整**
   ```bash
   ls knowledge-base/protocols/
   ls knowledge-base/hardware/
   ```

2. **查看INDEX.md**
   - 可能文档存在但关键词不匹配
   - 尝试使用不同的关键词

3. **提供更多信息**
   - 增加上下文说明
   - 指定可能相关的文档
   - 提供错误信息

### 反馈渠道

如果知识库需要补充：
- 提示AI添加缺失的文档
- 建议更新过时的内容
- 推荐添加新的示例

---

## 📚 相关文档

- `knowledge-base/README.md` - 知识库总览
- `knowledge-base/INDEX.md` - 快速索引
- `knowledge-base/.metadata.json` - 文档元数据
- `knowledge-base/.ai-prompts.md` - AI提示词模板
- `.claude/PROJECT_CONTEXT.md` - AI配置文件

---

**指南版本**: v1.0
**创建日期**: 2026-01-28
**最后更新**: 2026-01-28
**维护者**: Claude Code Assistant

**核心理念**: **AI + 知识库 = 智能助手**
