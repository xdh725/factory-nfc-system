#!/usr/bin/env python3
"""
使用正确的协议参数测试NFC读卡器

关键修正：
1. 设备地址：0xF8（默认广播地址）
2. CRC校验：大端序（高位在前）
3. UID寄存器：0xB000
"""

import socket
import time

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

def test_correct_protocol():
    """测试正确的协议"""

    # 连接
    print("📡 连接到 192.168.0.253:1030...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    sock.connect(('192.168.0.253', 1030))
    print("✅ 连接成功\n")

    # 测试命令
    test_commands = [
        # (设备地址, 功能码, 寄存器地址, 数量, 描述)
        (0xF8, 0x03, 0xB000, 6, "读取UID (地址0xB000, 6个寄存器)"),
        (0xF8, 0x03, 0x0000, 1, "测试读地址0"),
        (0xF8, 0x03, 0x0040, 8, "读Mifare块4 (地址0x0040, 8个寄存器)"),
        (0x01, 0x03, 0xB000, 6, "用地址0x01读取UID"),
    ]

    print("=" * 70)
    print("测试正确的Modbus协议（CRC大端序）")
    print("=" * 70 + "\n")

    for slave_addr, func_code, reg_addr, count, desc in test_commands:
        print(f"测试: {desc}")
        print(f"  设备地址: 0x{slave_addr:02X}")
        print(f"  功能码: 0x{func_code:02X}")
        print(f"  寄存器: 0x{reg_addr:04X}")
        print(f"  数量: {count}")

        # 构建Modbus帧
        frame = bytearray()
        frame.append(slave_addr)
        frame.append(func_code)
        frame.extend(reg_addr.to_bytes(2, 'big'))  # 大端序
        frame.extend(count.to_bytes(2, 'big'))     # 大端序

        # 计算CRC（大端序）
        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))  # ✅ 大端序（之前用'little'是错的）

        # 发送
        hex_str = ' '.join(f'{b:02X}' for b in frame)
        print(f"  发送: {hex_str}")

        sock.sendall(bytes(frame))

        # 接收
        try:
            response = sock.recv(1024)
            hex_resp = ' '.join(f'{b:02X}' for b in response)
            print(f"  接收: {hex_resp} ({len(response)}字节)")

            # 解析
            if len(response) >= 5:
                resp_slave = response[0]
                resp_func = response[1]

                print(f"  解析:")
                print(f"    从站: 0x{resp_slave:02X}")
                print(f"    功能码: 0x{resp_func:02X}")

                if resp_func & 0x80:
                    # 异常响应
                    exc_code = response[2]
                    exc_msgs = {
                        0x01: "非法功能码",
                        0x02: "非法数据地址",
                        0x03: "非法数据值",
                        0x04: "从站故障"
                    }
                    msg = exc_msgs.get(exc_code, f"未知异常(0x{exc_code:02X})")
                    print(f"    ⚠️ 异常: {msg}")
                else:
                    # 正常响应
                    if resp_func == 0x03:
                        byte_count = response[2]
                        data = response[3:3+byte_count]

                        print(f"    ✅ 成功!")
                        print(f"    字节数: {byte_count}")
                        print(f"    数据: {data.hex().upper()}")

                        # 解析为寄存器值
                        if reg_addr == 0xB000:
                            # UID特殊解析
                            if len(data) >= 2:
                                uid_len = data[0]  # 第一个字节是UID长度
                                uid_bytes = data[1:1+uid_len]
                                print(f"    🎯 UID长度: {uid_len}")
                                print(f"    🎯 UID: {uid_bytes.hex().upper()}")
                        else:
                            # 普通寄存器解析
                            registers = []
                            for i in range(0, len(data), 2):
                                val = int.from_bytes(data[i:i+2], 'big')
                                registers.append(val)

                            if registers:
                                print(f"    寄存器值:")
                                for i, val in enumerate(registers):
                                    print(f"      [{reg_addr + i}]: {val} (0x{val:04X})")

        except socket.timeout:
            print(f"  ❌ 超时无响应")

        print()
        time.sleep(0.5)

    sock.close()
    print("=" * 70)
    print("✅ 测试完成")
    print("=" * 70)

if __name__ == "__main__":
    test_correct_protocol()
