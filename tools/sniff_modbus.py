#!/usr/bin/env python3
"""
Modbus通信嗅探工具

使用方法:
1. 先运行此工具(会一直监听)
2. 然后运行modbusdemo发送命令
3. 此工具会显示所有收到的数据
"""

import serial
import time
from datetime import datetime

def sniff_modbus():
    """嗅探Modbus通信"""

    print("\n" + "=" * 70)
    print("Modbus通信嗅探工具")
    print("=" * 70)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # 查找USB串口
    import serial.tools.list_ports
    ports = serial.tools.list_ports.comports()

    print("\n可用的串口:")
    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device} - {port.description}")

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

    # 让用户选择波特率
    print("\n请选择波特率:")
    print("1. 9600 (最常见)")
    print("2. 115200")
    print("3. 19200")
    print("4. 自定义")

    # 默认使用9600
    baudrate = 9600

    print(f"\n使用波特率: {baudrate}")
    print("提示: 如果需要修改，请编辑脚本中的baudrate变量")

    # 打开串口
    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1
        )
        print(f"✅ 串口已打开")
    except Exception as e:
        print(f"❌ 打开串口失败: {e}")
        return

    print("\n" + "=" * 70)
    print("开始嗅探... (Ctrl+C停止)")
    print("=" * 70)
    print("\n现在请运行modbusdemo发送命令")
    print("我会显示所有收到的数据\n")

    all_data = bytearray()
    packet_count = 0
    last_data_time = time.time()

    try:
        while True:
            # 读取数据
            data = ser.read(1024)

            if len(data) > 0:
                current_time = time.time()
                time_diff = current_time - last_data_time

                # 如果距离上次数据超过100ms，认为是新数据包
                if time_diff > 0.1 and len(all_data) > 0:
                    packet_count += 1
                    print(f"\n【数据包 {packet_count}】")
                    print(f"时间: {datetime.now().strftime('%H:%M:%S.%f')[:-3]}")
                    print(f"长度: {len(all_data)} 字节")
                    print(f"数据: {all_data.hex().upper()}")

                    # 尝试解析
                    if len(all_data) >= 4:
                        try:
                            slave_addr = all_data[0]
                            func_code = all_data[1]

                            print(f"\n解析:")
                            print(f"  从站地址: 0x{slave_addr:02X} ({slave_addr})")
                            print(f"  功能码: 0x{func_code:02X}", end='')

                            if func_code == 0x03:
                                print(" (读保持寄存器)")
                            elif func_code == 0x04:
                                print(" (读输入寄存器)")
                            elif func_code == 0x06:
                                print(" (写单个寄存器)")
                            elif func_code == 0x10:
                                print(" (写多个寄存器)")
                            else:
                                print(" (未知)")

                            if func_code & 0x80:
                                # 异常响应
                                if len(all_data) >= 3:
                                    exc_code = all_data[2]
                                    print(f"  异常码: 0x{exc_code:02X}")
                            else:
                                # 正常响应
                                if len(all_data) >= 3:
                                    byte_count = all_data[2]
                                    print(f"  字节数: {byte_count}")

                                    if func_code == 0x03 and len(all_data) >= 3 + byte_count:
                                        data_part = all_data[3:3+byte_count]
                                        print(f"  数据: {data_part.hex().upper()}")

                                        # 尝试解析为寄存器值
                                        if len(data_part) >= 2:
                                            for i in range(0, min(len(data_part), 10), 2):
                                                if i+1 < len(data_part):
                                                    val = int.from_bytes(data_part[i:i+2], 'big')
                                                    print(f"    寄存器[{i//2}]: {val} (0x{val:04X})")

                        except Exception as e:
                            print(f"  解析错误: {e}")

                    print("-" * 70)

                    all_data = bytearray()
                    last_data_time = current_time

                all_data.extend(data)

            # 显示接收指示
            if len(data) > 0:
                hex_str = ' '.join(f'{b:02X}' for b in data)
                print(f"  [{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] 收到 {len(data)}字节: {hex_str}")

            time.sleep(0.01)

    except KeyboardInterrupt:
        print("\n\n👋 停止嗅探")

        if len(all_data) > 0:
            print(f"\n最后的数据包 (未完成):")
            print(f"长度: {len(all_data)} 字节")
            print(f"数据: {all_data.hex().upper()}")

    ser.close()

    print("\n" + "=" * 70)
    print("嗅探结束")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        sniff_modbus()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
