#!/usr/bin/env python3
"""
增强版USB RS485测试工具

功能：
- 更长的超时时间
- 尝试多种Modbus命令
- 显示原始十六进制数据
- 手动输入模式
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

def enhanced_test():
    """增强版测试"""

    print("\n" + "=" * 70)
    print("增强版USB RS485测试工具")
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

    # 打开串口（使用更长超时）
    print("\n正在打开串口...")
    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=5  # 5秒超时
        )
        print(f"✅ 串口已打开 (超时: {ser.timeout}秒)")

        # 清空缓冲区
        ser.reset_input_buffer()
        ser.reset_output_buffer()

    except Exception as e:
        print(f"❌ 打开串口失败: {e}")
        return

    print("\n" + "=" * 70)
    print("测试多种Modbus命令")
    print("=" * 70)

    # 测试命令列表
    test_commands = [
        {
            'name': '读寄存器0x0000 (地址0x02)',
            'frame': bytes([0x02, 0x03, 0x00, 0x00, 0x00, 0x01])  # CRC稍后计算
        },
        {
            'name': '读寄存器0x0000 (广播地址0x00)',
            'frame': bytes([0x00, 0x03, 0x00, 0x00, 0x00, 0x01])
        },
        {
            'name': '读寄存器0x0000 (地址0x01)',
            'frame': bytes([0x01, 0x03, 0x00, 0x00, 0x00, 0x01])
        },
        {
            'name': '读寄存器0x0000 (地址0xFF)',
            'frame': bytes([0xFF, 0x03, 0x00, 0x00, 0x00, 0x01])
        },
    ]

    for i, test in enumerate(test_commands, 1):
        print(f"\n测试 {i}: {test['name']}")
        print("-" * 60)

        # 计算CRC
        frame = bytearray(test['frame'])
        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        hex_str = ' '.join(f'{b:02X}' for b in frame)
        print(f"发送: {hex_str}")

        try:
            # 清空接收缓冲区
            ser.reset_input_buffer()

            # 发送
            ser.write(frame)
            print("已发送，等待响应...")

            # 读取响应（带详细显示）
            response = ser.read(1024)

            if len(response) > 0:
                hex_resp = ' '.join(f'{b:02X}' for b in response)
                print(f"接收: {hex_resp} ({len(response)}字节)")

                # 尝试解析
                if len(response) >= 4:
                    resp_slave = response[0]
                    resp_func = response[1]

                    print(f"\n解析:")
                    print(f"  从站地址: 0x{resp_slave:02X}")
                    print(f"  功能码: 0x{resp_func:02X}")

                    if resp_func & 0x80:
                        exc_code = response[2]
                        print(f"  异常码: 0x{exc_code:02X}")

                        exc_msgs = {
                            0x01: "非法功能码",
                            0x02: "非法数据地址",
                            0x03: "非法数据值",
                            0x04: "从站故障"
                        }
                        msg = exc_msgs.get(exc_code, f"未知异常")
                        print(f"  说明: {msg}")
                    elif resp_func == 0x03:
                        byte_count = response[2]
                        data = response[3:3+byte_count]
                        print(f"  字节数: {byte_count}")
                        print(f"  数据: {data.hex().upper()}")

                        # 解析寄存器值
                        for j in range(0, len(data), 2):
                            val = int.from_bytes(data[j:j+2], 'big')
                            print(f"  寄存器[{j//2}]: {val} (0x{val:04X})")
                else:
                    print("⚠️  响应太短，无法解析")

            else:
                print("❌ 无响应（超时）")

        except Exception as e:
            print(f"❌ 错误: {e}")

        # 命令之间延迟
        time.sleep(1)

    # 手动测试模式
    print("\n" + "=" * 70)
    print("手动测试模式")
    print("=" * 70)
    print("\n您可以手动输入十六进制命令进行测试")
    print("格式示例: 02 03 00 00 00 01 (不包括CRC)")
    print("输入 'quit' 退出\n")

    while True:
        try:
            cmd_input = input("请输入命令 (hex): ").strip()

            if cmd_input.lower() == 'quit':
                break

            if not cmd_input:
                continue

            # 解析输入
            try:
                data_bytes = bytes.fromhex(cmd_input.replace(' ', ''))
            except ValueError:
                print("❌ 无效的十六进制格式")
                continue

            # 构建完整帧
            frame = bytearray(data_bytes)
            crc = calculate_crc_big_endian(bytes(frame))
            frame.extend(crc.to_bytes(2, 'big'))

            hex_str = ' '.join(f'{b:02X}' for b in frame)
            print(f"发送: {hex_str}")

            # 发送
            ser.reset_input_buffer()
            ser.write(frame)

            # 接收
            response = ser.read(1024)

            if len(response) > 0:
                hex_resp = ' '.join(f'{b:02X}' for b in response)
                print(f"接收: {hex_resp} ({len(response)}字节)")
            else:
                print("❌ 无响应")

            print()

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ 错误: {e}")

    ser.close()
    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        enhanced_test()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
