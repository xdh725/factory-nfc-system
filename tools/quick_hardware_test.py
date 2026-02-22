#!/usr/bin/env python3
"""
快速硬件测试工具

目的: 快速确认RS485硬件连接是否正常
原理: 发送广播命令，任何设备都应该有响应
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

def quick_test():
    """快速硬件测试"""

    print("\n" + "=" * 70)
    print("快速硬件连接测试")
    print("=" * 70)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # 连接
    print("\n1️⃣  连接到边缘网关...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        sock.connect(('192.168.0.253', 1030))
        print("   ✅ TCP连接成功\n")
    except Exception as e:
        print(f"   ❌ 连接失败: {e}\n")
        return

    print("2️⃣  测试RS485总线状态...\n")

    # 测试方案1: 使用Modbus广播地址
    test_commands = [
        {
            'name': 'Modbus广播地址0x00',
            'addr': 0x00,
            'desc': '标准Modbus广播地址'
        },
        {
            'name': 'NFC读卡器默认0xF8',
            'addr': 0xF8,
            'desc': 'NFC读卡器文档推荐的地址'
        },
        {
            'name': '常见地址0x01',
            'addr': 0x01,
            'desc': '最常见的Modbus从站地址'
        },
    ]

    any_response = False

    for test in test_commands:
        print(f"测试: {test['name']}")
        print(f"说明: {test['desc']}")

        # 构建读命令
        frame = bytearray()
        frame.append(test['addr'])
        frame.append(0x03)
        frame.extend((0).to_bytes(2, 'big'))
        frame.extend((1).to_bytes(2, 'big'))

        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        hex_str = ' '.join(f'{b:02X}' for b in frame)
        print(f"发送: {hex_str}")

        try:
            sock.sendall(bytes(frame))
            response = sock.recv(1024)

            if len(response) > 0:
                any_response = True
                hex_resp = ' '.join(f'{b:02X}' for b in response)
                print(f"接收: {hex_resp} ({len(response)}字节)")

                # 解析
                if len(response) >= 4:
                    resp_slave = response[0]
                    resp_func = response[1]

                    if resp_func & 0x80:
                        exc_code = response[2]
                        print(f"⚠️  响应: 异常 0x{exc_code:02X}")

                        if exc_code == 0x01:
                            print(f"    原因: 非法功能码")
                        elif exc_code == 0x02:
                            print(f"    原因: 非法数据地址")
                        elif exc_code == 0x03:
                            print(f"    原因: 非法数据值")
                        elif exc_code == 0x04:
                            print(f"    原因: 从站设备故障")
                        else:
                            print(f"    原因: 自定义异常")

                        # 异常响应也说明总线是通的！
                        print(f"✅ 结论: RS485硬件连接正常！")
                    else:
                        byte_count = response[2]
                        print(f"✅ 响应: 正常数据 ({byte_count}字节)")
                        print(f"✅ 结论: 设备存在且工作正常！")
            else:
                print(f"❌ 无响应")

        except socket.timeout:
            print(f"❌ 超时无响应")
        except Exception as e:
            print(f"❌ 错误: {e}")

        print()

    sock.close()

    # 总结
    print("=" * 70)
    print("3️⃣  测试结论")
    print("=" * 70)

    if any_response:
        print("""
✅ RS485硬件连接正常！

建议的下一步:
1. 运行完整地址扫描找出正确的设备地址:
   python3 tools/extended_modbus_scan.py

2. 如果扫描找到地址，测试读NFC卡:
   python3 tools/auto_modbus_scan.py

3. 如果还是找不到，检查:
   - 读卡器设备手册确认默认地址
   - 读卡器是否有拨码开关设置地址
   - 尝试用USB转RS485直接连接读卡器测试
        """)
    else:
        print("""
❌ RS485硬件连接可能有问题！

可能的原因:
1. 读卡器未连接到RS485总线
2. A/B线接反了（尝试交换A和B线）
3. 读卡器未上电
4. 边缘网关串口配置错误

建议的检查步骤:
1. 检查读卡器电源指示灯是否亮起
2. 用万用表测试RS485 A/B线电压
3. 登录边缘网关Web界面确认串口配置:
   http://192.168.0.253
4. 参考完整检查清单:
   docs/rs485-checklist.md
5. 如果可能，用USB转RS485直接连接读卡器测试
        """)

    print("=" * 70 + "\n")

if __name__ == "__main__":
    quick_test()
