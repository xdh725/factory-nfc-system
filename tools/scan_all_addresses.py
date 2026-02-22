#!/usr/bin/env python3
"""
全地址扫描工具

扫描Modbus地址 0x01-0xF7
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

def scan_all_addresses():
    """扫描所有Modbus地址"""

    print("\n" + "=" * 70)
    print("全地址扫描工具")
    print("扫描Modbus地址 0x01-0xF7")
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
    print("波特率: 9600 (可修改)")
    print("\n开始扫描...\n")

    # 打开串口
    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1
        )
    except Exception as e:
        print(f"❌ 打开串口失败: {e}")
        return

    found_devices = []

    # 扫描所有地址
    for addr in range(1, 0xF8):
        # 构建Modbus帧
        frame = bytearray()
        frame.append(addr)
        frame.append(0x03)
        frame.extend((0).to_bytes(2, 'big'))
        frame.extend((1).to_bytes(2, 'big'))

        crc = calculate_crc_big_endian(bytes(frame))
        frame.extend(crc.to_bytes(2, 'big'))

        # 发送
        try:
            ser.reset_input_buffer()
            ser.write(frame)
            time.sleep(0.05)  # 50ms等待响应
            response = ser.read(1024)

            if len(response) > 0:
                # 解析
                resp_slave = response[0]
                resp_func = response[1]

                if resp_slave == addr:
                    device_info = {
                        'address': addr,
                        'response': response,
                        'hex': ' '.join(f'{b:02X}' for b in response)
                    }

                    if resp_func == 0x03:
                        device_info['type'] = '正常响应'
                        byte_count = response[2]
                        if len(response) >= 3 + byte_count:
                            data = response[3:3+byte_count]
                            device_info['value'] = int.from_bytes(data, 'big')
                    elif resp_func == 0x83:
                        exc_code = response[2]
                        device_info['type'] = f'异常响应 0x{exc_code:02X}'

                    found_devices.append(device_info)

                    # 显示
                    print(f"✅ 找到设备! 地址: 0x{addr:02X}")
                    print(f"   类型: {device_info['type']}")
                    print(f"   原始数据: {device_info['hex']}")

                    if 'value' in device_info:
                        print(f"   寄存器值: {device_info['value']}")

        except Exception as e:
            pass

        # 每16个地址显示进度
        if addr % 16 == 0:
            print(f"进度: {addr}/247 ({addr*100//247}%)", end='\r')

    ser.close()

    # 总结
    print("\n" + "=" * 70)
    print("扫描完成")
    print("=" * 70)

    if found_devices:
        print(f"\n✅ 找到 {len(found_devices)} 个响应设备:\n")

        for i, dev in enumerate(found_devices, 1):
            print(f"设备 {i}:")
            print(f"  地址: 0x{dev['address']:02X} ({dev['address']})")
            print(f"  类型: {dev['type']}")
            print(f"  数据: {dev['hex']}")

            if 'value' in dev:
                print(f"  寄存器0x0000值: {dev['value']}")

            print()

        print("建议:")
        print("1. 使用找到的设备地址进行通信")
        print("2. 尝试读取更多寄存器")
        print("3. 测试NFC卡读取功能")

    else:
        print("\n❌ 未找到任何响应设备")
        print("\n可能原因:")
        print("1. 读卡器可能不支持Modbus RTU协议")
        print("2. 波特率不匹配 (测试了9600，可能需要其他值)")
        print("3. USB-RS485转换器问题")
        print("4. 读卡器硬件故障")
        print("\n建议:")
        print("1. 确认读卡器型号和官方协议文档")
        print("2. 尝试其他波特率 (可修改脚本中的baudrate)")
        print("3. 短接A/B线做回环测试验证转换器")
        print("4. 联系供应商技术支持")

    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        scan_all_addresses()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
