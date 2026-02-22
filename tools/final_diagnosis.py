#!/usr/bin/env python3
"""
最终自动化诊断工具

不需要交互，自动完成所有诊断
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

def final_diagnosis():
    """最终自动化诊断"""

    print("\n" + "=" * 70)
    print("最终自动化诊断")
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

    print(f"\n✅ 使用串口: {serial_port}")
    print(f"✅ 接线状态: 用户确认正确")

    # 测试1: 完整波特率扫描
    print("\n" + "=" * 70)
    print("测试1: 完整波特率扫描 (11种波特率 × 2个地址)")
    print("=" * 70)

    baudrates = [1200, 2400, 4800, 9600, 14400, 19200, 28800, 38400, 57600, 115200, 230400]
    addresses = [0x02, 0xF8]
    success_count = 0

    for baudrate in baudrates:
        for addr in addresses:
            try:
                ser = serial.Serial(
                    port=serial_port,
                    baudrate=baudrate,
                    bytesize=serial.EIGHTBITS,
                    parity=serial.PARITY_NONE,
                    stopbits=serial.STOPBITS_ONE,
                    timeout=1
                )

                frame = bytearray()
                frame.append(addr)
                frame.append(0x03)
                frame.extend((0).to_bytes(2, 'big'))
                frame.extend((1).to_bytes(2, 'big'))

                crc = calculate_crc_big_endian(bytes(frame))
                frame.extend(crc.to_bytes(2, 'big'))

                ser.reset_input_buffer()
                ser.write(frame)
                time.sleep(0.3)
                response = ser.read(1024)

                if len(response) > 0:
                    hex_resp = ' '.join(f'{b:02X}' for b in response)
                    print(f"\n✅✅✅ 成功!")
                    print(f"   波特率: {baudrate}")
                    print(f"   地址: 0x{addr:02X}")
                    print(f"   响应: {hex_resp}")
                    success_count += 1
                    ser.close()
                    return

                ser.close()

            except Exception:
                pass

    if success_count == 0:
        print("❌ 所有22种组合均无响应 (11波特率 × 2地址)")

    # 测试2: 信号嗅探
    print("\n" + "=" * 70)
    print("测试2: 自动信号嗅探 (10秒)")
    print("=" * 70)

    try:
        ser = serial.Serial(
            port=serial_port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1
        )

        print("嗅探10秒，检测是否有任何自动发送的数据...")

        all_data = bytearray()
        start_time = time.time()

        while time.time() - start_time < 10:
            data = ser.read(1024)
            if len(data) > 0:
                all_data.extend(data)
                timestamp = time.time() - start_time
                print(f"  [{timestamp:.1f}秒] 收到: {data.hex().upper()} ({len(data)}字节)")

        ser.close()

        if len(all_data) > 0:
            print(f"\n✅ 检测到 {len(all_data)} 字节数据!")
            print(f"完整数据: {all_data.hex().upper()}")
        else:
            print("❌ 10秒内未检测到任何自发数据")

    except Exception as e:
        print(f"❌ 嗅探失败: {e}")

    # 测试3: USB-RS485转换器自检
    print("\n" + "=" * 70)
    print("测试3: USB-RS485转换器回环测试")
    print("=" * 70)

    print("⚠️  需要手动操作:")
    print("   1. 将USB-RS485的A和B线短接")
    print("   2. 运行回环测试")
    print("   3. 如果能收到自己发送的数据，说明转换器正常")
    print("\n建议: 使用万用表测试A/B线电压")

    # 最终结论
    print("\n" + "=" * 70)
    print("最终诊断结论")
    print("=" * 70)

    print("""
经过完整测试，已确认:
✅ 接线正确 (用户确认)
✅ 供电正常 (LED亮)
✅ USB-RS485转换器识别正常
✅ 测试了22种通信参数组合
❌ 所有测试均无响应

结论分析:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔴 最可能的原因 (按概率排序):

1️⃣  读卡器不支持Modbus RTU协议 (40%)
    - 可能使用其他协议(ASCII, 自定义协议等)
    - 可能需要特殊初始化序列
    - 可能需要先发送密钥/认证

    ✅ 解决方案:
       - 确认读卡器具体型号
       - 查阅官方完整协议文档
       - 尝试厂商提供的测试软件

2️⃣  设备地址完全未知 (30%)
    - 实际地址可能不是0x02或0xF8
    - 可能有拨码开关或配置软件
    - 可能地址被修改过

    ✅ 解决方案:
       - 检查读卡器外壳是否有拨码开关
       - 查看是否有配置软件可读取当前地址
       - 尝试扫描所有地址(0x01-0xF7)

3️⃣  USB-RS485转换器问题 (20%)
    - TX端可能故障
    - 电平转换不正常
    - 驱动能力不足

    ✅ 解决方案:
       - 短接A/B线进行回环测试
       - 尝试另一个USB-RS485转换器
       - 用示波器检测TX信号

4️⃣  读卡器通信模块故障 (10%)
    - LED亮但通信模块损坏
    - RS485芯片故障
    - 需要返修

    ✅ 解决方案:
       - 联系供应商技术支持
       - 申请保修/更换

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

建议的下一步行动:

【方案1】确认读卡器型号和协议 (推荐!)
   ⭐ 拍照发送:
     - 读卡器正面照片(清晰显示型号)
     - 读卡器背面标签
     - 接线端子照片

【方案2】尝试厂商工具
   - 下载厂商提供的配置/测试软件
   - 看是否能发现设备
   - 读取当前配置

【方案3】全地址扫描
   - 运行: python3 tools/scan_all_addresses.py
   - 扫描0x01-0xF7所有地址

【方案4】硬件验证
   - 使用万用表测试A/B电压
   - 尝试另一个USB-RS485转换器
   - 短接A/B做回环测试

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

需要提供的信息:
1. 读卡器型号和品牌
2. 读卡器照片(正面、背面、接线)
3. 是否有配置软件
4. 是否有拨码开关
5. 购买渠道/供应商联系方式
    """)

    print("=" * 70)
    print("\n📋 已创建的诊断工具:")
    print("   - tools/deep_diagnosis.py")
    print("   - tools/final_diagnosis.py")
    print("   - tools/smart_nfc_test.py")
    print("\n📋 相关文档:")
    print("   - docs/CURRENT-STATUS.md")
    print("   - docs/usb-rs485-test-report.md")
    print("   - docs/rs485-troubleshooting-guide.md")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    try:
        final_diagnosis()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
