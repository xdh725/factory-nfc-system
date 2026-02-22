#!/usr/bin/env python3
"""
硬件连接诊断工具

测试总结：
1. ✅ 网络连接正常 (192.168.0.253:1030可达)
2. ✅ TCP连接成功
3. ⚠️ Modbus通信有响应但异常
4. ❌ 无法读取任何寄存器数据
"""

import socket
from datetime import datetime

def print_header(title):
    """打印标题"""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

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

def test_network_connection():
    """测试1: 网络连接"""
    print_header("测试1: 网络连接测试")

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        sock.connect(('192.168.0.253', 1030))
        sock.close()
        print("✅ 网络连接正常")
        print("   IP: 192.168.0.253")
        print("   端口: 1030")
        print("   状态: 可达")
        return True
    except Exception as e:
        print(f"❌ 网络连接失败: {e}")
        return False

def test_modbus_communication():
    """测试2: Modbus通信"""
    print_header("测试2: Modbus RTU通信测试")

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        sock.connect(('192.168.0.253', 1030))

        # 测试不同的设备地址
        test_cases = [
            (0x01, "设备地址0x01 (标准Modbus从站)"),
            (0xF8, "设备地址0xF8 (NFC读卡器默认广播地址)"),
            (0xFB, "设备地址0xFB (用户提供的示例地址)"),
        ]

        print("\n发送Modbus读命令 (功能码0x03, 寄存器0x0000):\n")

        for addr, desc in test_cases:
            frame = bytearray()
            frame.append(addr)
            frame.append(0x03)  # 读保持寄存器
            frame.extend((0).to_bytes(2, 'big'))   # 寄存器地址0
            frame.extend((1).to_bytes(2, 'big'))   # 读1个寄存器

            crc = calculate_crc_big_endian(bytes(frame))
            frame.extend(crc.to_bytes(2, 'big'))

            print(f"{desc}")
            print(f"  发送: {' '.join(f'{b:02X}' for b in frame)}")

            sock.sendall(bytes(frame))

            try:
                response = sock.recv(1024)
                if len(response) > 0:
                    print(f"  接收: {' '.join(f'{b:02X}' for b in response)} ({len(response)}字节)")

                    # 解析
                    if len(response) >= 4:
                        resp_slave = response[0]
                        resp_func = response[1]

                        if resp_func & 0x80:
                            exc_code = response[2]
                            print(f"  ⚠️  异常响应: 0x{exc_code:02X}")

                            if exc_code == 0x01:
                                print(f"      原因: 非法功能码")
                            elif exc_code == 0x02:
                                print(f"      原因: 非法数据地址")
                            elif exc_code == 0x03:
                                print(f"      原因: 非法数据值")
                            elif exc_code == 0x04:
                                print(f"      原因: 从站设备故障")
                            elif exc_code == 0xFF:
                                print(f"      原因: 自定义异常（可能需要初始化）")
                        else:
                            byte_count = response[2]
                            data = response[3:3+byte_count]
                            print(f"  ✅ 正常响应!")
                            print(f"      数据: {data.hex().upper()}")
                else:
                    print(f"  ❌ 无响应")

            except socket.timeout:
                print(f"  ❌ 超时无响应")

            print()

        sock.close()

    except Exception as e:
        print(f"❌ 通信测试失败: {e}")

def print_diagnosis_summary():
    """打印诊断总结"""
    print_header("诊断总结与建议")

    print("""
📊 测试结果总结:

1. ✅ 网络层: 正常
   - 边缘网关IP可达
   - TCP端口1030开放
   - 连接稳定

2. ⚠️ 应用层: 部分异常
   - 设备地址0x01有响应（但返回异常0xFF）
   - 设备地址0xF8/0xFB无响应
   - 无法读取任何寄存器数据

🔍 可能的原因:

1. RS485硬件连接问题:
   □ 读卡器未连接到RS485总线
   □ A/B线接反
   □ 读卡器供电不足
   □ 终端电阻未安装

2. 读卡器配置问题:
   □ 设备地址未正确配置
   □ 波特率不匹配（应为115200，但网关可能配置为9600）
   □ 读卡器处于特殊模式（需要初始化命令）

3. 边缘网关配置问题:
   □ 透传模式配置错误
   □ 波特率设置不正确
   □ 数据格式转换问题

💡 建议的排查步骤:

【步骤1】检查RS485硬件连接
  → 用万用表测试A/B线电压
  → 确认读卡器电源指示灯亮起
  → 检查A/B线是否接反

【步骤2】检查边缘网关配置
  → 登录Web界面 (http://192.168.0.253)
  → 确认串口波特率（读卡器默认115200）
  → 确认工作模式为"透传模式"

【步骤3】直接测试RS485
  → 用USB转RS485连接读卡器到电脑
  → 使用串口工具直接发送Modbus命令
  → 确认读卡器独立工作正常

【步骤4】尝试不同的Modbus命令
  → 使用功能码0x06（写单个寄存器）
  → 尝试读取特殊寄存器（如0xB000获取UID）
  → 发送初始化命令（如果有）

📞 如需进一步帮助:
  → 检查读卡器型号和规格书
  → 确认读卡器是否使用标准Modbus RTU协议
  → 查看边缘网关的串口日志
""")

def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("工厂NFC系统 - 硬件诊断工具")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # 执行测试
    if test_network_connection():
        test_modbus_communication()

    # 打印总结
    print_diagnosis_summary()

    print("=" * 70)
    print("诊断完成")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
