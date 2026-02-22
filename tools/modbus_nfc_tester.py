#!/usr/bin/env python3
"""
Modbus RTU NFC测试工具

通过TCP连接到边缘网关，使用Modbus RTU协议与RFID读卡器通信
"""

import socket
import threading
import time
from datetime import datetime
from typing import Optional, Callable

# 边缘网关配置
GATEWAY_HOST = '192.168.0.253'
GATEWAY_PORT = 1030

class ModbusRTUClient:
    """Modbus RTU客户端"""

    def __init__(self, host: str = GATEWAY_HOST, port: int = GATEWAY_PORT):
        self.host = host
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.connected = False
        self.receive_thread: Optional[threading.Thread] = None
        self.running = False
        self.data_callback: Optional[Callable] = None

        # 统计信息
        self.stats = {
            'connected_at': None,
            'bytes_received': 0,
            'frames_received': 0,
            'connection_count': 0
        }

    def connect(self, retry_interval: int = 5) -> bool:
        """连接到边缘网关"""
        while True:
            try:
                print(f"\n📡 正在连接到边缘网关 {self.host}:{self.port}...")
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.settimeout(10)
                self.socket.connect((self.host, self.port))

                self.connected = True
                self.running = True
                self.stats['connection_count'] += 1
                self.stats['connected_at'] = datetime.now()

                print(f"✅ 成功连接!")
                print(f"   远程地址: {self.socket.getpeername()}")
                print(f"   连接时间: {self.stats['connected_at'].strftime('%Y-%m-%d %H:%M:%S')}")

                # 启动接收线程
                self.receive_thread = threading.Thread(target=self._receive_loop, daemon=True)
                self.receive_thread.start()

                return True

            except socket.timeout:
                print(f"❌ 连接超时! {retry_interval}秒后重连...")
                time.sleep(retry_interval)
            except ConnectionRefusedError:
                print(f"❌ 连接被拒绝! {retry_interval}秒后重连...")
                time.sleep(retry_interval)
            except Exception as e:
                print(f"❌ 连接失败: {e}")
                time.sleep(retry_interval)

    def disconnect(self):
        """断开连接"""
        print(f"\n🔌 断开连接...")
        self.running = False
        self.connected = False
        if self.socket:
            self.socket.close()
        print(f"✅ 已断开")

    def _receive_loop(self):
        """接收数据循环"""
        while self.running and self.connected:
            try:
                data = self.socket.recv(1024)
                if not data:
                    print(f"\n⚠️ 连接已关闭!")
                    self.connected = False
                    break

                self.stats['bytes_received'] += len(data)
                self._process_modbus_frame(data)

            except socket.timeout:
                continue
            except Exception as e:
                print(f"\n❌ 接收错误: {e}")
                self.connected = False
                break

    def _process_modbus_frame(self, data: bytes):
        """处理Modbus RTU帧"""
        self.stats['frames_received'] += 1

        print(f"\n📨 收到数据帧 [{self.stats['frames_received']}]")
        print(f"   原始数据: {data.hex().upper()}")
        print(f"   长度: {len(data)}字节")

        if len(data) < 4:
            print(f"   ⚠️ 帧长度不足")
            return

        # 解析Modbus RTU帧
        slave_addr = data[0]
        function_code = data[1]

        print(f"   解析结果:")
        print(f"   - 从站地址: 0x{slave_addr:02X} ({slave_addr})")
        print(f"   - 功能码: 0x{function_code:02X}")

        # 处理响应
        if function_code & 0x80:
            # 异常响应
            exception_code = data[2]
            exception_msgs = {
                0x01: "非法功能码",
                0x02: "非法数据地址",
                0x03: "非法数据值",
                0x04: "从站设备故障"
            }
            msg = exception_msgs.get(exception_code, f"未知错误(0x{exception_code:02X})")
            print(f"   - 异常: {msg}")

        elif function_code == 0x03:
            # 读保持寄存器响应
            byte_count = data[2]
            register_data = data[3:3 + byte_count]

            print(f"   - 字节数: {byte_count}")
            print(f"   - 寄存器数据: {register_data.hex().upper()}")

            # 解析为16位寄存器值（小端序）
            registers = []
            for i in range(0, len(register_data), 2):
                value = int.from_bytes(register_data[i:i + 2], 'big')
                registers.append(value)

            if registers:
                print(f"\n📊 寄存器值:")
                for i, val in enumerate(registers):
                    print(f"   寄存器[{i}]: {val} (0x{val:04X})")

        elif function_code == 0x04:
            # 读输入寄存器响应
            byte_count = data[2]
            register_data = data[3:3 + byte_count]
            print(f"   - 字节数: {byte_count}")
            print(f"   - 数据: {register_data.hex().upper()}")

        # 验证CRC
        received_crc = int.from_bytes(data[-2:], 'little')
        calculated_crc = self._calculate_crc(data[:-2])

        if received_crc == calculated_crc:
            print(f"   - CRC校验: ✅ 通过 (0x{received_crc:04X})")
        else:
            print(f"   - CRC校验: ❌ 失败 (接收: 0x{received_crc:04X}, 计算: 0x{calculated_crc:04X})")

    def send_modbus_command(self, slave_addr: int, function_code: int,
                            data: bytes = b'') -> bool:
        """
        发送Modbus RTU命令

        Args:
            slave_addr: 从站地址
            function_code: 功能码
            data: 命令数据

        Returns:
            bool: 发送是否成功
        """
        if not self.connected:
            print(f"❌ 未连接!")
            return False

        try:
            # 构建Modbus RTU帧
            frame = bytearray()
            frame.append(slave_addr)
            frame.append(function_code)
            frame.extend(data)

            # 计算CRC
            crc = self._calculate_crc(bytes(frame))
            frame.extend(crc.to_bytes(2, 'little'))

            # 发送
            self.socket.sendall(bytes(frame))

            print(f"\n📤 发送Modbus命令:")
            print(f"   从站地址: 0x{slave_addr:02X} ({slave_addr})")
            print(f"   功能码: 0x{function_code:02X}")
            print(f"   数据: {data.hex().upper() if data else '(无)'}")
            print(f"   CRC: 0x{crc:04X}")
            print(f"   完整帧: {frame.hex().upper()}")

            return True

        except Exception as e:
            print(f"❌ 发送失败: {e}")
            return False

    def read_holding_registers(self, slave_addr: int, start_addr: int,
                              count: int) -> bool:
        """
        读保持寄存器 (功能码 0x03)

        Args:
            slave_addr: 从站地址
            start_addr: 起始地址
            count: 寄存器数量
        """
        data = bytearray()
        data.extend(start_addr.to_bytes(2, 'big'))
        data.extend(count.to_bytes(2, 'big'))

        return self.send_modbus_command(slave_addr, 0x03, bytes(data))

    def read_input_registers(self, slave_addr: int, start_addr: int,
                            count: int) -> bool:
        """
        读输入寄存器 (功能码 0x04)

        Args:
            slave_addr: 从站地址
            start_addr: 起始地址
            count: 寄存器数量
        """
        data = bytearray()
        data.extend(start_addr.to_bytes(2, 'big'))
        data.extend(count.to_bytes(2, 'big'))

        return self.send_modbus_command(slave_addr, 0x04, bytes(data))

    def _calculate_crc(self, data: bytes) -> int:
        """
        计算CRC16-MODBUS校验码

        Args:
            data: 待校验的数据

        Returns:
            int: 16位CRC校验码
        """
        crc = 0xFFFF

        for byte in data:
            crc ^= byte
            for _ in range(8):
                if crc & 0x0001:
                    crc = (crc >> 1) ^ 0xA001
                else:
                    crc >>= 1

        return crc

    def print_statistics(self):
        """打印统计信息"""
        print(f"\n📊 连接统计:")
        print(f"   - 连接时间: {self.stats['connected_at']}")
        print(f"   - 接收字节: {self.stats['bytes_received']}")
        print(f"   - 接收帧数: {self.stats['frames_received']}")


def main():
    """主函数"""
    print("\n🎯 Modbus RTU NFC测试工具")
    print(f"边缘网关: {GATEWAY_HOST}:{GATEWAY_PORT}")
    print("-" * 60)

    # 创建客户端
    client = ModbusRTUClient()

    # 连接
    if not client.connect():
        return

    print(f"\n📋 命令菜单:")
    print(f"   1. 读保持寄存器 (0x03)")
    print(f"   2. 读输入寄存器 (0x04)")
    print(f"   3. 快速状态查询")
    print(f"   4. 查看统计")
    print(f"   0. 退出")

    # 命令循环
    while client.connected:
        try:
            choice = input(f"\n请输入命令: ").strip()

            if choice == '0':
                break

            elif choice == '1':
                # 读保持寄存器
                slave_addr = int(input(f"从站地址 (1-255, 默认251): ").strip() or '251')
                start_addr = int(input(f"起始地址 (十进制, 默认64): ").strip() or '64')
                count = int(input(f"寄存器数量 (默认8): ").strip() or '8')
                client.read_holding_registers(slave_addr, start_addr, count)

            elif choice == '2':
                # 读输入寄存器
                slave_addr = int(input(f"从站地址 (1-255, 默认251): ").strip() or '251')
                start_addr = int(input(f"起始地址 (十进制): ").strip())
                count = int(input(f"寄存器数量: ").strip())
                client.read_input_registers(slave_addr, start_addr, count)

            elif choice == '3':
                # 快速状态查询（您提到的命令）
                # FB 03 00 40 00 08 51 B1
                client.read_holding_registers(0xFB, 0x0040, 8)

            elif choice == '4':
                client.print_statistics()

            else:
                print(f"❌ 无效命令!")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ 错误: {e}")

    client.disconnect()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n👋 程序退出!")
