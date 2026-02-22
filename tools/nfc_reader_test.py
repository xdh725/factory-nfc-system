#!/usr/bin/env python3
"""
NFC读卡器专用测试工具

基于MODBUS设备规范(v1.5)测试
- 默认设备地址: 0xF8
- 波特率: 115200
- UID寄存器: 0xB000
"""

import serial
import time
from datetime import datetime

def calculate_crc_big_endian(data: bytes) -> int:
    """计算CRC16-MODBUS（大端序，高位在前）"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc

def test_with_correct_params():
    """使用正确的参数测试"""

    print("\n" + "=" * 70)
    print("NFC读卡器专用测试工具")
    print("基于MODBUS设备规范(v1.5)")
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

    # 重要：文档说明默认波特率是115200！
    baudrate = 115200
    print(f"波特率: {baudrate} (文档默认值)")

    # 打开串口
    print("\n正在打开串口...")
    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=3
        )
        print(f"✅ 串口已打开")

        # 清空缓冲区
        ser.reset_input_buffer()
        ser.reset_output_buffer()

    except Exception as e:
        print(f"❌ 打开串口失败: {e}")
        print("\n如果失败，请尝试:")
        print("1. 检查USB转RS485是否连接")
        print("2. 确认读卡器电源已开启")
        print("3. 尝试其他波特率: 9600")
        return

    print("\n" + "=" * 70)
    print("测试NFC读卡器通信")
    print("=" * 70)

    # 测试命令列表（基于文档）
    test_commands = [
        {
            'name': '读取NFC UID (地址0xB000)',
            'slave_addr': 0xF8,  # 文档说明的默认地址
            'func_code': 0x03,
            'reg_addr': 0xB000,
            'count': 6,
            'desc': '读取NFC卡片UID（6个寄存器）'
        },
        {
            'name': '读取设备配置 (地址0xD000)',
            'slave_addr': 0xF8,
            'func_code': 0x03,
            'reg_addr': 0xD000,
            'count': 2,
            'desc': '读取设备地址和波特率配置'
        },
        {
            'name': '读取Mifare块4 (地址0x0040)',
            'slave_addr': 0xF8,
            'func_code': 0x03,
            'reg_addr': 0x0040,
            'count': 8,
            'desc': '读取Mifare卡块4（16字节）'
        },
    ]

    for i, test in enumerate(test_commands, 1):
        print(f"\n测试 {i}: {test['name']}")
        print(f"说明: {test['desc']}")
        print("-" * 60)

        # 构建Modbus帧
        frame = bytearray()
        frame.append(test['slave_addr'])
        frame.append(test['func_code'])
        frame.extend(test['reg_addr'].to_bytes(2, 'big'))
        frame.extend(test['count'].to_bytes(2, 'big'))

        # CRC大端序
        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        hex_str = ' '.join(f'{b:02X}' for b in frame)
        print(f"发送: {hex_str}")

        try:
            ser.reset_input_buffer()
            ser.write(frame)

            print("等待响应...")
            response = ser.read(1024)

            if len(response) > 0:
                hex_resp = ' '.join(f'{b:02X}' for b in response)
                print(f"接收: {hex_resp} ({len(response)}字节)")

                # 解析
                if len(response) >= 4:
                    resp_slave = response[0]
                    resp_func = response[1]

                    print(f"\n解析:")
                    print(f"  从站: 0x{resp_slave:02X}")
                    print(f"  功能码: 0x{resp_func:02X}")

                    if resp_func & 0x80:
                        # 异常响应
                        exc_code = response[2]
                        exc_msgs = {
                            0x01: "非法功能码",
                            0x02: "非法数据地址",
                            0x03: "非法数据值",
                            0x04: "从站设备故障"
                        }
                        msg = exc_msgs.get(exc_code, f"未知异常(0x{exc_code:02X})")
                        print(f"  ⚠️  异常: {msg}")

                    elif resp_func == 0x03:
                        # 正常响应
                        byte_count = response[2]
                        data = response[3:3+byte_count]

                        print(f"  ✅ 正常响应!")
                        print(f"  字节数: {byte_count}")
                        print(f"  数据: {data.hex().upper()}")

                        # 特殊处理UID
                        if test['reg_addr'] == 0xB000:
                            print(f"\n  🎯 NFC UID解析:")
                            if len(data) >= 2:
                                uid_len = data[0]  # 第一个字节是UID长度
                                print(f"     UID长度: {uid_len} 字节")

                                if uid_len > 0 and uid_len <= len(data) - 1:
                                    uid = data[1:1+uid_len]
                                    print(f"     🎯 UID: {uid.hex().upper()}")
                                else:
                                    print(f"     📝 可能无卡在读取区域")

                        # 显示寄存器值
                        elif test['reg_addr'] == 0xD000:
                            print(f"\n  ⚙️  设备配置:")
                            if len(data) >= 4:
                                device_addr = int.from_bytes(data[0:2], 'big')
                                baudrate_val = int.from_bytes(data[2:4], 'big')
                                print(f"     设备地址: {device_addr}")
                                print(f"     波特率值: {baudrate_val}")

                                baudrate_map = {
                                    0x0000: "115200",
                                    0x0001: "9600",
                                    0x0002: "19200",
                                    0x0003: "38400",
                                    0x0004: "57600"
                                }
                                baudrate_str = baudrate_map.get(baudrate_val, f"未知({baudrate_val})")
                                print(f"     波特率: {baudrate_str}")

                        # 显示Mifare数据
                        elif test['reg_addr'] == 0x0040:
                            print(f"\n  📟 Mifare块4数据:")
                            print(f"     {data.hex().upper()}")
                            print(f"     ({len(data)}字节)")

                    else:
                        print(f"  ⚠️  未知功能码: 0x{resp_func:02X}")
            else:
                print(f"❌ 无响应（超时）")

        except Exception as e:
            print(f"❌ 错误: {e}")

        time.sleep(1)

    ser.close()

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)
    print("\n💡 提示:")
    print("1. 如果还是无响应，请尝试交换A/B线")
    print("2. 如果有响应但显示异常，可能需要先设置密钥")
    print("3. 读取UID时，请确保卡片在读卡区域")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        test_with_correct_params()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()