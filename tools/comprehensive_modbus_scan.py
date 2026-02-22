#!/usr/bin/env python3
"""
全面Modbus扫描工具

扫描多个从站地址、多种功能码、不同寄存器范围
找到NFC读写器的正确配置
"""

import socket
import time
from datetime import datetime

class ComprehensiveModbusScanner:
    """全面的Modbus扫描器"""

    def __init__(self, host: str = '192.168.0.253', port: int = 1030):
        self.host = host
        self.port = port
        self.socket = None

    def connect(self) -> bool:
        """连接到网关"""
        try:
            print(f"📡 连接到边缘网关 {self.host}:{self.port}...")
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(1)
            self.socket.connect((self.host, self.port))
            print(f"✅ 连接成功!\n")
            return True
        except Exception as e:
            print(f"❌ 连接失败: {e}\n")
            return False

    def disconnect(self):
        """断开连接"""
        if self.socket:
            self.socket.close()

    def send_modbus_request(self, slave_addr: int, function_code: int,
                           start_addr: int, count: int = 1) -> dict:
        """
        发送Modbus请求

        Returns:
            dict: {'success': bool, 'error': int or None, 'data': bytes or None}
        """
        try:
            # 构建Modbus帧
            frame = bytearray()
            frame.append(slave_addr)
            frame.append(function_code)

            if function_code in [0x03, 0x04]:  # 读寄存器
                frame.extend(start_addr.to_bytes(2, 'big'))
                frame.extend(count.to_bytes(2, 'big'))

            # 计算CRC
            crc = self._calculate_crc(bytes(frame))
            frame.extend(crc.to_bytes(2, 'little'))

            # 发送
            self.socket.sendall(bytes(frame))

            # 接收响应
            response = self.socket.recv(1024)

            if len(response) < 5:
                return {'success': False, 'error': 'response_too_short'}

            resp_slave = response[0]
            resp_func = response[1]

            # 检查异常响应
            if resp_func & 0x80:
                exception_code = response[2]
                return {'success': False, 'error': exception_code, 'exception_code': exception_code}

            # 正常响应
            if resp_func in [0x03, 0x04]:
                byte_count = response[2]
                data = response[3:3 + byte_count]
                return {'success': True, 'data': data, 'error': None}

            return {'success': True, 'data': response[2:], 'error': None}

        except socket.timeout:
            return {'success': False, 'error': 'timeout'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def scan_slave_addresses(self, slave_list: list = None):
        """扫描从站地址"""
        if slave_list is None:
            slave_list = [1, 2, 3, 251, 252, 253, 254, 255]

        print("=" * 70)
        print("🔍 扫描从站地址")
        print("=" * 70)

        valid_slaves = []

        for slave_addr in slave_list:
            # 测试读保持寄存器
            result = self.send_modbus_request(slave_addr, 0x03, 0, 1)

            if result['success']:
                print(f"   ✅ 从站地址 0x{slave_addr:02X} ({slave_addr:3d}): 响应正常")
                valid_slaves.append(slave_addr)
            elif result.get('error') == 0x02:  # 地址异常
                print(f"   ⚠️  从站地址 0x{slave_addr:02X} ({slave_addr:3d}): 设备存在但寄存器地址无效")
                valid_slaves.append(slave_addr)
            elif result.get('error') == 'timeout':
                print(f"   ❌ 从站地址 0x{slave_addr:02X} ({slave_addr:3d}): 超时无响应")
            else:
                print(f"   ❌ 从站地址 0x{slave_addr:02X} ({slave_addr:3d}): 错误 {result.get('error')}")

            time.sleep(0.05)

        return valid_slaves

    def scan_register_ranges(self, slave_addr: int):
        """扫描寄存器地址范围"""
        print(f"\n{'=' * 70}")
        print(f"🔍 扫描从站地址 0x{slave_addr:02X} 的寄存器范围")
        print(f"{'=' * 70}\n")

        # 测试不同的功能码
        function_codes = [
            (0x03, "读保持寄存器"),
            (0x04, "读输入寄存器")
        ]

        results = {}

        for func_code, func_name in function_codes:
            print(f"功能码: 0x{func_code:02X} ({func_name})")
            print("-" * 70)

            results[func_code] = []

            # 扫描常用地址段
            ranges_to_test = [
                (0x0000, 0x003F, "基本寄存器"),
                (0x0040, 0x007F, "扩展寄存器1"),
                (0x0080, 0x00FF, "扩展寄存器2"),
                (0x0100, 0x013F, "高段寄存器1"),
                (0x0200, 0x0200, "配置寄存器"),
            ]

            for start, end, desc in ranges_to_test:
                print(f"\n  {desc} (0x{start:04X}-0x{end:04X}): ", end='')

                valid_in_range = []

                for addr in range(start, min(end + 1, start + 20)):  # 限制扫描数量
                    result = self.send_modbus_request(slave_addr, func_code, addr, 1)

                    if result['success'] and result['data']:
                        data_value = int.from_bytes(result['data'], 'big')
                        valid_in_range.append({
                            'address': addr,
                            'value': data_value,
                            'raw': result['data'].hex().upper()
                        })
                        print(f"[0x{addr:04X}]", end='')
                    elif result.get('error') == 0x02:
                        # 地址超出范围，停止此段
                        break

                    time.sleep(0.02)

                if valid_in_range:
                    print(f" ✅ 找到 {len(valid_in_range)} 个")
                    results[func_code].extend(valid_in_range)

                    # 显示前几个
                    for reg in valid_in_range[:5]:
                        print(f"     地址 0x{reg['address']:04X}: {reg['value']:6d} (0x{reg['raw']})")
                    if len(valid_in_range) > 5:
                        print(f"     ... 还有 {len(valid_in_range) - 5} 个")
                else:
                    print(f" ❌ 无")

        return results

    def analyze_registers(self, results: dict):
        """分析寄存器数据"""
        print(f"\n{'=' * 70}")
        print(f"📊 寄存器数据分析")
        print(f"{'=' * 70}\n")

        for func_code, registers in results.items():
            if not registers:
                continue

            func_name = "保持寄存器" if func_code == 0x03 else "输入寄存器"
            print(f"功能码 0x{func_code:02X} ({func_name}):")
            print(f"  共找到 {len(registers)} 个有效寄存器\n")

            # 分类寄存器
            nfc_candidates = []
            status_registers = []
            config_registers = []

            for reg in registers:
                val = reg['value']

                # NFC UID通常是大数字
                if val > 0x01000000:
                    nfc_candidates.append(reg)
                # 状态寄存器（小值）
                elif val < 256:
                    status_registers.append(reg)
                # 配置寄存器
                else:
                    config_registers.append(reg)

            if nfc_candidates:
                print(f"  🎯 NFC候选寄存器 ({len(nfc_candidates)}个):")
                for reg in nfc_candidates[:3]:
                    print(f"     地址 0x{reg['address']:04X}: {reg['value']} (0x{reg['raw']})")

            if status_registers:
                print(f"  📊 状态寄存器 ({len(status_registers)}个):")
                for reg in status_registers[:3]:
                    print(f"     地址 0x{reg['address']:04X}: {reg['value']}")

            if config_registers:
                print(f"  ⚙️  配置寄存器 ({len(config_registers)}个):")
                for reg in config_registers[:3]:
                    print(f"     地址 0x{reg['address']:04X}: {reg['value']}")

            print()

    def _calculate_crc(self, data: bytes) -> int:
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


def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("🎯 全面Modbus扫描工具")
    print("工厂NFC工具管理系统")
    print("=" * 70 + "\n")

    scanner = ComprehensiveModbusScanner()

    if not scanner.connect():
        print("\n❌ 无法连接到边缘网关!")
        print("请检查:")
        print("  1. 边缘网关是否开机")
        print("  2. ping 192.168.0.253")
        print("  3. 端口1030是否正确\n")
        return

    try:
        # 步骤1: 扫描从站地址
        print("步骤1/3: 扫描从站地址\n")
        valid_slaves = scanner.scan_slave_addresses()

        if not valid_slaves:
            print("\n❌ 未找到任何响应的从站设备!")
            return

        print(f"\n✅ 找到 {len(valid_slaves)} 个响应的从站地址")

        # 步骤2: 扫描寄存器范围（只对第一个有效从站）
        slave_to_test = valid_slaves[0]
        print(f"\n步骤2/3: 扫描从站地址 0x{slave_to_test:02X} 的寄存器")
        results = scanner.scan_register_ranges(slave_to_test)

        # 统计
        total_regs = sum(len(regs) for regs in results.values())
        print(f"\n✅ 总共找到 {total_regs} 个有效寄存器")

        # 步骤3: 分析寄存器
        print(f"\n步骤3/3: 分析寄存器数据")
        scanner.analyze_registers(results)

        # 总结
        print("=" * 70)
        print("📋 扫描总结")
        print("=" * 70)
        print(f"✅ 响应的从站地址: {', '.join(f'0x{addr:02X}' for addr in valid_slaves)}")
        print(f"✅ 有效寄存器总数: {total_regs}")

        if results.get(0x03):
            print(f"✅ 保持寄存器(0x03): {len(results[0x03])} 个")
        if results.get(0x04):
            print(f"✅ 输入寄存器(0x04): {len(results[0x04])} 个")

        print("\n💡 下一步:")
        print("  1. 查看NFC候选寄存器，这些可能存储UID")
        print("  2. 使用 modbus_nfc_tester.py 监控这些寄存器")
        print("  3. 刷NFC卡测试读取功能\n")

    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
    finally:
        scanner.disconnect()
        print("✅ 扫描完成\n")


if __name__ == "__main__":
    main()
