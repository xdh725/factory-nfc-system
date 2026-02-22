#!/usr/bin/env python3
"""
智能NFC读卡器测试工具

自动尝试多种波特率和地址组合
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

def intelligent_test():
    """智能测试 - 尝试多种配置组合"""

    print("\n" + "=" * 70)
    print("智能NFC读卡器测试工具")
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

    # 测试配置组合
    test_configs = [
        {
            'baudrate': 115200,
            'addr': 0x02,
            'desc': '波特率115200 + 地址0x02 (您设置的)'
        },
        {
            'baudrate': 115200,
            'addr': 0xF8,
            'desc': '波特率115200 + 地址0xF8 (文档默认)'
        },
        {
            'baudrate': 9600,
            'addr': 0x02,
            'desc': '波特率9600 + 地址0x02 (边缘网关配置)'
        },
        {
            'baudrate': 9600,
            'addr': 0xF8,
            'desc': '波特率9600 + 地址0xF8'
        },
    ]

    success = False

    for config in test_configs:
        if success:
            break

        print("\n" + "=" * 70)
        print(f"测试配置: {config['desc']}")
        print("=" * 70)

        # 打开串口
        print(f"\n打开串口 ({config['baudrate']} baud)...")
        try:
            ser = serial.Serial(
                port=serial_port,
                baudrate=config['baudrate'],
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=3
            )
            print(f"✅ 串口已打开")

            ser.reset_input_buffer()
            ser.reset_output_buffer()

        except Exception as e:
            print(f"❌ 打开串口失败: {e}")
            continue

        # 测试读取UID
        print(f"\n发送Modbus命令 (地址0x{config['addr']:02X}):")

        frame = bytearray()
        frame.append(config['addr'])
        frame.append(0x03)
        frame.extend((0xB000).to_bytes(2, 'big'))
        frame.extend((6).to_bytes(2, 'big'))

        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        hex_str = ' '.join(f'{b:02X}' for b in frame)
        print(f"发送: {hex_str}")

        try:
            ser.write(frame)
            time.sleep(0.5)
            response = ser.read(1024)

            if len(response) > 0:
                hex_resp = ' '.join(f'{b:02X}' for b in response)
                print(f"接收: {hex_resp} ({len(response)}字节)")

                # 解析
                if len(response) >= 4:
                    resp_slave = response[0]
                    resp_func = response[1]

                    if resp_slave == config['addr'] and resp_func == 0x03:
                        print(f"\n✅✅✅ 成功！设备响应正常！")

                        byte_count = response[2]
                        data = response[3:3+byte_count]

                        print(f"数据长度: {byte_count}字节")
                        print(f"原始数据: {data.hex().upper()}")

                        # 解析UID
                        if len(data) >= 2:
                            uid_len = data[0]
                            print(f"\n🎯 NFC UID解析:")
                            print(f"   UID长度: {uid_len} 字节")

                            if uid_len > 0 and uid_len <= len(data) - 1:
                                uid = data[1:1+uid_len]
                                print(f"   🎯 UID: {uid.hex().upper()}")
                            else:
                                print(f"   📝 可能无卡，或需要先放置卡片")

                        success = True
                        break

                    elif resp_slave == config['addr'] and resp_func == 0x83:
                        exc_code = response[2]
                        print(f"\n⚠️  设备响应了，但返回异常: 0x{exc_code:02X}")

                        if exc_code == 0x02:
                            print(f"   原因: 地址0xB000可能不存在")
                        else:
                            print(f"   原因: 其他异常")

                        print(f"\n💡 设备通信正常！建议:")
                        print(f"   1. 尝试读取其他寄存器地址")
                        print(f"   2. 确认卡片放在读取区域")

                    else:
                        print(f"\n⚠️  响应地址或功能码不匹配")

            else:
                print(f"❌ 无响应")

        except Exception as e:
            print(f"❌ 错误: {e}")

        ser.close()
        time.sleep(1)

    # 总结
    print("\n" + "=" * 70)
    print("测试总结")
    print("=" * 70)

    if success:
        print("""
✅ 找到了正确的配置！

建议下一步:
1. 运行完整测试，读取更多寄存器
2. 测试NFC卡读取功能
3. 配置边缘网关使用正确的波特率和地址
        """)
    else:
        print("""
❌ 所有配置都无响应

可能的原因:
1. RS485 A/B线接反了（最常见！）→ 请交换A/B线
2. 读卡器电源不足
3. USB转RS485转换器问题
4. 读卡器硬件故障

建议:
1. 立即尝试交换A/B线
2. 用万用表测试A/B线电压
3. 检查读卡器指示灯状态
        """)

    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        intelligent_test()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
