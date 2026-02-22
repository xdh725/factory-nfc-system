#!/usr/bin/env python3
"""
测试所有Modbus功能码
"""

import socket
import time

def calculate_crc(data: bytes) -> int:
    """计算CRC16-MODBUS"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc

def test_function_codes():
    """测试所有Modbus功能码"""

    # 连接
    print("📡 连接到 192.168.0.253:1030...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    sock.connect(('192.168.0.253', 1030))
    print("✅ 连接成功\n")

    slave_addr = 0x01

    # 测试不同的功能码
    test_cases = [
        # (功能码, 描述, 数据构建函数)
        (0x01, "读线圈状态", lambda: bytes([0x00, 0x00, 0x00, 0x01])),
        (0x02, "读离散输入", lambda: bytes([0x00, 0x00, 0x00, 0x01])),
        (0x03, "读保持寄存器", lambda: bytes([0x00, 0x00, 0x00, 0x01])),
        (0x04, "读输入寄存器", lambda: bytes([0x00, 0x00, 0x00, 0x01])),
        (0x05, "写单个线圈", lambda: bytes([0x00, 0x00, 0xFF, 0x00])),
        (0x06, "写单个寄存器", lambda: bytes([0x00, 0x00, 0x00, 0x01])),
        (0x0F, "写多个线圈", lambda: bytes([0x00, 0x00, 0x00, 0x01, 0x01, 0x01])),
        (0x10, "写多个寄存器", lambda: bytes([0x00, 0x00, 0x00, 0x01, 0x02, 0x00, 0x01])),
    ]

    print("=" * 70)
    print(f"测试从站地址 0x{slave_addr:02X} 的所有功能码")
    print("=" * 70 + "\n")

    for func_code, desc, data_builder in test_cases:
        print(f"功能码 0x{func_code:02X}: {desc}")

        # 构建帧
        frame = bytearray()
        frame.append(slave_addr)
        frame.append(func_code)
        data = data_builder()
        frame.extend(data)

        # 计算CRC
        crc = calculate_crc(bytes(frame))
        frame.extend(crc.to_bytes(2, 'little'))

        # 发送
        print(f"  发送: {frame.hex().upper()}")
        sock.sendall(bytes(frame))

        # 接收
        try:
            response = sock.recv(1024)
            print(f"  接收: {response.hex().upper()} ({len(response)}字节)")

            if len(response) >= 4:
                resp_slave = response[0]
                resp_func = response[1]

                print(f"    从站: 0x{resp_slave:02X}")
                print(f"    功能码: 0x{resp_func:02X}")

                if resp_func & 0x80:
                    exc_code = response[2]
                    exc_msgs = {
                        0x01: "非法功能码",
                        0x02: "非法数据地址",
                        0x03: "非法数据值",
                        0x04: "从站故障"
                    }
                    msg = exc_msgs.get(exc_code, f"未知异常(0x{exc_code:02X})")
                    print(f"    ⚠️ 异常: {msg}")
                elif resp_func == func_code:
                    print(f"    ✅ 成功响应!")
                    byte_count = response[2] if len(response) > 2 else 0
                    if byte_count > 0:
                        data = response[3:3+byte_count]
                        print(f"    数据: {data.hex().upper()}")

        except socket.timeout:
            print(f"  ❌ 超时无响应")

        print()
        time.sleep(0.3)

    sock.close()
    print("=" * 70)
    print("✅ 测试完成")
    print("=" * 70)

if __name__ == "__main__":
    test_function_codes()
