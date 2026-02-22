#!/usr/bin/env python3
"""
测试从站地址0x01的所有可能寄存器地址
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

def test_all_addresses():
    """测试所有可能的寄存器地址"""

    # 连接
    print("📡 连接到 192.168.0.253:1030...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    sock.connect(('192.168.0.253', 1030))
    print("✅ 连接成功\n")

    slave_addr = 0x01
    func_code = 0x03

    print("=" * 70)
    print(f"扫描从站地址 0x{slave_addr:02X} 的所有寄存器地址")
    print("=" * 70)

    valid_addrs = []
    error_02_addrs = []  # 地址异常（设备存在但地址无效）
    error_ff_addrs = []  # 0xFF异常
    timeout_addrs = []

    # 扫描范围 0-255
    for addr in range(0, 256):
        # 构建帧
        frame = bytearray()
        frame.append(slave_addr)
        frame.append(func_code)
        frame.extend(addr.to_bytes(2, 'big'))
        frame.extend((1).to_bytes(2, 'big'))  # 读1个寄存器

        crc = calculate_crc(bytes(frame))
        frame.extend(crc.to_bytes(2, 'little'))

        # 发送
        sock.sendall(bytes(frame))

        # 接收
        try:
            response = sock.recv(1024)

            if len(response) >= 4:
                resp_slave = response[0]
                resp_func = response[1]

                if resp_func & 0x80:
                    # 异常响应
                    exc_code = response[2]

                    if exc_code == 0x02:
                        error_02_addrs.append(addr)
                        print(f"地址 0x{addr:04X}: 异常0x02 (非法地址)")
                    elif exc_code == 0xFF:
                        error_ff_addrs.append(addr)
                        print(f"地址 0x{addr:04X}: 异常0xFF (自定义异常)")
                    else:
                        print(f"地址 0x{addr:04X}: 异常0x{exc_code:02X}")

                    # 如果连续5个地址异常，可能超出范围
                    if exc_code == 0x02 and len(error_02_addrs) >= 5:
                        print(f"\n连续5个地址异常，停止扫描")
                        break

                else:
                    # 正常响应
                    byte_count = response[2]
                    data = response[3:3+byte_count]
                    val = int.from_bytes(data, 'big')

                    valid_addrs.append({
                        'address': addr,
                        'value': val,
                        'raw': data.hex().upper()
                    })

                    print(f"地址 0x{addr:04X}: ✅ 值={val:6d} (0x{data.hex().upper()})")

        except socket.timeout:
            timeout_addrs.append(addr)
            print(f"地址 0x{addr:04X}: ⏱️ 超时")

        # 每个地址之间短暂延迟
        time.sleep(0.02)

        # 每16个地址换行显示
        if (addr + 1) % 16 == 0:
            print()

    sock.close()

    # 总结
    print("\n" + "=" * 70)
    print("📊 扫描总结")
    print("=" * 70)
    print(f"✅ 有效寄存器: {len(valid_addrs)} 个")
    print(f"⚠️  地址异常(0x02): {len(error_02_addrs)} 个")
    print(f"⚠️  自定义异常(0xFF): {len(error_ff_addrs)} 个")
    print(f"⏱️  超时: {len(timeout_addrs)} 个")

    if valid_addrs:
        print(f"\n🎯 有效寄存器列表:")
        for reg in valid_addrs[:20]:
            print(f"   地址 0x{reg['address']:04X}: 值={reg['value']:6d} (0x{reg['raw']})")
        if len(valid_addrs) > 20:
            print(f"   ... 还有 {len(valid_addrs) - 20} 个")

if __name__ == "__main__":
    test_all_addresses()
