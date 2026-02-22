#!/usr/bin/env python3
"""
深度诊断工具

当A/B线确认正确但仍无响应时使用
"""

import serial
import time
from datetime import datetime

def calculate_crc_big_endian(data: bytes) -> int:
    """计算CRC16-MODBUS（大端序）"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc

def deep_diagnosis():
    """深度诊断"""

    print("\n" + "=" * 70)
    print("深度诊断工具 - 确认接线正确但仍无响应")
    print("=" * 70)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # 查找USB串口
    import serial.tools.list_ports
    ports = serial.tools.list_ports.comports()

    serial_port = None
    for port in ports:
        if 'usb' in port.device.lower() or 'serial' in port.device.lower():
            serial_port = port.device
            break

    if not serial_port and ports:
        serial_port = ports[0].device

    if not serial_port:
        print("\n❌ 未找到串口设备")
        return

    print(f"\n使用串口: {serial_port}")

    # 方案1: 尝试所有常见波特率
    print("\n" + "=" * 70)
    print("方案1: 扫描所有常见波特率")
    print("=" * 70)

    baudrates = [1200, 2400, 4800, 9600, 14400, 19200, 28800, 38400, 57600, 115200, 230400]

    for baudrate in baudrates:
        print(f"\n测试波特率: {baudrate}")

        try:
            ser = serial.Serial(
                port=serial_port,
                baudrate=baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1
            )

            # 测试地址0x02和0xF8
            for addr in [0x02, 0xF8]:
                frame = bytearray()
                frame.append(addr)
                frame.append(0x03)
                frame.extend((0).to_bytes(2, 'big'))
                frame.extend((1).to_bytes(2, 'big'))

                crc = calculate_crc_big_endian(bytes(frame))
                frame.extend(crc.to_bytes(2, 'big'))

                ser.reset_input_buffer()
                ser.write(frame)
                time.sleep(0.3)
                response = ser.read(1024)

                if len(response) > 0:
                    hex_resp = ' '.join(f'{b:02X}' for b in response)
                    print(f"  ✅ 波特率{baudrate}, 地址0x{addr:02X}: 有响应!")
                    print(f"     数据: {hex_resp}")
                    ser.close()
                    return

            ser.close()

        except Exception as e:
            print(f"  ❌ 波特率{baudrate}失败: {e}")

    print("\n❌ 所有波特率均无响应")

    # 方案2: 尝试不同的数据位/校验位/停止位组合
    print("\n" + "=" * 70)
    print("方案2: 测试不同串口参数组合")
    print("=" * 70)

    configs = [
        {'name': '8N1 (标准)', 'bytesize': 8, 'parity': serial.PARITY_NONE, 'stopbits': 1},
        {'name': '8E1 (偶校验)', 'bytesize': 8, 'parity': serial.PARITY_EVEN, 'stopbits': 1},
        {'name': '8O1 (奇校验)', 'bytesize': 8, 'parity': serial.PARITY_ODD, 'stopbits': 1},
        {'name': '7E1', 'bytesize': 7, 'parity': serial.PARITY_EVEN, 'stopbits': 1},
    ]

    for config in configs:
        print(f"\n测试配置: {config['name']}")

        try:
            ser = serial.Serial(
                port=serial_port,
                baudrate=9600,
                bytesize=config['bytesize'],
                parity=config['parity'],
                stopbits=config['stopbits'],
                timeout=1
            )

            frame = bytearray()
            frame.append(0x02)
            frame.append(0x03)
            frame.extend((0).to_bytes(2, 'big'))
            frame.extend((1).to_bytes(2, 'big'))

            crc = calculate_crc_big_endian(bytes(frame))
            frame.extend(crc.to_bytes(2, 'big'))

            ser.reset_input_buffer()
            ser.write(frame)
            time.sleep(0.5)
            response = ser.read(1024)

            if len(response) > 0:
                hex_resp = ' '.join(f'{b:02X}' for b in response)
                print(f"  ✅ 配置{config['name']}: 有响应!")
                print(f"     数据: {hex_resp}")
                ser.close()
                return

            ser.close()

        except Exception as e:
            print(f"  ❌ 配置{config['name']}失败: {e}")

    print("\n❌ 所有串口参数组合均无响应")

    # 方案3: 原始数据嗅探
    print("\n" + "=" * 70)
    print("方案3: 原始数据嗅探 (检测是否有任何信号)")
    print("=" * 70)

    print("\n请将NFC卡放在读卡器上，然后按回车...")
    input()

    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=5
        )

        print("嗅探5秒，检测是否有任何数据...")

        # 读取所有可用数据
        all_data = bytearray()
        start_time = time.time()

        while time.time() - start_time < 5:
            data = ser.read(1024)
            if len(data) > 0:
                all_data.extend(data)
                print(f"  收到数据: {data.hex().upper()} ({len(data)}字节)")

        ser.close()

        if len(all_data) > 0:
            print(f"\n✅ 检测到 {len(all_data)} 字节数据!")
            print(f"完整数据: {all_data.hex().upper()}")

            # 尝试解析
            print("\n尝试解析...")
            if len(all_data) >= 4:
                print(f"  可能的从站地址: 0x{all_data[0]:02X}")
                print(f"  可能的功能码: 0x{all_data[1]:02X}")

                if all_data[1] & 0x80:
                    print(f"  异常码: 0x{all_data[2]:02X}")
                else:
                    print(f"  字节数: {all_data[2]}")
        else:
            print("\n❌ 5秒内未检测到任何数据")

    except Exception as e:
        print(f"❌ 嗅探失败: {e}")

    # 总结
    print("\n" + "=" * 70)
    print("诊断总结")
    print("=" * 70)

    print("""
既然接线确认正确但仍无响应，可能的原因:

1️⃣  读卡器型号/协议不匹配
   - 可能不支持Modbus RTU
   - 可能使用其他协议(ASCII, TCP等)
   - 建议确认读卡器型号和官方文档

2️⃣  设备地址未知
   - 实际地址可能不是0x02或0xF8
   - 建议查看读卡器拨码开关或配置软件

3️⃣  USB-RS485转换器问题
   - 转换器可能故障
   - 尝试使用另一个转换器测试

4️⃣  读卡器硬件故障
   - LED亮但通信模块故障
   - 建议联系供应商

建议的下一步:
1. 确认读卡器型号和官方文档
2. 检查读卡器是否有拨码开关设置地址
3. 尝试使用厂商提供的配置软件
4. 联系供应商技术支持
    """)

    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        deep_diagnosis()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
