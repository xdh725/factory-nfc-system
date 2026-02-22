#!/usr/bin/env python3
"""
完全模仿modbusdemo的测试工具

关键差异:
1. 更长的超时时间
2. 命令之间的延迟
3. 可能的初始化序列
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

def modbusdemo_clone():
    """完全模仿modbusdemo行为"""

    print("\n" + "=" * 70)
    print("ModbusDemo克隆工具")
    print("使用与modbusdemo完全相同的参数和行为")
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

    print(f"\n配置参数:")
    print(f"  串口: {serial_port}")
    print(f"  波特率: 9600")
    print(f"  从站地址: 2 (0x02)")
    print(f"  超时时间: 1000ms (modbusdemo默认)")
    print(f"  数据位: 8")
    print(f"  停止位: 1")
    print(f"  校验: None")

    # 打开串口
    print("\n正在打开串口...")
    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1.0  # 1秒超时，和modbusdemo一样
        )
        print(f"✅ 串口已打开")

        # 清空缓冲区
        ser.reset_input_buffer()
        ser.reset_output_buffer()

        # 重要: 等待一段时间，让串口稳定
        time.sleep(0.5)

    except Exception as e:
        print(f"❌ 打开串口失败: {e}")
        return

    print("\n" + "=" * 70)
    print("测试读取寄存器0x0040，长度8 (Mifare块4)")
    print("=" * 70)

    # 构建Modbus帧 (和modbusdemo完全一样)
    print("\n步骤1: 构建Modbus RTU帧")
    frame = bytearray()
    frame.append(0x02)           # 从站地址
    frame.append(0x03)           # 功能码 (读保持寄存器)
    frame.extend((0x0040).to_bytes(2, 'big'))  # 寄存器地址0x0040
    frame.extend((8).to_bytes(2, 'big'))       # 读取8个寄存器

    # CRC大端序
    crc = calculate_crc_big_endian(bytes(frame))
    frame.extend(crc.to_bytes(2, 'big'))

    hex_str = ' '.join(f'{b:02X}' for b in frame)
    print(f"  帧内容: {hex_str}")
    print(f"  帧长度: {len(frame)}字节")

    # 步骤2: 发送前清空缓冲区
    print("\n步骤2: 清空接收缓冲区")
    ser.reset_input_buffer()

    # 步骤3: 发送帧
    print("\n步骤3: 发送帧")
    try:
        bytes_written = ser.write(frame)
        print(f"  ✅ 已发送 {bytes_written} 字节")

        # 重要: 发送后等待一小段时间
        time.sleep(0.1)

    except Exception as e:
        print(f"  ❌ 发送失败: {e}")
        ser.close()
        return

    # 步骤4: 等待并读取响应
    print("\n步骤4: 等待响应 (超时1秒)")

    response = bytearray()
    start_time = time.time()
    timeout = 1.0

    while time.time() - start_time < timeout:
        data = ser.read(1)
        if len(data) > 0:
            response.extend(data)
            # 收到第一个字节后，继续读取一小段时间
            start_time = time.time()

    elapsed = time.time() - start_time

    if len(response) > 0:
        hex_resp = ' '.join(f'{b:02X}' for b in response)
        print(f"  ✅ 收到响应!")
        print(f"  响应时间: {elapsed*1000:.1f}ms")
        print(f"  响应长度: {len(response)}字节")
        print(f"  响应数据: {hex_resp}")

        # 解析响应
        print("\n步骤5: 解析响应")

        if len(response) >= 4:
            resp_slave = response[0]
            resp_func = response[1]

            print(f"  从站地址: 0x{resp_slave:02X} ({resp_slave})")
            print(f"  功能码: 0x{resp_func:02X}", end='')

            if resp_func == 0x03:
                print(" (读保持寄存器)")
            elif resp_func == 0x83:
                print(" (异常响应)")

                if len(response) >= 3:
                    exc_code = response[2]
                    exc_msgs = {
                        0x01: "非法功能码",
                        0x02: "非法数据地址",
                        0x03: "非法数据值",
                        0x04: "从站故障"
                    }
                    msg = exc_msgs.get(exc_code, f"未知异常(0x{exc_code:02X})")
                    print(f"  异常码: 0x{exc_code:02X} - {msg}")
            else:
                print(" (未知)")

            if resp_func == 0x03 and len(response) >= 3:
                byte_count = response[2]
                print(f"  字节数: {byte_count}")

                if len(response) >= 3 + byte_count:
                    data_part = response[3:3+byte_count]
                    print(f"  数据部分: {data_part.hex().upper()}")

                    # 解析为16位寄存器值
                    print(f"\n  寄存器值 (大端序):")
                    for i in range(0, min(len(data_part), byte_count), 2):
                        if i+1 < len(data_part):
                            reg_addr = 0x0040 + i//2
                            val = int.from_bytes(data_part[i:i+2], 'big')
                            print(f"    寄存器[0x{reg_addr:04X}]: {val} (0x{val:04X})")

                    # 尝试解析为ASCII
                    try:
                        ascii_str = data_part.decode('ascii', errors='ignore')
                        if ascii_str.isprintable():
                            print(f"\n  ASCII表示: {ascii_str}")
                    except:
                        pass

        print("\n✅✅✅ 测试成功! Modbus通信正常!")

    else:
        print(f"  ❌ 无响应 (超时{timeout}秒)")
        print("\n可能的原因:")
        print("  1. 设备地址不正确")
        print("  2. 寄存器地址不存在")
        print("  3. 需要先放置NFC卡")
        print("  4. 需要发送初始化命令")

    ser.close()

    # 额外测试: 尝试读取UID
    print("\n" + "=" * 70)
    print("额外测试: 读取NFC UID (寄存器0xB000)")
    print("=" * 70)

    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1.0
        )

        ser.reset_input_buffer()
        time.sleep(0.5)

        frame = bytearray()
        frame.append(0x02)
        frame.append(0x03)
        frame.extend((0xB000).to_bytes(2, 'big'))
        frame.extend((6).to_bytes(2, 'big'))

        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        hex_str = ' '.join(f'{b:02X}' for b in frame)
        print(f"\n发送: {hex_str}")

        ser.write(frame)
        time.sleep(0.1)

        response = ser.read(1024)

        if len(response) > 0:
            hex_resp = ' '.join(f'{b:02X}' for b in response)
            print(f"接收: {hex_resp} ({len(response)}字节)")

            if len(response) >= 4 and response[1] == 0x03:
                byte_count = response[2]
                data = response[3:3+byte_count]

                if len(data) >= 2:
                    uid_len = data[0]
                    print(f"\n🎯 NFC UID解析:")
                    print(f"  UID长度: {uid_len}字节")

                    if uid_len > 0 and uid_len <= len(data) - 1:
                        uid = data[1:1+uid_len]
                        print(f"  🎯 UID: {uid.hex().upper()}")
                        print(f"\n✅ 成功读取NFC卡!")
                    else:
                        print(f"  📝 可能无卡在读取区域")
        else:
            print(f"❌ 无响应")

        ser.close()

    except Exception as e:
        print(f"❌ 错误: {e}")

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        modbusdemo_clone()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
