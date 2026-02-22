# ZQWL-GE300B无线串口服务器配置指南

## 1. 设备概述

### 1.1 ZQWL-GE300B简介

**ZQWL-GE300B** 是一款RS485转WiFi的无线串口服务器，功能特性：

- **接口**: 1路RS485串口
- **无线**: WiFi 802.11b/g/n
- **协议**: TCP/UDP/MQTT/HTTP
- **配置**: Web页面/AT命令/串口配置
- **供电**: DC 5-12V
- **工作温度**: -40℃ ~ +85℃

### 1.2 在系统中的角色

```
[NFC读卡器] ──RS485──> [ZQWL-GE300B] ──WiFi──> [本地服务器]
                         ↑
                    转换+透明传输
```

## 2. 硬件连接

### 2.1 接线图

```
ZQWL-GE300B                       RS485总线
┌─────────────────┐                  │
│                 │  A+(485A)   ┌────┤
│    GE300B       ├─────────────┼───┤ 读卡器1 (地址0x01)
│                 │              │   └──────────┐
│  [RS485端子]    │  B-(485B)    │              │
│                 ├─────────────┤          ┌───┴───┐
│  ┌──┬──┬──┐    │              │          │       │
│  │A │B │GND│   │  GND         │    120Ω终端电阻
│  └──┴──┴──┘    │─────────────┤          │       │
│                 │              └──────────┤       │
│  DC 5-12V       │                     ┌──┴───┐   │
│  [电源接口]     │                     │ 读卡器│   │
│                 │                     │  2   │   │
│  [WiFi天线]     │                     └──────┘   │
└─────────────────┘                                │
         ↑                                          │
         │ WiFi信号                                 │
         └──────────────────────────────────────────┘
```

### 2.2 接线步骤

**RS485端子接线**:
```
A+ (485A)  ──→  RS485总线的A线（黄色）
B- (485B)  ──→  RS485总线的B线（绿色）
GND        ──→  RS485总线的GND（黑色/屏敝层）
```

**注意事项**:
- 使用屏蔽双绞线（推荐：UTP Cat5e或专用RS485线缆）
- 总线两端加装120Ω终端电阻
- 屏蔽层单端接地（推荐在服务器端接地）
- 供电电压：DC 5-12V（推荐使用12V工业电源）

### 2.3 设备安装位置

- **安装高度**: 2-3米（避免遮挡，优化WiFi信号）
- **安装位置**: RS485总线中间位置（减少布线长度）
- **WiFi覆盖**: 确保在工厂WiFi覆盖范围内
- **防护等级**: IP30，需安装在控制箱内（防尘防潮）

## 3. 首次配置

### 3.1 默认参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| IP地址 | 192.168.4.1 | 设备AP模式IP |
| WiFi模式 | AP + Station | 双模式 |
| SSID | ZQWL_XXXXXX | 默认WiFi名称 |
| 密码 | 无 | 开放网络 |
| 串口波特率 | 9600 | RS485波特率 |
| 串口数据位 | 8 | 固定 |
| 串口停止位 | 1 | 固定 |
| 串口校验位 | None | 无校验 |

### 3.2 连接配置

**方法1: WiFi连接（推荐）**

1. 手机/电脑连接WiFi: `ZQWL_XXXXXX`
2. 浏览器访问: `http://192.168.4.1`
3. 登录配置页面（默认无密码或admin/admin）

**方法2: 以太网连接**

1. 网线连接GE300B的LAN口到电脑
2. 电脑IP配置为: `192.168.4.x` 网段
3. 浏览器访问: `http://192.168.4.1`

**方法3: 串口配置**

```bash
# USB转RS485连接到电脑
# 使用串口工具（如SecureCRT、Putty）
# 默认波特率: 9600

# 输入配置命令（详见AT命令章节）
+++
# 进入配置模式
```

## 4. Web页面配置

### 4.1 网络配置

登录Web配置页面后，导航到：`网络设置` → `WiFi配置`

```yaml
# WiFi Station模式配置（连接工厂WiFi）
工作模式: Station (客户端模式)
SSID: Factory_WiFi_2.4G     # 工厂WiFi名称
加密方式: WPA2-Personal      # 或 WPA/WEP
密码: your_wifi_password     # WiFi密码
IP获取方式: DHCP             # 或静态IP

# 静态IP配置（可选）
IP地址: 192.168.1.100
子网掩码: 255.255.255.0
网关: 192.168.1.1
DNS: 8.8.8.8
```

**配置步骤**:
1. 选择 `工作模式`: `Station`
2. 填写工厂WiFi的SSID和密码
3. 点击 `扫描` 查看可用WiFi
4. 选择目标WiFi并填写密码
5. 点击 `应用`，设备重启后自动连接

### 4.2 串口参数配置

导航到：`串口设置` → `RS485配置`

```yaml
# RS485参数（必须与NFC读卡器一致）
波特率: 9600 bps
数据位: 8
停止位: 1
校验位: None
流控: None

# 高级设置
响应超时: 100 ms          # 串口响应超时
发送间隔: 10 ms          # 数据包间隔
帧头帧尾: 启用           # 启用包分帧
帧头: 0xAA               # 自定义帧头
帧尾: 0x55               # 自定义帧尾
```

### 4.3 TCP工作模式配置

导航到：`工作模式` → `TCP客户端`

```yaml
# TCP客户端模式（GE300B主动连接服务器）
工作模式: TCP Client
工作协议: TCP

# 目标服务器配置
目标IP: 192.168.1.10      # 本地服务器IP
目标端口: 8000            # 服务器监听端口

# 连接参数
连接方式: 长连接          # 保持连接
心跳包: 启用              # 保活机制
心跳间隔: 60秒           # 发送心跳间隔
重连间隔: 10秒           # 断线重连间隔

# 数据打包
打包方式: 长度            # 按长度/超时/帧头帧尾
打包长度: 100字节         # 或自定义超时时间
打包超时: 50ms
```

**配置说明**:
- **TCP Client模式**: GE300B主动连接服务器，适合工业环境
- **长连接**: 保持TCP连接，避免频繁重连
- **心跳包**: 定时发送空数据，保持连接活跃
- **断线重连**: 网络中断后自动重连

### 4.4 MQTT配置（可选）

如果使用MQTT协议，导航到：`工作模式` → `MQTT`

```yaml
MQTT启用: 是
MQTT服务器: 192.168.1.10
MQTT端口: 1883
Client ID: GE300B_01           # 唯一标识
用户名: mqtt_user             # 可选
密码: mqtt_password           # 可选

# Topic配置
发布Topic: factory/nfc/reader/1  # 上报数据
订阅Topic: factory/nfc/cmd/1     # 接收命令
QoS: 1                           # 服务质量
保留消息: 否
```

## 5. AT命令配置

### 5.1 进入配置模式

```bash
# 使用串口工具连接
# 波特率: 9600

# 发送配置命令字符串
+++

# 设备返回OK，进入配置模式
# 在10秒内发送配置命令
```

### 5.2 常用AT命令

| 命令 | 功能 | 示例 |
|------|------|------|
| `AT+WSSSID=<ssid>` | 设置WiFi SSID | `AT+WSSSID=Factory_WiFi` |
| `AT+WSKEY=<type>,<password>` | 设置WiFi密码 | `AT+WSKEY=WPA2,psk123456` |
| `AT+NETMODE=<mode>` | 网络模式 | `AT+NETMODE=0` (Station) |
| `AT+IPMODE=<mode>` | IP模式 | `AT+IPMODE=0` (DHCP) |
| `AT+LIP=<ip>` | 设置静态IP | `AT+LIP=192.168.1.100` |
| `AT+TMODE=<mode>` | 工作模式 | `AT+TMODE=0` (TCP Client) |
| `AT+REMOTE=<ip>,<port>` | 目标服务器 | `AT+REMOTE=192.168.1.10,8000` |
| `AT+BAUD=<rate>` | 串口波特率 | `AT+BAUD=9600` |
| `AT+Z` | 保存并重启 | `AT+Z` |

### 5.3 配置示例

```bash
# 1. 设置WiFi
AT+WSSSID=Factory_WiFi_2.4G
AT+WSKEY=WPA2,password123

# 2. 设置网络模式为Station
AT+NETMODE=0

# 3. 设置DHCP
AT+IPMODE=0

# 4. 设置TCP Client模式
AT+TMODE=0

# 5. 设置目标服务器
AT+REMOTE=192.168.1.10,8000

# 6. 设置串口波特率
AT+BAUD=9600

# 7. 保存配置并重启
AT+Z
```

### 5.4 查询命令

```bash
AT+VER       # 查询固件版本
AT+WSSSID?   # 查询当前SSID
AT+LIP?      # 查询当前IP
AT+TMODE?    # 查询工作模式
AT+BAUD?     # 查询串口波特率
```

## 6. 服务器端配置

### 6.1 TCP服务器

本地服务器需要启动TCP服务器监听GE300B的连接。

**Python实现**:

```python
import socket
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TCPServer:
    """TCP服务器，接收GE300B数据"""

    def __init__(self, host='0.0.0.0', port=8000):
        self.host = host
        self.port = port
        self.clients = {}  # {client_addr: client_socket}

    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """处理客户端连接"""
        addr = writer.get_extra_info('peername')
        logger.info(f"客户端已连接: {addr}")
        self.clients[addr] = writer

        try:
            while True:
                # 接收数据
                data = await reader.read(1024)
                if not data:
                    break

                logger.info(f"接收到数据: {data.hex()}")

                # 处理RS485数据
                await self.process_rs485_data(data, addr)

        except Exception as e:
            logger.error(f"处理客户端错误: {e}")
        finally:
            del self.clients[addr]
            writer.close()
            logger.info(f"客户端已断开: {addr}")

    async def process_rs485_data(self, data: bytes, addr):
        """处理RS485数据"""
        # 解析数据帧（参考RS485协议文档）
        if data[0] == 0xAA and data[-1] == 0x55:
            # 验证CRC
            from rs485.protocol import parse_frame
            parsed = parse_frame(data)

            if 'error' not in parsed:
                # 有效数据，转发到业务处理
                logger.info(f"解析数据: {parsed}")

                # 如果是读卡数据
                if parsed['command'] == 0x02:  # 读卡响应
                    uid = parsed['data'].hex()
                    reader_addr = parsed['address']

                    # 上报到业务层
                    await self.forward_to_business({
                        'reader_address': reader_addr,
                        'uid': uid,
                        'source': 'GE300B',
                        'client_addr': addr
                    })

    async def send_to_reader(self, reader_addr: int, frame: bytes):
        """发送命令到读卡器"""
        # 通过GE300B转发到RS485总线
        for addr, writer in self.clients.items():
            writer.write(frame)
            await writer.drain()
            logger.info(f"发送命令到{addr}: {frame.hex()}")

    async def forward_to_business(self, data: dict):
        """转发到业务处理"""
        # 调用业务API
        import aiohttp
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    'http://localhost:8000/api/v1/operations/card_read',
                    json=data
                ) as resp:
                    if resp.status == 200:
                        logger.info("数据上报成功")
            except Exception as e:
                logger.error(f"数据上报失败: {e}")

    async def start(self):
        """启动服务器"""
        server = await asyncio.start_server(
            self.handle_client,
            self.host,
            self.port
        )

        logger.info(f"TCP服务器已启动: {self.host}:{self.port}")

        async with server:
            await server.serve_forever()

# 启动服务器
async def main():
    server = TCPServer()
    await server.start()

if __name__ == "__main__":
    asyncio.run(main())
```

### 6.2 集成到FastAPI

在FastAPI应用中集成TCP服务器：

```python
from fastapi import FastAPI
import asyncio

app = FastAPI()

# 启动时启动TCP服务器
@app.on_event("startup")
async def startup_event():
    from tcp_server import TCPServer
    app.state.tcp_server = TCPServer()
    asyncio.create_task(app.state.tcp_server.start())

# 关闭时停止服务器
@app.on_event("shutdown")
async def shutdown_event():
    if hasattr(app.state, 'tcp_server'):
        # 停止服务器逻辑
        pass
```

## 7. 数据流程

### 7.1 完整数据流

```
[NFC标签] → [NFC读卡器] → [RS485总线] → [ZQWL-GE300B]
                                              │
                                         WiFi传输
                                              │
                                         [工厂WiFi AP]
                                              │
                                         [本地服务器]
                                              │
                                    [TCP服务器 (端口8000)]
                                              │
                                        [业务处理]
```

### 7.2 数据包格式

**RS485帧** (GE300B透传):
```
0xAA [地址] [命令] [长度] [数据] [CRC16] 0x55
```

**TCP传输** (GE300B封装):
```
[TCP包头] [RS485原始数据] [TCP包尾]
```

GE300B默认为**透明传输模式**，直接转发RS485原始数据。

## 8. 测试与调试

### 8.1 网络测试

```bash
# 1. 查看设备IP（登录Web页面或串口查询）
AT+LIP?

# 2. Ping测试
ping 192.168.1.100

# 3. TCP端口测试（服务器端）
nc -l 8000  # 监听8000端口
# 或
telnet 192.168.1.100 8000
```

### 8.2 串口测试

```bash
# 使用USB转RS485连接到电脑
# 使用串口工具测试

# 1. 配置串口参数
# 波特率: 9600
# 数据位: 8
# 停止位: 1
# 校验: None

# 2. 发送测试命令
# 读取设备0x01状态
AA 01 03 00 [CRC] 55
```

### 8.3 数据抓包

**TCP抓包** (服务器端):
```bash
# 使用tcpdump抓包
sudo tcpdump -i any port 8000 -w capture.pcap

# 使用Wireshark分析
wireshark capture.pcap
```

**WiFi抓包** (可选):
```bash
# 使用AIrDump-ng（需要监听模式）
airodump-ng wlan0
```

## 9. 故障排查

### 9.1 常见问题

| 问题 | 可能原因 | 解决方案 |
|------|---------|---------|
| 设备无法连接WiFi | WiFi密码错误或信号弱 | 1. 检查SSID和密码<br>2. 靠近WiFi AP<br>3. 检查WiFi频段(仅2.4G) |
| TCP连接失败 | 服务器IP/端口错误 | 1. 检查目标配置<br>2. 测试服务器端口<br>3. 检查防火墙 |
| 数据乱码 | 波特率不匹配 | 统一GE300B和读卡器波特率为9600 |
| 频繁断线重连 | WiFi信号不稳定 | 1. 调整设备位置<br>2. 增加WiFi AP<br>3. 使用外置天线 |
| 无法读取NFC卡 | RS485总线问题 | 1. 检查A/B线接线<br>2. 检查终端电阻<br>3. 检查读卡器供电 |

### 9.2 诊断步骤

**步骤1: 检查网络连接**
```bash
# 登录Web页面查看
状态页面 → 网络状态
# 检查:
# - WiFi已连接
# - IP地址已获取
# - 信号强度 > -70dBm
```

**步骤2: 检查TCP连接**
```bash
# 设备端
Web页面 → 工作模式 → TCP连接状态
# 应显示: "已连接"

# 服务器端
netstat -an | grep 8000
# 应显示: ESTABLISHED连接
```

**步骤3: 检查RS485通信**
```bash
# 查看串口指示灯
# TX/RX灯闪烁表示有数据

# 使用串口工具监听
# 应能看到 0xAA...0x55 的数据帧
```

**步骤4: 查看日志**
```bash
# 服务器日志
tail -f /var/log/factory-nfc/app.log

# 设备日志（Web页面）
日志 → 系统日志
```

## 10. 高级配置

### 10.1 多设备部署

如果部署多个GE300B，需要：

```yaml
# 设备1: 区域A
设备名称: GE300B_ZoneA
WiFi名称: 不变（使用同一WiFi）
静态IP: 192.168.1.101
目标服务器: 192.168.1.10:8000

# 设备2: 区域B
设备名称: GE300B_ZoneB
WiFi名称: 不变（使用同一WiFi）
静态IP: 192.168.1.102
目标服务器: 192.168.1.10:8000
```

**服务器端识别**:
- 通过IP地址区分设备
- 或通过数据内容（读卡器地址）区分

### 10.2 断网缓存

GE300B支持断网缓存（部分型号）：

```yaml
# Web配置
高级功能 → 断网缓存
缓存启用: 是
缓存容量: 1000条
上传模式: 恢复后自动上传
```

### 10.3 固件升级

```bash
# 1. 下载固件（厂商官网）
# 2. 登录Web页面
系统维护 → 固件升级
选择固件文件 → 上传 → 重启
```

## 11. 安全配置

### 11.1 网络安全

```yaml
# WiFi安全
加密方式: WPA2-PSK 或 WPA3
密码强度: 建议12位以上，包含字母数字符号

# 通信加密（如果需要）
使用VPN或TLS加密
```

### 11.2 访问控制

```yaml
# Web登录密码
默认密码: admin/admin
修改为强密码

# IP白名单（可选）
仅允许特定IP访问设备
```

## 12. 维护建议

- **定期检查**: 每月检查WiFi信号强度和连接状态
- **日志备份**: 定期下载设备日志
- **固件更新**: 关注厂商固件更新，及时升级
- **备机准备**: 关键区域准备备用设备
- **环境监控**: 监控设备温度和供电电压

---

**文档版本**: v1.0
**创建日期**: 2026-01-27
**设备型号**: ZQWL-GE300B
**作者**: Claude Code Assistant
