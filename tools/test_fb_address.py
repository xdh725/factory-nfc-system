#!/usr/bin/env python3
"""
测试从站地址0xFB的通信
"""

import socket
import time

def test_slave_fb():
    """测试从站地址0xFB"""

    # 连接
    print("📡 连接到 192.168.0.253:1030...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    sock.connect(('192.168.0.253', 1030))
    print("✅ 连接成功\n")

    # 用户的命令: FB 03 00 40 00 08 51 B1
    test_commands = [
        # (从站地址, 功能码, 起始地址, 数量, 描述)
        (0xFB, 0x03, 0x0040, 8, "用户提供的命令: FB 03 00 40 00 08"),
        (0xFB, 0x03, 0x0000, 1, "测试读地址0: FB 03 00 00 00 01"),
        (0xFB, 0x03, 0x0001, 1, "测试读地址1: FB 03 00 01 00 01"),
        (0x01, 0x03, 0x0000, 1, "对比测试地址1: 01 03 00 00 00 01"),
    ]

    for slave_addr, func_code, start_addr, count, desc in test_commands:
        print(f"\n{'='*70}")
        print(f"测试: {desc}")
        print(f"{'='*70}")

        # 构建Modbus帧
        frame = bytearray()
        frame.append(slave_addr)
        frame.append(func_code)
        frame.extend(start_addr.to_bytes(2, 'big'))
        frame.extend(count.to_bytes(2, 'big'))

        # 计算CRC
        crc = calculate_crc(bytes(frame))
        frame.extend(crc.to_bytes(2, 'little'))

        # 发送
        print(f"发送: {frame.hex().upper()}")
        sock.sendall(bytes(frame))

        # 接收
        try:
            response = sock.recv(1024)
            print(f"接收: {response.hex().upper()} ({len(response)}字节)")

            # 解析
            if len(response) >= 4:
                resp_slave = response[0]
                resp_func = response[1]

                print(f"  从站: 0x{resp_slave:02X}")
                print(f"  功能码: 0x{resp_func:02X}")

                if resp_func & 0x80:
                    exc_code = response[2]
                    exc_msgs = {
                        0x01: "非法功能码",
                        0x02: "非法数据地址",
                        0x03: "非法数据值",
                        0x04: "从站故障"
                    }
                    msg = exc_msgs.get(exc_code, f"未知异常(0x{exc_code:02X})")
                    print(f"  ⚠️ 异常: {msg}")
                else:
                    byte_count = response[2]
                    data = response[3:3+byte_count]
                    print(f"  字节数: {byte_count}")
                    print(f"  数据: {data.hex().upper()}")

                    if func_code in [0x03, 0x04]:
                        for i in range(0, len(data), 2):
                            val = int.from_bytes(data[i:i+2], 'big')
                            print(f"  寄存器[{i//2}]: {val} (0x{val:04X})")

        except socket.timeout:
            print("  ❌ 超时无响应")

        time.sleep(0.5)

    sock.close()
    print("\n✅ 测试完成")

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

if __name__ == "__main__":
    test_slave_fb()
