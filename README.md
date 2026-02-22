# 工厂NFC工具管理系统

基于NFC技术的工厂工具与夹具智能管理系统，实现工具借还的自动化追踪和管理。

## 项目概述

本系统通过NFC技术实现工厂内工具和夹具的自动化管理，解决了传统人工管理效率低下、易出错、无法实时追踪等问题。系统采用RS485总线连接NFC读卡器，通过边缘网关与本地服务器通信，实现工具借还的自动化记录和实时监控。

### 核心功能

- ✅ **身份识别**: NFC身份标签验证用户身份
- ✅ **工具借还**: 自动化记录工具借出和归还
- ✅ **实时追踪**: 实时查询工具状态和位置
- ✅ **历史记录**: 完整的借还历史记录查询
- ✅ **统计报表**: 工具使用率、用户频次等统计
- ✅ **告警提醒**: 工具超时未归还等异常告警
- ✅ **数据同步**: 支持本地到云端的数据同步

## 技术架构

### 硬件架构

```
[NFC标签] → [NFC读写器] → [RS485总线] → [边缘网关] → [本地服务器] → [云服务器]
```

### 技术栈

| 层次 | 技术 |
|------|------|
| NFC协议 | ISO 14443A |
| 通信协议 | RS485 (9600bps) |
| 后端语言 | Python 3.8+ |
| Web框架 | FastAPI |
| 数据库 | PostgreSQL 13+ |
| 缓存 | Redis 6+ |
| 前端 | React/Vue.js |
| 反向代理 | Nginx |
| 容器化 | Docker (可选) |

## 系统特性

### 工作流程

1. **身份验证**: 用户刷身份NFC标签
2. **操作选择**: 系统进入借出或归还模式
3. **工具扫描**: 刷工具上的NFC标签
4. **业务处理**: 系统验证并执行借还操作
5. **反馈提示**: LED和蜂鸣器提供操作反馈
6. **数据记录**: 操作记录上传到服务器

### 性能指标

- NFC读卡响应: < 500ms
- 借还操作完成: < 2秒
- 系统可用性: ≥ 99.5%
- 支持读卡器数量: ≥ 32个
- 支持工具数量: ≥ 10万件

## 快速开始

### 环境要求

- Ubuntu Server 20.04+
- Python 3.8+
- PostgreSQL 13+
- 8GB+ 内存
- 500GB+ 存储

### 安装部署

详见 [部署指南](./10-deployment-guide.md)

```bash
# 1. 克隆代码
git clone https://your-repo/factory-nfc-system.git
cd factory-nfc-system

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置数据库
createdb factory_nfc

# 4. 初始化数据库
python scripts/init_db.py

# 5. 启动服务
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Docker部署

```bash
# 使用Docker Compose快速启动
docker-compose up -d
```

## 文档导航

### 核心文档

1. [需求分析文档](./01-requirements.md) - 系统需求和功能说明
2. [系统架构设计](./02-architecture.md) - 整体架构和技术设计
3. [RS485通信协议](./03-rs485-protocol.md) - RS485协议规范和实现
4. [NFC集成方案](./04-nfc-integration.md) - NFC标签管理和借还流程
5. [本地服务器设计](./05-local-server.md) - 本地服务器架构设计
6. [数据库设计](./06-database-schema.md) - 数据库表结构设计
7. [API接口文档](./07-api-specification.md) - REST API接口规范
8. [云迁移方案](./08-cloud-migration.md) - 云服务器迁移方案
9. [测试计划](./09-testing-plan.md) - 系统测试方案
10. [部署指南](./10-deployment-guide.md) - 部署和运维指南

### 快速链接

- 📖 [完整文档目录](./docs/)
- 🚀 [快速开始指南](./docs/getting-started.md)
- 🔌 [API参考](./07-api-specification.md)
- ❓ [常见问题](./docs/faq.md)
- 📝 [更新日志](./CHANGELOG.md)

## 项目结构

```
factory-nfc-system/
├── docs/                      # 文档目录
│   ├── README.md
│   ├── getting-started.md
│   └── faq.md
├── 01-requirements.md         # 需求分析
├── 02-architecture.md         # 系统架构
├── 03-rs485-protocol.md       # RS485协议
├── 04-nfc-integration.md      # NFC集成
├── 05-local-server.md         # 本地服务器
├── 06-database-schema.md      # 数据库设计
├── 07-api-specification.md    # API接口
├── 08-cloud-migration.md      # 云迁移
├── 09-testing-plan.md         # 测试计划
├── 10-deployment-guide.md     # 部署指南
└── README.md                  # 项目总览(本文件)
```

## 系统截图

### 系统架构图

```
┌──────────────────────────────────────────────────────────┐
│                        云服务器                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ 数据存储  │  │ API服务  │  │ 监控告警  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└──────────────────────┬───────────────────────────────────┘
                       ↕ 数据同步
┌──────────────────────────────────────────────────────────┐
│                      本地服务器                           │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Web API │ 业务逻辑 │ 数据访问 │ RS485驱动      │   │
│  └──────────────────────────────────────────────────┘   │
└──────────────────────┬───────────────────────────────────┘
                       ↕ RS485
┌──────────────────────────────────────────────────────────┐
│                     边缘网关                              │
└──────────────────────┬───────────────────────────────────┘
                       ↕ RS485总线
┌──────────────────────────────────────────────────────────┐
│  [NFC读卡器1]  [NFC读卡器2]  [NFC读卡器3]  ...            │
└──────────────────────────────────────────────────────────┘
```

## 配置说明

### 系统配置

系统配置位于 `config/settings.yaml`:

```yaml
# 应用配置
app:
  name: "Factory NFC System"
  port: 8000

# 数据库配置
database:
  host: "localhost"
  name: "factory_nfc"
  user: "nfc_user"
  password: "your_password"

# RS485配置
rs485:
  port: "/dev/ttyUSB0"
  baudrate: 9600
```

详细配置说明请参考 [部署指南](./10-deployment-guide.md)。

## API接口

### 示例接口

**借出工具**:
```http
POST /api/v1/operations/borrow
Content-Type: application/json

{
    "user_uid": "04123456789ABCDEF",
    "tool_uid": "04FEDCBA98765432",
    "reader_address": 1,
    "zone_id": 1
}
```

完整API文档请参考 [API接口文档](./07-api-specification.md)。

## 开发指南

### 环境搭建

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -r requirements-dev.txt

# 运行测试
pytest tests/

# 代码格式化
black app/
```

### 贡献指南

欢迎提交Issue和Pull Request！

1. Fork项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 测试

```bash
# 运行所有测试
pytest tests/

# 运行单元测试
pytest tests/unit/

# 运行集成测试
pytest tests/integration/

# 生成覆盖率报告
pytest --cov=app tests/
```

详细测试计划请参考 [测试计划文档](./09-testing-plan.md)。

## 部署

### 本地部署

详见 [本地部署指南](./10-deployment-guide.md#2-本地服务器部署)

### 云部署

详见 [云迁移方案](./08-cloud-migration.md)

### Docker部署

```bash
# 构建镜像
docker build -t factory-nfc-system .

# 运行容器
docker run -d -p 8000:8000 factory-nfc-system
```

## 监控与运维

### 日志位置

- 应用日志: `/var/log/factory-nfc/app.log`
- Nginx日志: `/var/log/nginx/factory-nfc-*.log`
- 系统日志: `journalctl -u factory-nfc`

### 常用命令

```bash
# 查看服务状态
sudo systemctl status factory-nfc

# 重启服务
sudo systemctl restart factory-nfc

# 查看日志
sudo journalctl -u factory-nfc -f

# 数据库备份
pg_dump -U nfc_user factory_nfc > backup.sql
```

## 常见问题

### Q1: 读卡器无法连接？

**A**: 检查串口权限和RS485连接
```bash
# 检查串口设备
ls /dev/ttyUSB*

# 添加用户到dialout组
sudo usermod -a -G dialout www-data
```

### Q2: 数据库连接失败？

**A**: 检查PostgreSQL服务状态和配置
```bash
sudo systemctl status postgresql
sudo -u postgres psql -l
```

### Q3: 如何重置管理员密码？

**A**: 使用命令行工具
```bash
python scripts/reset_admin.py
```

更多问题请参考 [常见问题文档](./docs/faq.md)。

## 性能优化

### 数据库优化

- 创建适当的索引
- 使用连接池
- 定期VACUUM和ANALYZE
- 分区表归档旧数据

### 应用优化

- 启用Redis缓存
- 使用连接池
- 异步处理耗时操作
- CDN加速静态资源

## 安全建议

- 使用HTTPS (SSL/TLS)
- 配置防火墙规则
- 定期更新依赖包
- 启用审计日志
- 定期备份数据
- 使用强密码策略

## 更新日志

### v1.0.0 (2026-01-27)

- ✨ 初始版本发布
- ✨ 实现核心借还功能
- ✨ RS485通信协议
- ✨ Web管理界面
- ✨ 数据统计报表

## 路线图

### v1.1.0 (计划中)

- [ ] 移动端APP
- [ ] 高级报表功能
- [ ] 工具预约功能
- [ ] 多语言支持

### v2.0.0 (未来)

- [ ] AI智能推荐
- [ ] RFID支持
- [ ] 多工厂管理
- [ ] SaaS模式

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](./LICENSE) 文件。

## 联系方式

- 项目主页: [https://github.com/your-repo/factory-nfc-system](https://github.com/your-repo/factory-nfc-system)
- 问题反馈: [GitHub Issues](https://github.com/your-repo/factory-nfc-system/issues)
- 邮箱: support@example.com

## 致谢

感谢所有为本项目做出贡献的开发者！

---

**最后更新**: 2026-01-27
**版本**: v1.0.0
**维护者**: Claude Code Assistant
