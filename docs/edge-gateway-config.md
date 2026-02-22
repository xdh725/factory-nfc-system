# 边缘网关配置指南

## 1. 边缘网关概述

边缘网关是RS485设备和以太网之间的桥梁，负责：
- RS485总线管理
- 协议转换（RS485 ↔ TCP/IP）
- 设备寻址和轮询
- 数据缓存和转发
- 设备状态监控

## 2. 硬件选型

### 2.1 推荐网关设备

| 型号 | RS485端口数 | 以太网 | 特点 | 参考价格 |
|------|-----------|--------|------|---------|
| USR-TCP232-304 | 4路 | 100Mbps | 4个RS485，支持Modbus | ¥400-600 |
| ZLAN5143 | 1路 | 100Mbps | 单RS485，低成本 | ¥200-300 |
| MGate MB3170 | 2路 | 10/100Mbps | 工业级，Modbus网关 | ¥800-1200 |
| 树莓派 + RS485 HAT | 可扩展 | 千兆 | 可编程，灵活 | ¥500-800 |
| STM32 + W5500 | 自定义 | 100Mbps | 嵌入式方案 | ¥150-300 |

### 2.2 推荐方案：树莓派边缘网关

**硬件清单**:
- 树莓派 4B (2GB内存) × 1
- RS485 HAT (如 Waveshare RS485 CAN HAT) × 1
- 16GB TF卡 × 1
- 5V电源适配器 × 1
- DIN导轨安装套件 × 1

**优势**:
- 可编程性强，Python开发
- 成本相对较低
- 社区支持好
- 可扩展多个RS485 HAT

## 3. 硬件连接

### 3.1 RS485 HAT安装

```bash
# 1. 安装RS485 HAT到树莓派GPIO接口
# 2. 配置串口
sudo raspi-config
# 选择: Interface Options -> Serial Port
# - Enable serial port hardware: Yes
# - Enable serial console: No (关闭串口控制台)

# 3. 重启树莓派
sudo reboot
```

### 3.2 RS485总线连接

```
树莓派 RS485 HAT                     读卡器网络
┌──────────────────┐                  ┌──────────┐
│                  │  A (Data+)   ┌───┤ 读卡器1  │  地址0x01
│                  ├─────────────┼───┤          │
│                  │              │   └──────────┘
│    RS485 HAT     │              │   ┌──────────┐
│                  │  B (Data-)  ├───┤ 读卡器2  │  地址0x02
│                  ├─────────────┤   │          │
│                  │              └───┴──────────┘
│                  │  GND        ┌───┐   ...
│                  ├─────────────┤   │
└──────────────────┘             120Ω 终端电阻
```

**接线说明**:
```bash
# A线 (Data+): 黄色，连接所有读卡器的A端子
# B线 (Data-): 绿色，连接所有读卡器的B端子
# GND: 黑色，连接所有读卡器的GND
# 总线两端加装120Ω终端电阻
# 使用屏蔽双绞线，屏蔽层单端接地
```

## 4. 软件环境配置

### 4.1 系统配置

```bash
# 1. 更新系统
sudo apt update && sudo apt upgrade -y

# 2. 安装Python和依赖
sudo apt install -y python3 python3-pip python3-venv git

# 3. 创建工作目录
mkdir -p /opt/edge-gateway
cd /opt/edge-gateway

# 4. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 5. 安装Python包
pip install pyserial asyncio fastapi uvicorn redis
```

### 4.2 串口配置

```bash
# 查看串口设备
ls /dev/ttyAMA* /dev/ttyS*

# 测试串口（假设是/dev/ttyAMA0）
sudo apt install minicom
sudo minicom -D /dev/ttyAMA0 -b 9600

# 配置串口权限
sudo usermod -a -G dialout pi
sudo chmod 666 /dev/ttyAMA0
```

### 4.3 网络配置

```bash
# 配置静态IP (可选)
sudo vim /etc/dhcpcd.conf

# 添加以下内容
interface eth0
static ip_address=192.168.1.100/24
static routers=192.168.1.1
static domain_name_servers=8.8.8.8

# 重启网络服务
sudo systemctl restart dhcpcd
```

## 5. 边缘网关软件实现

### 5.1 项目结构

```
/opt/edge-gateway/
├── main.py                 # 主程序入口
├── config/
│   ├── settings.yaml       # 配置文件
│   └── readers.json        # 读卡器配置
├── rs485/
│   ├── driver.py           # RS485驱动
│   ├── protocol.py         # 协议解析
│   └── device_manager.py   # 设备管理
├── network/
│   ├── tcp_client.py       # TCP客户端
│   └── data_forwarder.py   # 数据转发
├── utils/
│   └── logger.py           # 日志工具
└── requirements.txt        # 依赖列表
```

### 5.2 配置文件

**config/settings.yaml**:
```yaml
# RS485配置
rs485:
  port: "/dev/ttyAMA0"
  baudrate: 9600
  timeout: 0.5

# 服务器配置
server:
  host: "192.168.1.10"  # 本地服务器IP
  port: 8000
  protocol: "http"
  reconnect_interval: 5  # 重连间隔(秒)

# 读卡器配置
readers:
  - address: 0x01
    name: "区域A-读卡器1"
    zone_id: 1
    location: "工具柜1"

  - address: 0x02
    name: "区域A-读卡器2"
    zone_id: 1
    location: "工具柜2"

# 轮询配置
polling:
  enabled: true
  interval: 1000  # 轮询间隔(毫秒)
  batch_size: 10   # 每次轮询设备数

# 缓存配置
cache:
  enabled: true
  max_size: 1000
  sync_interval: 5  # 同步间隔(秒)

# 日志配置
logging:
  level: "INFO"
  file: "/var/log/edge-gateway/gateway.log"
  rotation: "100 MB"
  retention: "7 days"
```

### 5.3 RS485驱动实现

**rs485/driver.py**:
```python
import serial
import threading
import logging
from typing import Callable, Optional

logger = logging.getLogger(__name__)

class RS485Driver:
    """RS485串口驱动"""

    def __init__(self, port: str, baudrate: int = 9600, timeout: float = 0.5):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial: Optional[serial.Serial] = None
        self.lock = threading.Lock()
        self.data_callback: Optional[Callable] = None

    def connect(self) -> bool:
        """连接串口"""
        try:
            self.serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.timeout
            )
            logger.info(f"RS485串口已连接: {self.port}")
            return True
        except Exception as e:
            logger.error(f"串口连接失败: {e}")
            return False

    def disconnect(self):
        """断开串口"""
        if self.serial and self.serial.is_open:
            self.serial.close()
            logger.info("RS485串口已断开")

    def send_frame(self, frame: bytes) -> bool:
        """发送数据帧"""
        if not self.serial or not self.serial.is_open:
            logger.error("串口未连接")
            return False

        try:
            with self.lock:
                self.serial.write(frame)
                self.serial.flush()
                logger.debug(f"发送帧: {frame.hex()}")
                return True
        except Exception as e:
            logger.error(f"发送失败: {e}")
            return False

    def receive_frame(self, timeout: float = None) -> Optional[bytes]:
        """接收数据帧"""
        if not self.serial or not self.serial.is_open:
            return None

        try:
            if timeout:
                old_timeout = self.serial.timeout
                self.serial.timeout = timeout

            # 等待帧头
            while True:
                byte = self.serial.read(1)
                if not byte:
                    return None
                if byte == b'\xAA':
                    break

            # 读取剩余数据
            frame = b'\xAA' + self.serial.read(self.serial.in_waiting)

            if timeout:
                self.serial.timeout = old_timeout

            logger.debug(f"接收帧: {frame.hex()}")
            return frame

        except Exception as e:
            logger.error(f"接收失败: {e}")
            return None

    def start_listening(self, callback: Callable):
        """启动监听线程"""
        self.data_callback = callback

        def listen_loop():
            while self.serial and self.serial.is_open:
                frame = self.receive_frame()
                if frame and self.data_callback:
                    self.data_callback(frame)

        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
        logger.info("串口监听已启动")
```

### 5.4 设备管理器

**rs485/device_manager.py**:
```python
import asyncio
import logging
from typing import Dict, List
from .driver import RS485Driver
from .protocol import build_frame, parse_frame, CMD_READ_CARD

logger = logging.getLogger(__name__)

class DeviceManager:
    """读卡器设备管理器"""

    def __init__(self, driver: RS485Driver, readers: List[Dict]):
        self.driver = driver
        self.readers = readers  # 读卡器列表
        self.reader_status: Dict[int, Dict] = {}  # 设备状态

        # 初始化设备状态
        for reader in readers:
            addr = reader['address']
            self.reader_status[addr] = {
                'online': False,
                'last_seen': None,
                'error_count': 0
            }

    async def poll_device(self, address: int) -> Dict:
        """轮询单个设备"""
        # 发送读卡命令
        frame = build_frame(address, CMD_READ_CARD, bytes([10]))  # 10秒超时
        self.driver.send_frame(frame)

        # 等待响应
        response = self.driver.receive_frame(timeout=10.5)

        if response:
            parsed = parse_frame(response)
            if not parsed.get('error'):
                # 设备在线
                self.reader_status[address]['online'] = True
                self.reader_status[address]['last_seen'] = asyncio.get_event_loop().time()
                self.reader_status[address]['error_count'] = 0

                if parsed['command'] == 0x02:  # 读卡响应
                    uid = parsed['data'].hex()
                    logger.info(f"设备{address:02X}读到卡: {uid}")
                    return {
                        'address': address,
                        'type': 'card_read',
                        'uid': uid
                    }

        # 设备离线或无响应
        self.reader_status[address]['error_count'] += 1
        if self.reader_status[address]['error_count'] >= 3:
            self.reader_status[address]['online'] = False
            logger.warning(f"设备{address:02X}离线")

        return None

    async def poll_all_devices(self):
        """轮询所有设备"""
        results = []
        for reader in self.readers:
            result = await self.poll_device(reader['address'])
            if result:
                results.append(result)
        return results

    def get_device_info(self, address: int) -> Dict:
        """获取设备信息"""
        for reader in self.readers:
            if reader['address'] == address:
                return reader
        return None

    def get_all_status(self) -> Dict:
        """获取所有设备状态"""
        return self.reader_status
```

### 5.5 数据转发服务

**network/data_forwarder.py**:
```python
import aiohttp
import asyncio
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class DataForwarder:
    """数据转发服务"""

    def __init__(self, server_url: str):
        self.server_url = server_url
        self.session: aiohttp.ClientSession = None
        self.data_queue: asyncio.Queue = asyncio.Queue(maxsize=10000)
        self.running = False

    async def start(self):
        """启动转发服务"""
        self.session = aiohttp.ClientSession()
        self.running = True

        # 启动发送任务
        asyncio.create_task(self._send_loop())

        logger.info("数据转发服务已启动")

    async def stop(self):
        """停止转发服务"""
        self.running = False
        if self.session:
            await self.session.close()
        logger.info("数据转发服务已停止")

    async def add_data(self, data: Dict):
        """添加数据到队列"""
        try:
            await self.data_queue.put(data)
        except asyncio.QueueFull:
            logger.error("数据队列已满，丢弃数据")

    async def _send_loop(self):
        """发送循环"""
        while self.running:
            try:
                # 批量获取数据
                batch = []
                for _ in range(10):  # 每次最多10条
                    try:
                        data = await asyncio.wait_for(
                            self.data_queue.get(),
                            timeout=1.0
                        )
                        batch.append(data)
                    except asyncio.TimeoutError:
                        break

                if batch:
                    await self._send_batch(batch)

            except Exception as e:
                logger.error(f"发送失败: {e}")
                await asyncio.sleep(5)  # 错误后等待

    async def _send_batch(self, batch: List[Dict]):
        """批量发送数据"""
        url = f"{self.server_url}/api/v1/gateway/data"

        try:
            async with self.session.post(url, json=batch) as response:
                if response.status == 200:
                    logger.debug(f"成功发送{len(batch)}条数据")
                else:
                    logger.error(f"发送失败: HTTP {response.status}")

        except Exception as e:
            logger.error(f"发送失败: {e}")
            # 重新入队
            for data in batch:
                await self.data_queue.put(data)
```

### 5.6 主程序

**main.py**:
```python
import asyncio
import signal
import logging
import yaml
from pathlib import Path

from rs485.driver import RS485Driver
from rs485.device_manager import DeviceManager
from network.data_forwarder import DataForwarder

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EdgeGateway:
    """边缘网关主程序"""

    def __init__(self, config_file: str = "config/settings.yaml"):
        # 加载配置
        with open(config_file) as f:
            self.config = yaml.safe_load(f)

        # 初始化组件
        self.driver = RS485Driver(
            port=self.config['rs485']['port'],
            baudrate=self.config['rs485']['baudrate'],
            timeout=self.config['rs485']['timeout']
        )

        self.device_manager = DeviceManager(
            driver=self.driver,
            readers=self.config['readers']
        )

        server_url = f"{self.config['server']['protocol']}://{self.config['server']['host']}:{self.config['server']['port']}"
        self.forwarder = DataForwarder(server_url)

        self.running = False

    async def start(self):
        """启动网关"""
        logger.info("启动边缘网关...")

        # 连接串口
        if not self.driver.connect():
            logger.error("串口连接失败")
            return

        # 启动数据转发
        await self.forwarder.start()

        self.running = True

        # 启动轮询任务
        asyncio.create_task(self._polling_loop())

        # 启动状态上报任务
        asyncio.create_task(self._status_report_loop())

        logger.info("边缘网关已启动")

    async def stop(self):
        """停止网关"""
        logger.info("停止边缘网关...")
        self.running = False
        await self.forwarder.stop()
        self.driver.disconnect()
        logger.info("边缘网关已停止")

    async def _polling_loop(self):
        """轮询循环"""
        interval = self.config['polling']['interval'] / 1000  # 转换为秒

        while self.running:
            try:
                # 轮询所有设备
                results = await self.device_manager.poll_all_devices()

                # 转发数据
                for result in results:
                    await self.forwarder.add_data(result)

                # 等待下一次轮询
                await asyncio.sleep(interval)

            except Exception as e:
                logger.error(f"轮询错误: {e}")
                await asyncio.sleep(interval)

    async def _status_report_loop(self):
        """状态上报循环"""
        while self.running:
            try:
                # 每60秒上报一次设备状态
                await asyncio.sleep(60)

                status = {
                    'type': 'device_status',
                    'devices': self.device_manager.get_all_status()
                }
                await self.forwarder.add_data(status)

            except Exception as e:
                logger.error(f"状态上报错误: {e}")

async def main():
    """主函数"""
    gateway = EdgeGateway()

    # 信号处理
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, lambda: asyncio.create_task(gateway.stop()))

    # 启动网关
    await gateway.start()

    # 等待停止
    try:
        while gateway.running:
            await asyncio.sleep(1)
    except:
        pass

if __name__ == "__main__":
    asyncio.run(main())
```

## 6. 服务配置

### 6.1 Systemd服务

创建 `/etc/systemd/system/edge-gateway.service`:

```ini
[Unit]
Description=Factory NFC Edge Gateway
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/opt/edge-gateway
Environment="PATH=/opt/edge-gateway/venv/bin"
ExecStart=/opt/edge-gateway/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务:

```bash
# 重载配置
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start edge-gateway

# 开机自启
sudo systemctl enable edge-gateway

# 查看状态
sudo systemctl status edge-gateway

# 查看日志
sudo journalctl -u edge-gateway -f
```

## 7. 调试与测试

### 7.1 串口测试

```bash
# 测试串口连接
python3 -c "
import serial
ser = serial.Serial('/dev/ttyAMA0', 9600, timeout=1)
print(f'串口已打开: {ser.is_open}')
ser.close()
"
```

### 7.2 协议测试

```bash
# 测试读取单个设备
python3 << EOF
from rs485.driver import RS485Driver
from rs485.protocol import build_frame, parse_frame

driver = RS485Driver('/dev/ttyAMA0')
driver.connect()

# 查询设备0x01
frame = build_frame(0x01, 0x03, b'')
driver.send_frame(frame)

# 接收响应
response = driver.receive_frame(timeout=1)
print(f'响应: {response.hex()}')

parsed = parse_frame(response)
print(f'解析: {parsed}')

driver.disconnect()
EOF
```

### 7.3 网络测试

```bash
# 测试服务器连接
curl http://192.168.1.10:8000/api/v1/health

# 测试数据上报
curl -X POST http://192.168.1.10:8000/api/v1/gateway/data \
  -H "Content-Type: application/json" \
  -d '[{"address":1,"type":"card_read","uid":"04123456789"}]'
```

## 8. 监控与维护

### 8.1 日志监控

```bash
# 实时查看日志
tail -f /var/log/edge-gateway/gateway.log

# 查看错误日志
grep ERROR /var/log/edge-gateway/gateway.log

# 统计在线设备
grep "设备.*离线" /var/log/edge-gateway/gateway.log | wc -l
```

### 8.2 性能监控

```bash
# 查看CPU使用率
top -bn1 | grep python

# 查看内存使用
free -h

# 查看串口流量
sudo iptables -I INPUT -p tcp --dport 8000 -j ACCEPT
```

## 9. 故障排查

| 问题 | 可能原因 | 解决方案 |
|------|---------|---------|
| 串口无法打开 | 权限不足 | `sudo chmod 666 /dev/ttyAMA0` |
| 所有设备离线 | RS485接线错误 | 检查A/B线连接和终端电阻 |
| 部分设备离线 | 地址冲突或设备故障 | 检查设备拨码开关 |
| 数据无法上传 | 网络不通 | ping服务器IP，检查防火墙 |
| 服务频繁重启 | 内存不足或程序崩溃 | 查看日志，增加内存 |

---

**文档版本**: v1.0
**创建日期**: 2026-01-27
**作者**: Claude Code Assistant
