#!/usr/bin/env python3
"""
扩展Modbus扫描工具 - 针对9600波特率优化

扫描策略：
1. 尝试所有可能的从站地址 (0-255)
2. 测试多个寄存器地址范围
3. 使用不同的超时时间
4. 提供详细的诊断信息
"""

import socket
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

def test_all_slave_addresses():
    """测试所有可能的从站地址"""

    print("\n" + "=" * 70)
    print("全面Modbus设备扫描 - 9600波特率")
    print("=" * 70)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"边缘网关: 192.168.0.253:1030")
    print(f"波特率: 9600 bps")
    print("=" * 70)

    # 连接
    print("\n📡 连接到边缘网关...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)  # 1秒超时
        sock.connect(('192.168.0.253', 1030))
        print("✅ 连接成功\n")
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return

    # 测试所有从站地址 (0-255)
    print("=" * 70)
    print("步骤1: 扫描所有从站地址 (0-255)")
    print("=" * 70 + "\n")

    responsive_addresses = []

    for addr in range(0, 256):
        # 构建Modbus读命令
        frame = bytearray()
        frame.append(addr)
        frame.append(0x03)  # 读保持寄存器
        frame.extend((0).to_bytes(2, 'big'))  # 寄存器地址0
        frame.extend((1).to_bytes(2, 'big'))  # 读1个

        # CRC大端序
        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        # 发送
        try:
            sock.sendall(bytes(frame))
            response = sock.recv(1024)

            if len(response) > 0:
                # 解析响应
                if len(response) >= 4:
                    resp_slave = response[0]
                    resp_func = response[1]

                    if resp_slave == addr:
                        if resp_func & 0x80:
                            # 异常响应
                            exc_code = response[2]
                            print(f"地址 0x{addr:02X} ({addr:3d}): ✅ 响应 - 异常 0x{exc_code:02X}")
                            responsive_addresses.append({
                                'address': addr,
                                'type': 'exception',
                                'code': exc_code
                            })
                        else:
                            # 正常响应
                            byte_count = response[2]
                            data = response[3:3+byte_count]
                            val = int.from_bytes(data, 'big')
                            print(f"地址 0x{addr:02X} ({addr:3d}): ✅ 成功 - 值={val}")
                            responsive_addresses.append({
                                'address': addr,
                                'type': 'success',
                                'value': val
                            })

        except socket.timeout:
            # 无响应，继续下一个
            pass
        except Exception as e:
            pass

        # 每16个地址显示进度
        if (addr + 1) % 16 == 0:
            print(f"  进度: {addr + 1}/256", end='\r')

    print()

    # 总结
    print("\n" + "=" * 70)
    print("步骤2: 扫描结果分析")
    print("=" * 70)

    if responsive_addresses:
        print(f"\n✅ 找到 {len(responsive_addresses)} 个响应的地址:\n")

        for item in responsive_addresses:
            addr = item['address']
            if item['type'] == 'exception':
                exc = item['code']
                if exc == 0x01:
                    desc = "非法功能码"
                elif exc == 0x02:
                    desc = "非法数据地址"
                elif exc == 0x03:
                    desc = "非法数据值"
                elif exc == 0x04:
                    desc = "从站故障"
                elif exc == 0xFF:
                    desc = "自定义异常"
                else:
                    desc = f"未知异常(0x{exc:02X})"

                print(f"  地址 0x{addr:02X}: 异常 - {desc}")
            else:
                val = item['value']
                print(f"  地址 0x{addr:02X}: 正常 - 值={val}")

        # 对每个响应的地址，测试更多寄存器
        print("\n" + "=" * 70)
        print("步骤3: 测试响应地址的寄存器范围")
        print("=" * 70)

        for item in responsive_addresses:
            addr = item['address']
            print(f"\n测试地址 0x{addr:02X}:\n")

            # 测试关键寄存器
            test_registers = [
                (0x0000, "基本寄存器0"),
                (0x0040, "Mifare块4"),
                (0xB000, "NFC UID寄存器"),
                (0xD000, "设备地址配置"),
                (0xD001, "波特率配置"),
            ]

            for reg_addr, desc in test_registers:
                frame = bytearray()
                frame.append(addr)
                frame.append(0x03)
                frame.extend(reg_addr.to_bytes(2, 'big'))
                frame.extend((1).to_bytes(2, 'big'))

                crc = calculate_crc_big_endian(bytes(frame))
                frame.extend(crc.to_bytes(2, 'big'))

                try:
                    sock.sendall(bytes(frame))
                    response = sock.recv(1024)

                    if len(response) >= 4:
                        resp_slave = response[0]
                        resp_func = response[1]

                        if resp_func == 0x03:
                            byte_count = response[2]
                            data = response[3:3+byte_count]
                            val = int.from_bytes(data, 'big')
                            print(f"  ✅ 寄存器 0x{reg_addr:04X} ({desc}): {val}")
                        elif resp_func == 0x83:
                            exc_code = response[2]
                            print(f"  ⚠️  寄存器 0x{reg_addr:04X} ({desc}): 异常 0x{exc_code:02X}")

                except socket.timeout:
                    print(f"  ❌ 寄存器 0x{reg_addr:04X} ({desc}): 超时")
                except Exception as e:
                    pass

                time.sleep(0.1)

    else:
        print("\n❌ 未找到任何响应的设备")
        print("\n可能的原因:")
        print("  1. RS485硬件连接问题（A/B线接反、未连接）")
        print("  2. 读卡器未上电或故障")
        print("  3. 设备地址不在0-255范围内（不太可能）")
        print("  4. 边缘网关透传配置问题")

    sock.close()

    print("\n" + "=" * 70)
    print("扫描完成")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    test_all_slave_addresses()
