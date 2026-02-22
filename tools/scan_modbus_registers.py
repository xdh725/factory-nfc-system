#!/usr/bin/env python3
"""
Modbus寄存器扫描工具

扫描读卡器的所有寄存器地址，找到NFC数据存储位置
"""

import socket
import time

class ModbusRegisterScanner:
    """Modbus寄存器扫描器"""

    def __init__(self, host: str = '192.168.0.253', port: int = 1030):
        self.host = host
        self.port = port
        self.socket = None

    def connect(self) -> bool:
        """连接到网关"""
        try:
            print(f"📡 连接到 {self.host}:{self.port}...")
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(2)
            self.socket.connect((self.host, self.port))
            print(f"✅ 连接成功!\n")
            return True
        except Exception as e:
            print(f"❌ 连接失败: {e}")
            return False

    def disconnect(self):
        """断开连接"""
        if self.socket:
            self.socket.close()

    def read_register(self, slave_addr: int, start_addr: int, count: int = 1) -> dict:
        """
        读保持寄存器

        Returns:
            dict: {'success': bool, 'data': bytes, 'error': int or None}
        """
        try:
            # 构建Modbus读命令
            frame = bytearray()
            frame.append(slave_addr)
            frame.append(0x03)  # 功能码：读保持寄存器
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

            # 解析响应
            resp_slave = response[0]
            resp_func = response[1]

            # 检查是否是异常响应
            if resp_func & 0x80:
                exception_code = response[2]
                return {'success': False, 'error': exception_code}

            # 正常响应
            byte_count = response[2]
            data = response[3:3 + byte_count]

            return {'success': True, 'data': data, 'error': None}

        except socket.timeout:
            return {'success': False, 'error': 'timeout'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def scan_registers(self, slave_addr: int = 1, start: int = 0, end: int = 100):
        """
        扫描寄存器地址

        Args:
            slave_addr: 从站地址
            start: 起始地址
            end: 结束地址
        """
        print("=" * 70)
        print(f"🔍 扫描寄存器地址: 0x{start:04X} - 0x{end:04X}")
        print("=" * 70)

        valid_registers = []

        for addr in range(start, end + 1):
            # 进度显示
            if addr % 10 == 0:
                print(f"\n扫描地址 0x{addr:04X} - 0x{min(addr + 9, end):04X}...", end=' ')

            result = self.read_register(slave_addr, addr, count=1)

            if result['success']:
                # 寄存器可读
                data_value = int.from_bytes(result['data'], 'big')
                valid_registers.append({
                    'address': addr,
                    'value': data_value,
                    'raw': result['data'].hex().upper()
                })
                print(f"\n   ✅ 0x{addr:04X}: {data_value:6d} (0x{result['data'].hex().upper()})")
            elif result['error'] == 0x02:
                # 地址超出范围，停止扫描
                print(f"\n   ⚠️  地址 0x{addr:04X}: 超出范围")
                if addr > start + 10:  # 至少尝试几个地址
                    break
            else:
                # 其他错误，继续
                pass

            time.sleep(0.05)  # 避免过快

        return valid_registers

    def scan_banks(self, slave_addr: int = 1):
        """扫描不同的寄存器地址段"""
        print("\n" + "=" * 70)
        print("🎯 智能扫描 - 扫描常用寄存器地址段")
        print("=" * 70)

        # 常用的Modbus寄存器地址段
        ranges_to_scan = [
            (0x0000, 0x00FF, "段1: 0x0000-0x00FF (常用寄存器)"),
            (0x0100, 0x01FF, "段2: 0x0100-0x01FF (扩展寄存器)"),
            (0x0200, 0x02FF, "段3: 0x0200-0x02FF (配置寄存器)"),
            (0x0300, 0x03FF, "段4: 0x0300-0x03FF (状态寄存器)"),
        ]

        all_valid = []

        for start, end, desc in ranges_to_scan:
            print(f"\n{desc}")
            try:
                valid = self.scan_registers(slave_addr, start, end)
                if valid:
                    all_valid.extend(valid)
                    print(f"\n   找到 {len(valid)} 个有效寄存器")
                else:
                    print(f"\n   未找到有效寄存器")
            except KeyboardInterrupt:
                print(f"\n\n用户中断")
                break

        return all_valid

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
    print("=" * 70)
    print("Modbus寄存器地址扫描工具")
    print("工厂NFC工具管理系统")
    print("=" * 70)

    scanner = ModbusRegisterScanner()

    if not scanner.connect():
        print("\n❌ 无法连接!")
        return

    try:
        # 快速扫描
        print("\n选择扫描模式:")
        print("  1. 快速扫描 (0x0000-0x00FF, 推荐)")
        print("  2. 完整扫描 (多段扫描)")
        print("  3. 自定义扫描")

        choice = input("\n请选择 (1-3): ").strip()

        slave_addr = int(input(f"\n从站地址 (默认1): ").strip() or '1')

        if choice == '1':
            # 快速扫描
            valid = scanner.scan_registers(slave_addr, 0, 0xFF)
            print(f"\n\n{'=' * 70}")
            print(f"📊 扫描完成!")
            print(f"   找到 {len(valid)} 个可读寄存器")

            if valid:
                print(f"\n📋 有效寄存器列表:")
                for reg in valid[:20]:  # 只显示前20个
                    print(f"   地址 0x{reg['address']:04X}: {reg['value']:6d} (0x{reg['raw']})")
                if len(valid) > 20:
                    print(f"   ... 还有 {len(valid) - 20} 个寄存器")

        elif choice == '2':
            # 完整扫描
            valid = scanner.scan_banks(slave_addr)

        elif choice == '3':
            # 自定义
            start = int(input(f"起始地址 (十进制): ").strip())
            end = int(input(f"结束地址 (十进制): ").strip())
            scanner.scan_registers(slave_addr, start, end)

    except KeyboardInterrupt:
        print(f"\n\n用户中断")
    finally:
        scanner.disconnect()
        print("\n✅ 扫描完成")


if __name__ == "__main__":
    main()
