#!/usr/bin/env python3
"""
USB转RS485直接测试NFC读写器

通过USB串口直接与NFC读写器通信，绕过边缘网关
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

def find_serial_port():
    """查找可用的串口"""
    import serial.tools.list_ports
    ports = serial.tools.list_ports.comports()

    print("\n可用的串口列表:")
    print("-" * 60)

    available = []
    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device}")
        print(f"   描述: {port.description}")
        print(f"   硬件ID: {port.hwid}")
        available.append(port.device)

    print("-" * 60)

    return available

def test_nfc_reader():
    """测试NFC读写器"""

    print("\n" + "=" * 70)
    print("USB RS485 NFC读写器测试工具")
    print("=" * 70)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"设备地址: 0x02")
    print(f"波特率: 9600")
    print("=" * 70)

    # 查找串口
    available_ports = find_serial_port()

    if not available_ports:
        print("\n❌ 未找到可用的串口设备!")
        print("\n请检查:")
        print("  1. USB转RS485是否已连接")
        print("  2. 驱动是否已安装")
        return

    # 选择串口 - 优先选择USB串口
    print("\n自动选择USB串口设备...")
    serial_port = None

    # 优先查找包含"usb"或"USB"的端口
    for port in available_ports:
        if 'usb' in port.lower() or 'serial' in port.lower():
            serial_port = port
            print(f"✅ 找到USB串口: {serial_port}")
            break

    # 如果没找到，使用第一个
    if not serial_port:
        serial_port = available_ports[0]
        print(f"⚠️  未找到USB串口，使用: {serial_port}")

    # 连接串口
    print(f"\n1️⃣  打开串口: {serial_port}")
    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=2
        )
        print(f"   ✅ 串口已打开")
        print(f"   波特率: {ser.baudrate}")
        print(f"   数据位: {ser.bytesize}")
        print(f"   校验位: {ser.parity}")
        print(f"   停止位: {ser.stopbits}")
    except Exception as e:
        print(f"   ❌ 打开串口失败: {e}")
        return

    # 测试通信
    print("\n" + "=" * 70)
    print("2️⃣  测试Modbus通信")
    print("=" * 70 + "\n")

    # 测试1: 读保持寄存器（地址0x0000）
    print("测试1: 读取寄存器0x0000")
    frame = bytearray()
    frame.append(0x02)  # 设备地址
    frame.append(0x03)  # 读保持寄存器
    frame.extend((0).to_bytes(2, 'big'))   # 寄存器地址0
    frame.extend((1).to_bytes(2, 'big'))   # 读1个

    crc = calculate_crc_big_endian(bytes(frame))
    frame.extend(crc.to_bytes(2, 'big'))

    hex_str = ' '.join(f'{b:02X}' for b in frame)
    print(f"  发送: {hex_str}")

    try:
        ser.write(frame)
        time.sleep(0.5)  # 等待响应
        response = ser.read(1024)

        if len(response) > 0:
            hex_resp = ' '.join(f'{b:02X}' for b in response)
            print(f"  接收: {hex_resp} ({len(response)}字节)")

            # 解析
            if len(response) >= 4:
                resp_slave = response[0]
                resp_func = response[1]

                if resp_slave == 0x02:
                    print(f"  ✅ 设备地址匹配 (0x02)")

                    if resp_func == 0x03:
                        byte_count = response[2]
                        data = response[3:3+byte_count]
                        val = int.from_bytes(data, 'big')
                        print(f"  ✅ 正常响应!")
                        print(f"     寄存器值: {val}")
                    elif resp_func == 0x83:
                        exc_code = response[2]
                        print(f"  ⚠️  异常响应: 0x{exc_code:02X}")

                        if exc_code == 0x02:
                            print(f"     原因: 地址非法（可能该寄存器不存在）")
                        else:
                            print(f"     原因: 其他异常")
                else:
                    print(f"  ⚠️  响应地址不匹配 (期望0x02, 收到0x{resp_slave:02X})")
        else:
            print(f"  ❌ 无响应")
    except Exception as e:
        print(f"  ❌ 通信错误: {e}")

    print()

    # 测试2: 尝试读取NFC UID（地址0xB000）
    print("测试2: 尝试读取NFC UID (寄存器0xB000)")
    frame = bytearray()
    frame.append(0x02)
    frame.append(0x03)
    frame.extend((0xB000).to_bytes(2, 'big'))  # UID寄存器
    frame.extend((6).to_bytes(2, 'big'))      # 读6个寄存器

    crc = calculate_crc_big_endian(bytes(frame))
    frame.extend(crc.to_bytes(2, 'big'))

    hex_str = ' '.join(f'{b:02X}' for b in frame)
    print(f"  发送: {hex_str}")

    try:
        ser.write(frame)
        time.sleep(0.5)
        response = ser.read(1024)

        if len(response) > 0:
            hex_resp = ' '.join(f'{b:02X}' for b in response)
            print(f"  接收: {hex_resp} ({len(response)}字节)")

            if len(response) >= 4:
                resp_slave = response[0]
                resp_func = response[1]

                if resp_func == 0x03:
                    byte_count = response[2]
                    data = response[3:3+byte_count]
                    print(f"  ✅ 成功响应!")
                    print(f"  数据长度: {byte_count}字节")
                    print(f"  原始数据: {data.hex().upper()}")

                    # 解析UID
                    if len(data) >= 2:
                        uid_len = data[0]  # 第一个字节是UID长度
                        if uid_len > 0 and uid_len <= len(data) - 1:
                            uid = data[1:1+uid_len]
                            print(f"  🎯 UID长度: {uid_len}")
                            print(f"  🎯 UID: {uid.hex().upper()}")
                        else:
                            print(f"  📝 可能无卡在读取区域")
                elif resp_func == 0x83:
                    exc_code = response[2]
                    print(f"  ⚠️  异常: 0x{exc_code:02X}")
        else:
            print(f"  ❌ 无响应")
    except Exception as e:
        print(f"  ❌ 通信错误: {e}")

    print()

    # 测试3: 循环读取NFC卡（10秒）
    print("测试3: 循环检测NFC卡 (10秒)")
    print("  请在读卡器上放置NFC卡片...\n")

    start_time = time.time()
    card_detected = False

    while time.time() - start_time < 10:
        frame = bytearray()
        frame.append(0x02)
        frame.append(0x03)
        frame.extend((0xB000).to_bytes(2, 'big'))
        frame.extend((6).to_bytes(2, 'big'))

        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        try:
            ser.write(frame)
            time.sleep(0.2)
            response = ser.read(1024)

            if len(response) >= 4:
                resp_func = response[1]

                if resp_func == 0x03:
                    byte_count = response[2]
                    data = response[3:3+byte_count]

                    if len(data) >= 2:
                        uid_len = data[0]
                        if uid_len > 0:
                            uid = data[1:1+uid_len]
                            print(f"  🎯 检测到NFC卡! UID: {uid.hex().upper()}")
                            card_detected = True
                            break

        except Exception as e:
            pass

        # 显示倒计时
        remaining = int(10 - (time.time() - start_time))
        print(f"  等待中... {remaining}秒", end='\r')
        time.sleep(0.8)

    if not card_detected:
        print(f"\n  ⏱️  10秒内未检测到NFC卡")
        print(f"  💡 可能原因:")
        print(f"     - 卡片未放在读取区域")
        print(f"     - 卡片类型不支持")
        print(f"     - 寄存器地址0xB000不正确")

    ser.close()

    print("\n" + "=" * 70)
    print("3️⃣  测试总结")
    print("=" * 70)

    if card_detected:
        print("""
✅ USB RS485通信正常！

结论:
1. 读卡器工作正常
2. 地址配置正确 (0x02)
3. 波特率配置正确 (9600)
4. 可以正常读取NFC卡

下一步:
如果USB连接正常但边缘网关不正常，说明问题在边缘网关配置或连接上。
请检查边缘网关的RS485接线是否正确。
        """)
    else:
        print("""
⚠️  通信测试完成但未检测到卡片

可能情况:
1. 读卡器响应正常，但没有卡片
2. 寄存器地址可能需要调整

建议:
1. 确认卡片放在读取区域
2. 尝试不同的寄存器地址
3. 查阅读卡器手册确认UID寄存器地址
        """)

    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        test_nfc_reader()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
