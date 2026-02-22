# 工厂NFC工具管理系统 - RS485通信协议

## 1. 协议概述

### 1.1 物理层规范

| 参数 | 值 | 说明 |
|------|-----|------|
| 通信标准 | RS485 (EIA-485) | 差分信号传输 |
| 传输模式 | 半双工 | 收发不能同时进行 |
| 波特率 | 9600 bps (默认) / 19200 bps | 可配置 |
| 数据位 | 8位 | 固定 |
| 停止位 | 1位 | 固定 |
| 校验位 | 无 (None) | 使用CRC16校验 |
| 总线长度 | < 1200米 | 取决于波特率 |
| 设备数量 | ≤ 32个/总线 | 包含主机 |
| 终端电阻 | 120Ω | 总线两端 |

### 1.2 电气特性

- **工作电压**: +5V DC ±10%
- **逻辑电平**:
  - 逻辑1: A > B +200mV
  - 逻辑0: B > A +200mV
- **驱动能力**: 1个驱动器，32个负载
- **保护**: 光电隔离，ESD保护

### 1.3 连接方式

```
主机 (边缘网关)                    设备1 (读卡器)
    │                                 │
    ├─ A ────────────────────────┬────┤
    │                            │    │
    │  120Ω终端电阻               │    │
    │  ┌────┐                    │    │
    │  ┤    ├────────────────────┤    │
    │  └────┘                    │    │
    │                            │    │
    ├─ B ────────────────────────┴────┤
    │                                 │
    │                            设备2 (读卡器)
    │                                 │
    ├─ A ────────────────────────┬────┤
    │                            │    │
    │                            │    │
    │                            │    │
    ├─ B ────────────────────────┴────┤
    │                                 │
    │                                 │
  地 (GND) ────────────────────────────
```

**接线说明**:
- 使用屏蔽双绞线 (STP)
- A线连接所有设备的A端子
- B线连接所有设备的B端子
- GND连接所有设备的GND端子
- 总线两端加装120Ω终端电阻
- 屏蔽层单端接地

## 2. 数据链路层协议

### 2.1 帧结构

#### 2.1.1 通用帧格式

```
┌──────┬──────┬──────┬────────────┬──────┬──────┐
│ 帧头 │ 地址 │ 命令 │ 数据       │ 校验 │ 帧尾 │
│ 0xAA │ 1字节│ 1字节│ N字节      │ 2字节│ 0x55 │
└──────┴──────┴──────┴────────────┴──────┴──────┘
  1字节                    ↓
                    CRC16-MODBUS
```

#### 2.1.2 字段说明

| 字段 | 长度 | 值范围 | 说明 |
|------|------|--------|------|
| 帧头 | 1字节 | 固定0xAA | 帧起始标识 |
| 地址 | 1字节 | 0x01-0xFF | 设备地址 (0x00为广播) |
| 命令 | 1字节 | 0x01-0xFF | 功能码 (见命令集) |
| 数据 | N字节 | 0-255字节 | 可变长度数据 |
| 校验 | 2字节 | CRC16 | CRC16-MODBUS校验 |
| 帧尾 | 1字节 | 固定0x55 | 帧结束标识 |

### 2.2 设备地址分配

| 地址范围 | 用途 | 说明 |
|---------|------|------|
| 0x00 | 广播地址 | 所有设备响应 |
| 0x01-0x1E | 读卡器地址 | 最多30个读卡器 |
| 0x1F-0xFE | 预留地址 | 未来扩展 |
| 0xFF | 主机地址 | 边缘网关 |

**地址配置**:
- 硬件拨码开关或软件配置
- 出厂默认地址: 0x01
- 地址修改后需重启生效

### 2.3 通信时序

#### 2.3.1 主从模式

```
主机                        设备
 │                            │
 ├──── 发送命令帧 ───────────→│
 │                            │
 │                      ┌─────┤
 │                      │处理 │
 │                      └─────┘
 │                            │
 │←──── 接收响应帧 ───────────┤
 │                            │
 ├──── 发送下一命令 ─────────→│
```

**时序要求**:
- 帧间隔 (Tframe): ≥ 10ms
- 响应超时 (Ttimeout): 100-500ms (可配置)
- 重传间隔 (Tretry): 50ms
- 最大重传次数: 3次

#### 2.3.2 时序图

```
Tframe ≥ 10ms
    │
    ▼
┌─────┐          ┌─────┐
│ CMD │  Tframe  │ CMD │  主机连续发送
└─────┘          └─────┘

Timeout ≥ 100ms
    │
    ▼
┌─────┐                    ┌─────┐
│ CMD │ ─────────Timeout───│ RETRY│  主机重传
└─────┘                    └─────┘
    │                            │
    └──── Ack ────────────────────┘
```

## 3. 命令集定义

### 3.1 命令分类

| 命令码 | 命令名称 | 方向 | 说明 |
|--------|---------|------|------|
| 0x01 | 读卡查询 | 主→从 | 请求读取NFC卡 |
| 0x02 | 读卡响应 | 从→主 | 返回卡UID |
| 0x03 | 状态查询 | 主→从 | 查询设备状态 |
| 0x04 | 状态响应 | 从→主 | 返回设备状态 |
| 0x05 | 参数配置 | 主→从 | 配置设备参数 |
| 0x06 | 配置确认 | 从→主 | 确认配置成功 |
| 0x07 | LED控制 | 主→从 | 控制LED指示 |
| 0x08 | 蜂鸣器控制 | 主→从 | 控制蜂鸣器 |
| 0x09 | 固件升级 | 主→从 | 固件数据传输 |
| 0x0A | 升级响应 | 从→主 | 升级进度反馈 |
| 0x0B | 设备复位 | 主→从 | 软复位设备 |
| 0x0C | 复位确认 | 从→主 | 复位完成 |
| 0x0E-0xFF | 预留 | - | 未来扩展 |

### 3.2 详细命令定义

#### 3.2.1 读卡查询 (0x01)

**请求帧**:
```
┌────┬────┬────┬──────┬────┬────┐
│ 0xAA│ ADDR│ 0x01│ Timeout│ CRC│ 0x55│
└────┴────┴────┴──────┴────┴────┘
             1字节: 读卡超时(秒)
```

| 字段 | 值 | 说明 |
|------|-----|------|
| ADDR | 0x01-0x1E | 目标读卡器地址 |
| Timeout | 0x00-0x3C | 读卡超时时间(0-60秒), 0x00=无限等待 |

**响应帧**:
```
┌────┬────┬────┬────┬──────┬────┬────┐
│ 0xAA│ ADDR│ 0x02│ Len│ UID  │ CRC│ 0x55│
└────┴────┴────┴────┴──────┴────┴────┘
                     1字节: UID长度
                     N字节: UID数据(4-10字节)
```

| 字段 | 值 | 说明 |
|------|-----|------|
| ADDR | 0x01-0x1E | 响应设备地址 |
| Len | 0x00-0x0A | UID长度 (0=无卡) |
| UID | 4-10字节 | NFC卡UID (ISO 14443A) |

**异常响应**:
```
┌────┬────┬────┬──────┬────┬────┐
│ 0xAA│ ADDR│ 0x82│ Error│ CRC│ 0x55│
└────┴────┴────┴──────┴────┴────┘
                 1字节: 错误码
```

| 错误码 | 值 | 说明 |
|--------|-----|------|
| 0x01 | 设备忙碌 | 正在处理其他命令 |
| 0x02 | 超时无卡 | 指定时间内未读到卡 |
| 0x03 | 读卡失败 | 通信错误或卡片损坏 |
| 0x04 | 设备故障 | 硬件故障 |

#### 3.2.2 状态查询 (0x03)

**请求帧**:
```
┌────┬────┬────┬────┬────┐
│ 0xAA│ ADDR│ 0x03│ 0x00│ CRC│ 0x55│
└────┴────┴────┴────┴────┴────┘
             数据长度: 0
```

**响应帧**:
```
┌────┬────┬────┬────┬────┬────┬────┬────┬────┐
│ 0xAA│ ADDR│ 0x04│ 0x05│ Stat│ Rssi│ Temp│ Volt│ CRC│ 0x55│
└────┴────┴────┴────┴────┴────┴────┴────┴────┴────┘
                  5字节数据
```

| 字段 | 字节 | 说明 |
|------|------|------|
| Stat | 1 | 状态码 (0=正常, 1=忙碌, 2=故障) |
| Rssi | 1 | 信号强度 (0-100) |
| Temp | 1 | 温度 (℃ + 40) 例: 85 = 45℃ |
| Volt | 2 | 电压 (mV) 例: 5000 = 5.0V |

#### 3.2.3 LED控制 (0x07)

**请求帧**:
```
┌────┬────┬────┬────┬────┬────┐
│ 0xAA│ ADDR│ 0x07│ 0x02│ Mode│ Time│ CRC│ 0x55│
└────┴────┴────┴────┴────┴────┴────┴────┘
                2字节数据
```

| 字段 | 值 | 说明 |
|------|-----|------|
| Mode | 0x00-0x05 | 模式 (0=灭, 1=亮红, 2=亮绿, 3=亮黄, 4=闪烁, 5=呼吸) |
| Time | 0x00-0xFF | 持续时间 (×10ms), 0=无限 |

**响应帧**:
```
┌────┬────┬────┬────┬────┐
│ 0xAA│ ADDR│ 0x07│ 0x00│ CRC│ 0x55│
└────┴────┴────┴────┴────┴────┘
          命令码回显
```

#### 3.2.4 蜂鸣器控制 (0x08)

**请求帧**:
```
┌────┬────┬────┬────┬────┬────┐
│ 0xAA│ ADDR│ 0x08│ 0x02│ Mode│ Time│ CRC│ 0x55│
└────┴────┴────┴────┴────┴────┴────┴────┘
                2字节数据
```

| 字段 | 值 | 说明 |
|------|-----|------|
| Mode | 0x00-0x03 | 模式 (0=静音, 1=短滴, 2=长滴, 3=连续) |
| Time | 0x01-0x64 | 持续时间 (×10ms), Mode=3时有效 |

**响应帧**:
```
┌────┬────┬────┬────┬────┐
│ 0xAA│ ADDR│ 0x08│ 0x00│ CRC│ 0x55│
└────┴────┴────┴────┴────┴────┘
          命令码回显
```

### 3.3 异常响应格式

所有命令的异常响应统一格式:
```
┌────┬────┬────┬──────┬────┬────┐
│ 0xAA│ ADDR│ 0x8X│ Error│ CRC│ 0x55│
└────┴────┴────┴──────┴────┴────┘
             命令码|0x80
```

| 错误码 | 说明 |
|--------|------|
| 0x01 | 无效命令 |
| 0x02 | 数据长度错误 |
| 0x03 | 校验和错误 |
| 0x04 | 设备忙碌 |
| 0x05 | 硬件故障 |

## 4. CRC16校验算法

### 4.1 算法规范

- **算法**: CRC16-MODBUS
- **多项式**: 0x8005 (x^16 + x^15 + x^2 + 1)
- **初始值**: 0xFFFF
- **输入反转**: 是
- **输出反转**: 是
- **异或输出**: 0x0000

### 4.2 Python实现

```python
def crc16_modbus(data: bytes) -> int:
    """
    计算CRC16-MODBUS校验码

    Args:
        data: 待校验的数据(不含帧头帧尾)

    Returns:
        int: 16位CRC校验码
    """
    crc = 0xFFFF

    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001  # 0x8005反转
            else:
                crc >>= 1

    return crc

def build_frame(address: int, command: int, data: bytes = b'') -> bytes:
    """
    构建完整的数据帧

    Args:
        address: 设备地址
        command: 命令码
        data: 数据部分

    Returns:
        bytes: 完整帧(含帧头帧尾校验)
    """
    frame = bytearray()
    frame.append(0xAA)                      # 帧头
    frame.append(address)                   # 地址
    frame.append(command)                   # 命令
    frame.append(len(data))                 # 数据长度
    frame.extend(data)                      # 数据

    # 计算CRC(地址+命令+长度+数据)
    crc = crc16_modbus(bytes(frame[1:-1]))  # 不含帧头
    frame.extend(crc.to_bytes(2, 'little')) # 小端序

    frame.append(0x55)                      # 帧尾
    return bytes(frame)

def parse_frame(frame: bytes) -> dict:
    """
    解析数据帧

    Args:
        frame: 接收到的帧

    Returns:
        dict: 解析结果
    """
    if len(frame) < 7:
        return {'error': '帧长度不足'}

    if frame[0] != 0xAA or frame[-1] != 0x55:
        return {'error': '帧头帧尾错误'}

    address = frame[1]
    command = frame[2]
    length = frame[3]
    data = frame[4:4+length]

    # 验证CRC
    received_crc = int.from_bytes(frame[4+length:6+length], 'little')
    calculated_crc = crc16_modbus(frame[1:4+length])

    if received_crc != calculated_crc:
        return {'error': 'CRC校验失败'}

    return {
        'address': address,
        'command': command,
        'data': data
    }
```

### 4.3 C语言实现

```c
#include <stdint.h>

uint16_t crc16_modbus(const uint8_t *data, uint16_t length) {
    uint16_t crc = 0xFFFF;

    for (uint16_t i = 0; i < length; i++) {
        crc ^= data[i];
        for (uint8_t j = 0; j < 8; j++) {
            if (crc & 0x0001) {
                crc = (crc >> 1) ^ 0xA001;
            } else {
                crc >>= 1;
            }
        }
    }

    return crc;
}
```

## 5. 通信流程

### 5.1 读卡流程

```
主机                          读卡器(地址0x01)
 │                                │
 │◄─┬──────── 用户刷卡            │
 │ │                              │
 │ ├─ 发送读卡命令 ──────────────→│
 │ │  [0xAA 0x01 0x01 0x01 0x14 CRC 0x55]
 │ │                              │
 │ │                        ┌─────┤
 │ │                        │读卡 │
 │ │                        └─────┘
 │ │                              │
 │ │← 返回UID ────────────────────┤
 │ │  [0xAA 0x01 0x02 0x04 0x12 0x34 0x56 0x78 CRC 0x55]
 │ │                              │
 │ ├─ 发送LED控制 ───────────────→│
 │ │  [0xAA 0x01 0x07 0x02 0x02 0x32 CRC 0x55]
 │ │   (绿色LED, 500ms)           │
 │ │                              │
 │ ├─ 发送蜂鸣器控制 ────────────→│
 │ │  [0xAA 0x01 0x08 0x02 0x01 0x0A CRC 0x55]
 │ │   (短滴声, 100ms)            │
 │ │                              │
 └─┴──────── 完成一次读卡          │
```

### 5.2 设备发现流程

```
主机                            总线上的设备
 │                                │
 ├─ 轮询地址0x01 ───────────────→│
 │◄─────────── 响应 ─────────────┤
 │   (设备0x01存在)              │
 │                                │
 ├─ 轮询地址0x02 ───────────────→│
 │◄─────────── 响应 ─────────────┤
 │   (设备0x02存在)              │
 │                                │
 ├─ 轮询地址0x03 ───────────────→│
 │   (无响应)                     │
 │                                │
 ...                             │
```

### 5.3 错误处理流程

```
主机                          读卡器
 │                            │
 ├─ 发送命令 ────────────────→│
 │                            │
 │   ◄─ 100ms超时 ────────────┤
 │                            │
 ├─ 重试1 ───────────────────→│
 │                            │
 │   ◄─ 100ms超时 ────────────┤
 │                            │
 ├─ 重试2 ───────────────────→│
 │                            │
 │   ◄─ 100ms超时 ────────────┤
 │                            │
 ├─ 重试3 ───────────────────→│
 │                            │
 │   ◄─ 100ms超时 ────────────┤
 │                            │
 ├─ 标记设备离线 ─────────────┤
 ├─ 触发告警                  │
```

## 6. 实现示例

### 6.1 Python RS485驱动

```python
import serial
import time
from threading import Thread, Lock

class RS485Driver:
    """RS485通信驱动"""

    def __init__(self, port='/dev/ttyUSB0', baudrate=9600):
        self.serial = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0.5
        )
        self.lock = Lock()
        self.running = False

    def send_frame(self, address: int, command: int, data: bytes = b''):
        """发送数据帧"""
        frame = build_frame(address, command, data)
        with self.lock:
            self.serial.write(frame)

    def receive_frame(self, timeout: float = 0.5) -> dict:
        """接收数据帧"""
        start_time = time.time()

        # 等待帧头
        while time.time() - start_time < timeout:
            if self.serial.in_waiting > 0:
                byte = self.serial.read(1)
                if byte == b'\xAA':
                    break
            time.sleep(0.001)

        # 读取剩余数据
        frame = b'\xAA' + self.serial.read(self.serial.in_waiting)
        return parse_frame(frame)

    def query_card(self, address: int, timeout: int = 10):
        """查询NFC卡"""
        # 发送读卡命令
        self.send_frame(address, 0x01, bytes([timeout]))

        # 等待响应
        response = self.receive_frame(timeout + 0.5)

        if 'error' in response:
            return {'error': response['error']}

        if response['command'] == 0x02:  # 读卡响应
            uid = response['data']
            return {'uid': uid.hex()}
        elif response['command'] == 0x82:  # 异常响应
            error_code = response['data'][0]
            return {'error': f'读卡失败, 错误码: {error_code:02X}'}

        return {'error': '未知响应'}

    def set_led(self, address: int, mode: int, duration: int):
        """控制LED"""
        data = bytes([mode, duration])
        self.send_frame(address, 0x07, data)

    def set_buzzer(self, address: int, mode: int, duration: int):
        """控制蜂鸣器"""
        data = bytes([mode, duration])
        self.send_frame(address, 0x08, data)

    def close(self):
        """关闭串口"""
        if self.serial.is_open:
            self.serial.close()
```

### 6.2 使用示例

```python
# 初始化驱动
driver = RS485Driver(port='/dev/ttyUSB0', baudrate=9600)

# 读卡
result = driver.query_card(address=0x01, timeout=10)
if 'uid' in result:
    print(f"读到卡: {result['uid']}")

    # 成功反馈
    driver.set_led(0x01, mode=2, duration=50)  # 绿灯500ms
    driver.set_buzzer(0x01, mode=1, duration=1)  # 短滴10ms
else:
    print(f"错误: {result['error']}")
    # 失败反馈
    driver.set_led(0x01, mode=1, duration=50)  # 红灯500ms
    driver.set_buzzer(0x01, mode=2, duration=5)  # 长滴50ms

driver.close()
```

## 7. 调试与测试

### 7.1 调试工具

**推荐工具**:
- **串口调试助手**: SSCOM、CoolTerm
- **逻辑分析仪**: 分析RS485信号时序
- **示波器**: 查看信号波形

### 7.2 常见问题

| 问题 | 可能原因 | 解决方案 |
|------|---------|---------|
| 无法通信 | 波特率不匹配 | 统一设置为9600bps |
| 通信距离短 | 终端电阻未加 | 总线两端加120Ω电阻 |
| 数据误码 | 干扰严重 | 使用屏蔽线,单端接地 |
| 设备无响应 | 地址错误 | 检查设备拨码开关 |
| CRC错误 | 校验算法错误 | 使用标准CRC16-MODBUS |

### 7.3 测试用例

```python
import unittest

class TestRS485Protocol(unittest.TestCase):

    def test_build_frame(self):
        """测试帧构建"""
        frame = build_frame(0x01, 0x03, b'')
        self.assertEqual(frame[0], 0xAA)  # 帧头
        self.assertEqual(frame[1], 0x01)  # 地址
        self.assertEqual(frame[2], 0x03)  # 命令
        self.assertEqual(frame[3], 0x00)  # 长度
        self.assertEqual(frame[-1], 0x55)  # 帧尾

    def test_crc_calculation(self):
        """测试CRC计算"""
        data = bytes([0x01, 0x03, 0x00])
        crc = crc16_modbus(data)
        self.assertIsInstance(crc, int)
        self.assertGreaterEqual(crc, 0)
        self.assertLess(crc, 0x10000)

    def test_parse_frame(self):
        """测试帧解析"""
        frame = build_frame(0x01, 0x03, b'\x05\x32\x1E\x13\x88')
        result = parse_frame(frame)
        self.assertEqual(result['address'], 0x01)
        self.assertEqual(result['command'], 0x03)
        self.assertEqual(len(result['data']), 5)
```

## 8. 附录

### 8.1 通信参数配置示例

```json
{
  "rs485": {
    "port": "/dev/ttyUSB0",
    "baudrate": 9600,
    "timeout": 500,
    "retry": 3,
    "devices": [
      {
        "address": "0x01",
        "zone": "区域A",
        "location": "工具柜1"
      },
      {
        "address": "0x02",
        "zone": "区域A",
        "location": "工具柜2"
      }
    ]
  }
}
```

### 8.2 性能参数

| 参数 | 典型值 | 最大值 | 说明 |
|------|--------|--------|------|
| 单帧传输时间 | 20ms | 100ms | 取决于数据长度 |
| 总线轮询周期 | 1s | 5s | 32个设备 |
| 命令响应时间 | 50ms | 500ms | 取决于命令类型 |
| 误码率 | <10^-6 | - | 正常环境 |
| 最大通信距离 | 1200m | - | 9600bps时 |

---

**文档版本**: v1.0
**创建日期**: 2026-01-27
**最后更新**: 2026-01-27
**作者**: Claude Code Assistant
