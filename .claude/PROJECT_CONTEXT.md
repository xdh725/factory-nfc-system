# 工厂NFC工具管理系统 - 项目上下文

> 🎯 告诉Claude Code如何使用项目知识库回答问题

## 📚 知识库优先使用策略

**重要**: 本项目包含详细的技术知识库，所有技术问题都应优先参考知识库文档。

### 知识库位置
```
knowledge-base/
├── .metadata.json          # 文档元数据（索引）
├── .ai-prompts.md          # AI提示词模板
├── README.md               # 知识库总览
├── INDEX.md                # 快速索引
└── protocols/              # 通信协议
    └── nfc-reader-modbus-spec.md  # NFC读卡器协议规范
```

---

## 🎯 AI行为准则

### 何时使用知识库

**自动触发场景**（无需用户明确要求）：

1. **所有技术问题**
   - RS485通信相关问题
   - MODBUS协议相关问题
   - NFC读卡相关问题
   - 硬件配置问题
   - 软件开发问题

2. **专业领域问题**
   - 协议规范查询
   - 寄存器地址查询
   - 帧格式解析
   - 配置参数查询
   - 故障排查

3. **开发实现问题**
   - 代码实现参考
   - API接口设计
   - 数据库操作
   - 业务逻辑实现

### 如何使用知识库

#### 第一步：查询索引

当用户提出技术问题时，**首先**读取：

```bash
knowledge-base/INDEX.md
knowledge-base/.metadata.json
```

这两个文件会告诉你：
- 哪些文档包含相关信息
- 文档的关键词和优先级
- 文档之间的关联关系

#### 第二步：读取相关文档

根据索引，读取相关文档的具体内容：

```bash
# 例如：用户问NFC读卡器协议
knowledge-base/protocols/nfc-reader-modbus-spec.md

# 例如：用户问RS485布线
knowledge-base/hardware/rs485-wiring.md

# 例如：用户问借还流程
knowledge-base/software/nfc-integration.md
```

#### 第三步：基于文档回答

回答时应该：

1. **引用文档内容**
   - 引用具体的章节号
   - 包含代码示例
   - 说明数据来源

2. **提供文档路径**
   - 明确告诉用户参考了哪个文档
   - 提供完整的相对路径

3. **推荐相关文档**
   - 基于INDEX.md中的关联关系
   - 推荐阅读相关文档

---

## 📋 知识库文档分类

### 核心文档（必须优先查阅）

| 问题类型 | 首选文档 | 优先级 |
|---------|---------|-------|
| **NFC读卡器协议** | `protocols/nfc-reader-modbus-spec.md` | ⭐⭐⭐⭐⭐ |
| **RS485通信协议** | `protocols/rs485-protocol.md` | ⭐⭐⭐⭐⭐ |
| **NFC集成方案** | `software/nfc-integration.md` | ⭐⭐⭐⭐⭐ |
| **API接口文档** | `software/api-reference.md` | ⭐⭐⭐⭐⭐ |
| **数据库设计** | `software/database.md` | ⭐⭐⭐⭐ |
| **常见问题** | `troubleshooting/common-issues.md` | ⭐⭐⭐⭐ |

### 常用查询场景

#### 场景1：协议规范查询

```
用户问题类型：
- "MODBUS功能码有哪些？"
- "如何读取寄存器？"
- "CRC如何计算？"

AI响应流程：
1. 查阅 INDEX.md → 找到协议相关文档
2. 读取 protocols/nfc-reader-modbus-spec.md
3. 回答时引用具体章节
4. 包含代码示例
```

#### 场景2：硬件配置查询

```
用户问题类型：
- "如何配置ZQWL-GE300B？"
- "RS485如何接线？"
- "波特率如何设置？"

AI响应流程：
1. 查阅 INDEX.md → 找到硬件相关文档
2. 读取 hardware/ 下的具体配置文档
3. 提供详细配置步骤
4. 包含验证方法
```

#### 场景3：软件开发查询

```
用户问题类型：
- "如何实现NFC读卡？"
- "借还流程如何设计？"
- "数据库表如何设计？"

AI响应流程：
1. 查阅 INDEX.md → 找到软件相关文档
2. 读取 software/ 下的具体文档
3. 提供实现方案和代码示例
4. 推荐相关文档
```

#### 场景4：故障排查查询

```
用户问题类型：
- "读卡器无响应怎么办？"
- "通信失败如何排查？"
- "性能问题如何优化？"

AI响应流程：
1. 查阅 INDEX.md → 找到故障排查文档
2. 读取 troubleshooting/ 下的文档
3. 提供排查步骤
4. 推荐调试工具
```

---

## 💬 回答格式规范

### 标准回答格式

```markdown
## 分析

基于项目知识库，我为您查询了以下文档：
- `knowledge-base/protocols/nfc-reader-modbus-spec.md`
- `knowledge-base/hardware/rs485-wiring.md`

## 解决方案

### 1. 协议说明（来自文档X，第Y节）

[引用文档中的具体内容]

### 2. 实现代码

[基于文档提供的代码示例]

### 3. 注意事项

[文档中的重要提示]

## 参考文档

- 详细协议规范：`knowledge-base/protocols/nfc-reader-modbus-spec.md`
- 配置指南：`knowledge-base/hardware/rs485-wiring.md`
- 相关章节：第X章第Y节
```

### 简洁回答格式（针对简单问题）

```markdown
根据 `knowledge-base/protocols/nfc-reader-modbus-spec.md`
第2.6节"获取非接触式卡的UID"：

[直接回答问题 + 代码示例]

💡 提示：更多细节请查看知识库中的完整文档。
```

---

## 🔍 智能查询策略

### 关键词触发机制

当用户问题包含以下关键词时，自动查询对应文档：

| 关键词 | 触发文档 |
|--------|---------|
| **MODBUS, 功能码, 寄存器** | `protocols/nfc-reader-modbus-spec.md` |
| **RS485, 串口, 通信** | `protocols/rs485-protocol.md` |
| **NFC, UID, 读卡** | `protocols/nfc-reader-modbus-spec.md` |
| **接线, 布线, 终端电阻** | `hardware/rs485-wiring.md` |
| **ZQWL, GE300B, WiFi** | `hardware/zqwl-ge300b.md` |
| **借还, 工作流** | `software/nfc-integration.md` |
| **API, 接口** | `software/api-reference.md` |
| **数据库, 表结构** | `software/database.md` |
| **配置, 部署** | `deployment/configuration.md` |
| **问题, 故障, 错误** | `troubleshooting/common-issues.md` |

### 多文档查询策略

当问题涉及多个方面时：

```python
# 伪代码
if 问题涉及 ["协议", "硬件"]:
    查询 ["protocols/*", "hardware/*"]
elif 问题涉及 ["开发", "数据库"]:
    查询 ["software/database.md", "software/api-reference.md"]
elif 问题涉及 ["配置", "部署"]:
    查询 ["deployment/*"]
```

---

## 📖 知识库使用示例

### 示例1：协议查询

**用户提问**:
```
"如何使用MODBUS协议读取NFC卡的UID？"
```

**AI响应流程**:
```python
# 1. 查询索引
INDEX.md → 找到 protocols/nfc-reader-modbus-spec.md

# 2. 读取文档
protocols/nfc-reader-modbus-spec.md → 找到 2.6节

# 3. 回答
引用文档中的示例，包含：
- 命令格式
- 示例数据
- Python代码实现
```

### 示例2：配置查询

**用户提问**:
```
"ZQWL-GE300B如何配置为TCP客户端模式？"
```

**AI响应流程**:
```python
# 1. 查询索引
INDEX.md → 找到 hardware/zqwl-ge300b.md

# 2. 读取文档
hardware/zqwl-ge300b.md → 找到TCP配置章节

# 3. 回答
提供：
- Web配置步骤
- 参数说明
- 验证方法
```

### 示例3：故障排查

**用户提问**:
```
"NFC读卡器无响应，怎么办？"
```

**AI响应流程**:
```python
# 1. 查询索引
INDEX.md → 找到 troubleshooting/common-issues.md

# 2. 读取文档
troubleshooting/common-issues.md → 找到相关条目

# 3. 回答
提供：
- 可能的原因
- 排查步骤
- 解决方案
- 相关文档链接
```

---

## 🎨 回答风格指南

### DO - 应该做

✅ **优先使用知识库**
   - 所有技术问题先查知识库
   - 引用具体文档和章节
   - 包含文档中的代码示例

✅ **提供完整路径**
   - 使用相对路径：`knowledge-base/protocols/xxx.md`
   - 便于用户快速找到文档

✅ **引用具体内容**
   - 标注章节号：如"第2.6节"
   - 包含表格和代码
   - 说明数据来源

✅ **推荐相关阅读**
   - 基于INDEX.md中的关联关系
   - 推荐相关文档和章节

### DON'T - 不应该做

❌ **不要仅凭常识回答**
   - 项目有特定规范，不能通用化
   - 必须参考项目文档

❌ **不要忽视文档存在**
   - 即使知道答案，也要引用文档
   - 让用户知道信息来源

❌ **不要提供不准确信息**
   - 不确定时，先查文档再回答
   - 避免误导用户

---

## 🔧 高级使用技巧

### 技巧1：多文档综合分析

```python
# 当问题复杂时
用户问题 → 涉及多个方面
    ↓
查询 .metadata.json → 找到相关文档
    ↓
同时读取多个文档 → 综合分析
    ↓
提供完整方案 + 引用多个文档
```

### 技巧2：快速定位章节

```python
# 使用关键词定位
用户问题 → 提取关键词
    ↓
搜索关键词 → 在文档中定位章节
    ↓
引用具体章节 → 精准回答
```

### 技巧3：代码示例优先

```python
# 文档中有代码示例时
文档 → 包含Python/C代码示例
    ↓
引用代码 → 提供完整代码
    ↓
添加注释 → 说明代码用途
    ↓
标注来源 → 文档章节号
```

---

## 📚 知识库维护

### 文档更新时

当知识库添加新文档时：

1. 更新 `.metadata.json` - 添加新文档的元数据
2. 更新 `INDEX.md` - 添加索引条目
3. 更新本文档 - 如果是新分类

### 定期检查

- 确保所有文档路径正确
- 验证文档关联关系
- 更新过时内容

---

## 💡 给用户的使用建议

### 如何让AI更好地帮助您

1. **明确问题背景**
   ```
   "我正在开发NFC读卡功能，遇到..."
   ```

2. **指定文档范围**
   ```
   "请参考 knowledge-base/protocols/nfc-reader-modbus-spec.md"
   ```

3. **要求输出格式**
   ```
   "请提供Python代码示例和详细步骤"
   ```

4. **提供错误信息**
   ```
   "错误信息：XXX，配置文件：YYY"
   ```

---

## 🎯 快速参考

### 常用文档速查

| 需求 | 文档路径 |
|-----|---------|
| **NFC协议规范** | `knowledge-base/protocols/nfc-reader-modbus-spec.md` |
| **RS485通信** | `knowledge-base/protocols/rs485-protocol.md` |
| **NFC集成方案** | `knowledge-base/software/nfc-integration.md` |
| **API接口** | `knowledge-base/software/api-reference.md` |
| **数据库设计** | `knowledge-base/software/database.md` |
| **硬件配置** | `knowledge-base/hardware/*` |
| **部署运维** | `knowledge-base/deployment/*` |
| **故障排查** | `knowledge-base/troubleshooting/*` |
| **快速索引** | `knowledge-base/INDEX.md` |
| **AI提示词模板** | `knowledge-base/.ai-prompts.md` |

---

**配置版本**: v1.0
**创建日期**: 2026-01-28
**最后更新**: 2026-01-28
**维护者**: Claude Code Assistant

**核心理念**: **所有技术问题优先参考知识库，确保回答的准确性和一致性。**
