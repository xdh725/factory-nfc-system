#!/usr/bin/env python3
"""
自动化Modbus NFC通信脚本

自动完成：
1. 连接到边缘网关(192.168.0.253:1030)
2. 扫描Modbus寄存器地址
3. 尝试读取NFC卡
4. 自动控制LED和蜂鸣器
"""

import socket
import time
from datetime import datetime
from typing import List, Dict, Optional

class AutoModbusNFC:
    """自动化Modbus NFC通信"""

    def __init__(self, host: str = '192.168.0.253', port: int = 1030):
        self.host = host
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.slave_addr = 1  # 默认从站地址

    def connect(self) -> bool:
        """连接到网关"""
        try:
            print(f"\n{'='*70}")
            print(f"🎯 自动化Modbus NFC通信工具")
            print(f"{'='*70}")
            print(f"📡 连接到边缘网关 {self.host}:{self.port}...")

            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(3)
            self.socket.connect((self.host, self.port))

            print(f"✅ 连接成功! 时间: {datetime.now().strftime('%H:%M:%S')}")
            return True

        except Exception as e:
            print(f"❌ 连接失败: {e}")
            return False

    def disconnect(self):
        """断开连接"""
        if self.socket:
            self.socket.close()
            print(f"\n🔌 已断开连接")

    def send_command(self, function_code: int, data: bytes = b'') -> Optional[dict]:
        """
        发送Modbus命令

        Returns:
            dict: 响应数据 {'success': bool, 'data': bytes, 'error': int or None}
        """
        try:
            # 构建Modbus帧
            frame = bytearray()
            frame.append(self.slave_addr)
            frame.append(function_code)
            frame.extend(data)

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

            # 检查异常响应
            if resp_func & 0x80:
                exception_code = response[2]
                return {'success': False, 'error': exception_code, 'exception_code': exception_code}

            # 正常响应
            if resp_func == 0x03:  # 读保持寄存器
                byte_count = response[2]
                data = response[3:3 + byte_count]
                return {'success': True, 'data': data}

            elif resp_func == 0x04:  # 读输入寄存器
                byte_count = response[2]
                data = response[3:3 + byte_count]
                return {'success': True, 'data': data}

            return {'success': True, 'data': response[2:], 'raw': True}

        except socket.timeout:
            return {'success': False, 'error': 'timeout'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def read_registers(self, start_addr: int, count: int = 1) -> Optional[dict]:
        """读保持寄存器"""
        data = bytearray()
        data.extend(start_addr.to_bytes(2, 'big'))
        data.extend(count.to_bytes(2, 'big'))
        return self.send_command(0x03, bytes(data))

    def scan_registers(self, start: int = 0, end: int = 100) -> List[Dict]:
        """扫描寄存器地址"""
        print(f"\n{'='*70}")
        print(f"🔍 扫描Modbus寄存器: 0x{start:04X} - 0x{end:04X}")
        print(f"{'='*70}")

        valid_registers = []
        last_valid_addr = None

        for addr in range(start, end + 1):
            result = self.read_registers(addr, 1)

            if result['success'] and not result.get('error'):
                # 寄存器可读
                if result['data']:
                    data_value = int.from_bytes(result['data'], 'big')
                    valid_registers.append({
                        'address': addr,
                        'value': data_value,
                        'raw': result['data'].hex().upper()
                    })

                    # 只显示找到的寄存器
                    print(f"   ✅ 地址 0x{addr:04X}: {data_value:6d} (0x{result['data'].hex().upper()})")
                    last_valid_addr = addr

            elif result.get('error') == 0x02:
                # 地址超出范围，停止扫描
                if last_valid_addr and addr > last_valid_addr + 5:
                    print(f"\n   ⏹️  地址 0x{addr:04X}: 超出范围，停止扫描")
                    break

            time.sleep(0.02)  # 快速扫描

        return valid_registers

    def find_nfc_registers(self) -> Dict:
        """智能查找NFC相关寄存器"""
        print(f"\n{'='*70}")
        print(f"🎯 智能查找NFC数据寄存器")
        print(f"{'='*70}")

        # 先扫描常用区域
        print(f"\n第1步: 扫描常用寄存器区域 (0x0000-0x003F)")
        valid = self.scan_registers(0, 0x3F)

        if not valid:
            print(f"\n第2步: 扫描扩展区域 (0x0000-0x00FF)")
            valid = self.scan_registers(0, 0xFF)

        # 分析寄存器值
        nfc_candidates = []
        status_registers = []
        control_registers = []

        for reg in valid:
            addr = reg['address']
            val = reg['value']

            # NFC UID通常是4-7字节的大数字
            if val > 0x01000000:
                nfc_candidates.append(reg)

            # 状态寄存器 (0, 1, 小数字)
            elif val < 256:
                status_registers.append(reg)

            # 控制寄存器 (特定范围)
            else:
                control_registers.append(reg)

        return {
            'nfc_candidates': nfc_candidates,
            'status': status_registers,
            'control': control_registers,
            'all': valid
        }

    def test_led_control(self, register_addr: int) -> bool:
        """测试LED控制"""
        print(f"\n🔦 测试LED控制 (寄存器 0x{register_addr:04X})")

        # 写入寄存器 (功能码 0x06)
        try:
            frame = bytearray()
            frame.append(self.slave_addr)
            frame.append(0x06)  # 写单个寄存器
            frame.extend(register_addr.to_bytes(2, 'big'))
            frame.extend((1).to_bytes(2, 'big'))  # 写入值1

            crc = self._calculate_crc(bytes(frame))
            frame.extend(crc.to_bytes(2, 'little'))

            self.socket.sendall(bytes(frame))
            response = self.socket.recv(1024)

            if len(response) >= 8 and response[1] == 0x06:
                print(f"   ✅ LED控制成功!")
                return True

        except Exception as e:
            print(f"   ❌ LED控制失败: {e}")

        return False

    def auto_test(self):
        """自动化测试流程"""
        print(f"\n{'='*70}")
        print(f"🚀 开始自动化测试")
        print(f"{'='*70}")

        # 1. 查找NFC寄存器
        print(f"\n步骤1/3: 查找NFC数据寄存器")
        result = self.find_nfc_registers()

        nfc_regs = result['nfc_candidates']
        status_regs = result['status']

        print(f"\n📊 扫描结果:")
        print(f"   - 状态寄存器: {len(status_regs)} 个")
        print(f"   - NFC候选寄存器: {len(nfc_regs)} 个")

        if nfc_regs:
            print(f"\n🎯 NFC数据寄存器:")
            for reg in nfc_regs[:5]:
                print(f"   地址 0x{reg['address']:04X}: {reg['value']} (0x{reg['raw']})")

        # 2. 尝试读取NFC卡（轮询NFC寄存器）
        print(f"\n步骤2/3: 尝试读取NFC卡 (10秒)")
        print(f"   请在读写器上放置NFC卡片...")

        start_time = time.time()
        timeout = 10
        card_found = False

        while time.time() - start_time < timeout:
            if nfc_regs:
                # 读取第一个NFC候选寄存器
                reg_addr = nfc_regs[0]['address']
                result = self.read_registers(reg_addr, 1)

                if result['success'] and result['data']:
                    current_val = int.from_bytes(result['data'], 'big')
                    if current_val != nfc_regs[0]['value']:
                        print(f"\n   🎯 检测到NFC卡!")
                        print(f"   新UID: {current_val} (0x{result['data'].hex().upper()})")
                        card_found = True
                        break

            time.sleep(0.5)

        if not card_found:
            print(f"\n   ⏱️  未检测到NFC卡 (超时)")

        # 3. 测试控制功能
        print(f"\n步骤3/3: 测试控制功能")

        if status_regs:
            # 尝试控制LED/蜂鸣器
            test_addr = status_regs[0]['address']
            self.test_led_control(test_addr)

        # 总结
        print(f"\n{'='*70}")
        print(f"📋 测试总结")
        print(f"{'='*70}")
        print(f"✅ 扫描到 {len(result['all'])} 个有效寄存器")
        print(f"✅ 找到 {len(nfc_regs)} 个NFC候选寄存器")
        print(f"✅ 找到 {len(status_regs)} 个状态寄存器")

        if nfc_regs:
            print(f"\n💡 建议:")
            print(f"   - NFC UID存储在: 0x{nfc_regs[0]['address']:04X}")
            print(f"   - 监控此寄存器的变化来检测NFC卡")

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
    try:
        auto = AutoModbusNFC()

        if not auto.connect():
            print("\n❌ 无法连接，请检查:")
            print("   1. 边缘网关是否开机")
            print("   2. ping 192.168.0.253")
            print("   3. 端口1030是否正确")
            return

        # 自动化测试
        auto.auto_test()

        # 保持连接等待手动命令
        print(f"\n{'='*70}")
        print(f"💡 进入手动模式")
        print(f"{'='*70}")
        print(f"\n可用命令:")
        print(f"  read <地址>  - 读寄存器 (例: read 0)")
        print(f"  scan         - 扫描寄存器 (0-63)")
        print(f"  quit          - 退出")

        while True:
            try:
                cmd = input(f"\n命令> ").strip().lower()

                if not cmd or cmd == 'quit':
                    break

                elif cmd == 'scan':
                    auto.scan_registers(0, 63)

                elif cmd.startswith('read '):
                    try:
                        addr = int(cmd.split()[1], 16 if '0x' in cmd else 10)
                        result = auto.read_registers(addr, 1)
                        if result['success']:
                            val = int.from_bytes(result['data'], 'big')
                            print(f"   ✅ 寄存器 0x{addr:04X}: {val}")
                        else:
                            err = result.get('error', 'unknown')
                            print(f"   ❌ 读取失败: {err}")
                    except:
                        print(f"   ❌ 无效命令格式")

                else:
                    print(f"   ❌ 未知命令")

            except KeyboardInterrupt:
                print(f"\n")
                break

        auto.disconnect()

    except KeyboardInterrupt:
        print(f"\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")


if __name__ == "__main__":
    main()
