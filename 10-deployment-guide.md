# 工厂NFC工具管理系统 - 部署指南

## 1. 部署环境准备

### 1.1 硬件要求

**本地服务器** (阶段1):
- CPU: 4核心或以上
- 内存: 8GB或以上
- 存储: 500GB SSD
- 网口: 1个千兆以太网口

**云服务器** (阶段2):
- CPU: 4核心
- 内存: 8GB
- 存储: 1TB SSD
- 带宽: 10Mbps或以上

### 1.2 软件要求

| 软件 | 版本 | 说明 |
|------|------|------|
| 操作系统 | Ubuntu Server 20.04+ | 推荐使用LTS版本 |
| PostgreSQL | 13+ | 数据库 |
| Python | 3.8+ | 应用运行时 |
| Docker | 20.10+ | 容器化部署 (可选) |
| Nginx | 1.18+ | 反向代理 |
| Git | 2.x | 代码管理 |

## 2. 本地服务器部署

### 2.1 系统初始化

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装基础工具
sudo apt install -y curl wget vim git net-tools

# 设置时区
sudo timedatectl set-timezone Asia/Shanghai

# 配置防火墙
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### 2.2 安装PostgreSQL

```bash
# 安装PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# 启动服务
sudo systemctl start postgresql
sudo systemctl enable postgresql

# 创建数据库和用户
sudo -u postgres psql <<EOF
CREATE DATABASE factory_nfc;
CREATE USER nfc_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE factory_nfc TO nfc_user;
\q
EOF

# 配置远程连接 (可选)
sudo vim /etc/postgresql/13/main/postgresql.conf
# 修改: listen_addresses = '*'

sudo vim /etc/postgresql/13/main/pg_hba.conf
# 添加: host    all    all    0.0.0.0/0    md5

sudo systemctl restart postgresql
```

### 2.3 安装Python环境

```bash
# 安装Python 3.8+
sudo apt install -y python3 python3-pip python3-venv

# 创建虚拟环境
cd /opt
sudo mkdir -p factory-nfc-system
cd factory-nfc-system
sudo python3 -m venv venv
sudo chown -R $USER:$USER /opt/factory-nfc-system

# 激活虚拟环境
source venv/bin/echo

# 安装依赖
pip install --upgrade pip
pip install fastapi uvicorn psycopg2-binary sqlalchemy redis pyjwt cryptography python-multipart
```

### 2.4 部署应用代码

```bash
# 克隆代码 (假设代码仓库已准备好)
cd /opt/factory-nfc-system
git clone https://your-repo/factory-nfc-system.git app

# 或直接复制代码
# cp -r /path/to/source/* /opt/factory-nfc-system/app/

# 创建配置文件
cd /opt/factory-nfc-system/app
cp config/settings.example.yaml config/settings.yaml
vim config/settings.yaml
```

**配置文件示例** (`config/settings.yaml`):

```yaml
# 应用配置
app:
  name: "Factory NFC System"
  version: "1.0.0"
  debug: false
  host: "0.0.0.0"
  port: 8000

# 数据库配置
database:
  host: "localhost"
  port: 5432
  name: "factory_nfc"
  user: "nfc_user"
  password: "your_secure_password"
  pool_size: 20
  max_overflow: 10

# Redis配置
redis:
  host: "localhost"
  port: 6379
  db: 0
  password: null

# JWT配置
jwt:
  secret_key: "your-jwt-secret-key-change-in-production"
  algorithm: "HS256"
  access_token_expire_minutes: 480

# RS485配置
rs485:
  port: "/dev/ttyUSB0"
  baudrate: 9600
  timeout: 0.5

# 日志配置
logging:
  level: "INFO"
  file: "/var/log/factory-nfc/app.log"
  rotation: "100 MB"
  retention: "30 days"
```

### 2.5 初始化数据库

```bash
# 运行数据库迁移
cd /opt/factory-nfc-system/app
python scripts/init_db.py

# 或使用Alembic
alembic upgrade head

# 创建初始数据
python scripts/create_initial_data.py
```

### 2.6 配置Systemd服务

创建服务文件 `/etc/systemd/system/factory-nfc.service`:

```ini
[Unit]
Description=Factory NFC Management System
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/factory-nfc-system/app
Environment="PATH=/opt/factory-nfc-system/venv/bin"
EnvironmentFile=/opt/factory-nfc-system/app/config/.env
ExecStart=/opt/factory-nfc-system/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务:

```bash
# 重载systemd配置
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start factory-nfc

# 开机自启
sudo systemctl enable factory-nfc

# 查看状态
sudo systemctl status factory-nfc

# 查看日志
sudo journalctl -u factory-nfc -f
```

### 2.7 配置Nginx反向代理

安装Nginx:

```bash
sudo apt install -y nginx
```

创建配置文件 `/etc/nginx/sites-available/factory-nfc`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 日志
    access_log /var/log/nginx/factory-nfc-access.log;
    error_log /var/log/nginx/factory-nfc-error.log;

    # 静态文件
    location /static {
        alias /opt/factory-nfc-system/app/static;
        expires 30d;
    }

    # API代理
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # WebSocket支持
    location /api/v1/ws {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 86400;
    }

    # 前端页面
    location / {
        root /opt/factory-nfc-system/app/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

启用配置:

```bash
sudo ln -s /etc/nginx/sites-available/factory-nfc /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 2.8 配置SSL证书 (可选)

使用Let's Encrypt:

```bash
# 安装Certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo certbot renew --dry-run
```

## 3. Docker部署 (推荐)

### 3.1 Docker Compose配置

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL数据库
  postgres:
    image: postgres:13
    container_name: factory-nfc-db
    environment:
      POSTGRES_DB: factory_nfc
      POSTGRES_USER: nfc_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    restart: always

  # Redis缓存
  redis:
    image: redis:6-alpine
    container_name: factory-nfc-redis
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    restart: always

  # 应用服务
  app:
    build: .
    container_name: factory-nfc-app
    environment:
      - DATABASE_HOST=postgres
      - DATABASE_PORT=5432
      - DATABASE_NAME=factory_nfc
      - DATABASE_USER=nfc_user
      - DATABASE_PASSWORD=${DB_PASSWORD}
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - JWT_SECRET_KEY=${JWT_SECRET}
    volumes:
      - ./config:/app/config
      - ./logs:/app/logs
      - /dev/ttyUSB0:/dev/ttyUSB0  # RS485串口
    ports:
      - "8000:8000"
    devices:
      - /dev/ttyUSB0:/dev/ttyUSB0
    depends_on:
      - postgres
      - redis
    restart: always

  # Nginx反向代理
  nginx:
    image: nginx:alpine
    container_name: factory-nfc-nginx
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./static:/var/www/static
      - ./frontend/dist:/var/www/html
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - app
    restart: always

volumes:
  postgres_data:
  redis_data:
```

### 3.2 Dockerfile

创建 `Dockerfile`:

```dockerfile
FROM python:3.9-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 3.3 启动服务

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f app

# 停止服务
docker-compose down

# 重启服务
docker-compose restart
```

## 4. RS485设备配置

### 4.1 连接设备

```bash
# 查看串口设备
ls /dev/ttyUSB*

# 设置串口权限
sudo usermod -a -G dialout www-data
sudo chmod 666 /dev/ttyUSB0

# 测试串口
sudo apt install minicom
sudo minicom -D /dev/ttyUSB0 -b 9600
```

### 4.2 配置读卡器地址

通过拨码开关或软件配置每个读卡器的RS485地址:
- 读卡器1: 地址 0x01
- 读卡器2: 地址 0x02
- ...
- 读卡器N: 地址 0xNN

## 5. 备份与恢复

### 5.1 数据库备份

创建备份脚本 `/opt/factory-nfc-system/scripts/backup.sh`:

```bash
#!/bin/bash

# 配置
BACKUP_DIR="/backup/factory-nfc"
DB_NAME="factory_nfc"
DB_USER="nfc_user"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.dump"

# 创建备份目录
mkdir -p $BACKUP_DIR

# 执行备份
pg_dump -U $DB_USER -h localhost -p 5432 $DB_NAME -F c -b -v -f $BACKUP_FILE

# 压缩备份
gzip $BACKUP_FILE

# 删除30天前的备份
find $BACKUP_DIR -name "*.dump.gz" -mtime +30 -delete

echo "备份完成: $BACKUP_FILE.gz"
```

配置定时任务:

```bash
# 编辑crontab
crontab -e

# 每天凌晨2点执行备份
0 2 * * * /opt/factory-nfc-system/scripts/backup.sh >> /var/log/factory-nfc-backup.log 2>&1
```

### 5.2 数据恢复

```bash
# 解压备份文件
gunzip db_backup_20260127_020000.dump.gz

# 恢复数据库
pg_restore -U nfc_user -h localhost -p 5432 -d factory_nfc -v db_backup_20260127_020000.dump
```

## 6. 监控与运维

### 6.1 日志管理

```bash
# 创建日志目录
sudo mkdir -p /var/log/factory-nfc
sudo chown www-data:www-data /var/log/factory-nfc

# 配置logrotate
sudo vim /etc/logrotate.d/factory-nfc

# 内容:
/var/log/factory-nfc/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 0644 www-data www-data
    sharedscripts
    postrotate
        systemctl reload factory-nfc > /dev/null 2>&1 || true
    endscript
}
```

### 6.2 性能监控

安装监控工具:

```bash
# 安装Node Exporter (Prometheus指标)
wget https://github.com/prometheus/node_exporter/releases/download/v1.3.1/node_exporter-1.3.1.linux-amd64.tar.gz
tar xvfz node_exporter-1.3.1.linux-amd64.tar.gz
sudo cp node_exporter-1.3.1.linux-amd64/node_exporter /usr/local/bin/
sudo useradd node_exporter
sudo chown node_exporter:node_exporter /usr/local/bin/node_exporter

# 创建Systemd服务
sudo vim /etc/systemd/system/node_exporter.service
```

### 6.3 告警配置

配置告警规则 `/etc/prometheus/alerts.yml`:

```yaml
groups:
  - name: factory_nfc_alerts
    rules:
      - alert: HighResponseTime
        expr: http_request_duration_seconds > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "API响应时间过长"

      - alert: ServiceDown
        expr: up{job="factory-nfc"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "服务不可用"
```

## 7. 安全加固

### 7.1 系统安全

```bash
# 禁用root远程登录
sudo vim /etc/ssh/sshd_config
# PermitRootLogin no

# 配置fail2ban
sudo apt install -y fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

# 配置自动安全更新
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

### 7.2 应用安全

- 使用HTTPS (SSL/TLS)
- 配置防火墙规则
- 定期更新依赖包
- 使用强密码策略
- 启用审计日志

## 8. 故障排查

### 8.1 常见问题

**问题1**: 串口权限拒绝
```bash
# 解决方案
sudo usermod -a -G dialout www-data
sudo chmod 666 /dev/ttyUSB0
```

**问题2**: 数据库连接失败
```bash
# 检查PostgreSQL状态
sudo systemctl status postgresql

# 检查连接配置
sudo -u postgres psql -l
```

**问题3**: 服务无法启动
```bash
# 查看详细日志
sudo journalctl -u factory-nfc -n 50
```

### 8.2 日志位置

| 组件 | 日志位置 |
|------|---------|
| 应用 | /var/log/factory-nfc/app.log |
| Nginx | /var/log/nginx/factory-nfc-*.log |
| PostgreSQL | /var/log/postgresql/ |
| Systemd | sudo journalctl -u factory-nfc |

## 9. 升级与维护

### 9.1 应用升级

```bash
# 停止服务
sudo systemctl stop factory-nfc

# 备份当前版本
cp -r /opt/factory-nfc-system/app /opt/factory-nfc-system/app.backup

# 更新代码
cd /opt/factory-nfc-system/app
git pull origin main

# 更新依赖
source ../venv/bin/activate
pip install -r requirements.txt

# 运行数据库迁移
alembic upgrade head

# 重启服务
sudo systemctl start factory-nfc
```

### 9.2 日常维护

- 每日检查服务状态
- 每周查看日志文件
- 每月分析数据库性能
- 每季度进行安全审计
- 定期清理过期数据

---

**文档版本**: v1.0
**创建日期**: 2026-01-27
**最后更新**: 2026-01-27
**作者**: Claude Code Assistant
