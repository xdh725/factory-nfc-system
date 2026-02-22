#!/usr/bin/env python3
"""
工厂NFC系统 - TCP客户端（连接边缘网关）

功能：
- 连接到边缘网关(192.168.0.253:1030)
- 接收RS485数据帧
- 解析NFC读卡数据
- 发送控制命令（LED、蜂鸣器等）
"""

import socket
import threading
import time
import json
from datetime import datetime
from typing import Callable, Optional

# 边缘网关配置（TCP Server模式）
GATEWAY_HOST = '192.168.0.253'  # 边缘网关IP
GATEWAY_PORT = 1030             # 边缘网关监听端口

class TCPNFCClient:
    """TCP客户端 - 连接到边缘网关"""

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
        """
        连接到边缘网关

        Args:
            retry_interval: 重连间隔(秒)

        Returns:
            bool: 连接是否成功
        """
        while True:
            try:
                print(f"\n📡 正在连接到边缘网关 {self.host}:{self.port}...")

                # 创建TCP套接字
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.settimeout(10)  # 10秒超时

                # 连接到网关
                self.socket.connect((self.host, self.port))

                self.connected = True
                self.running = True
                self.stats['connection_count'] += 1
                self.stats['connected_at'] = datetime.now()

                print(f"✅ 成功连接到边缘网关!")
                print(f"   本地地址: {self.socket.getsockname()}")
                print(f"   远程地址: {self.socket.getpeername()}")
                print(f"   连接时间: {self.stats['connected_at'].strftime('%Y-%m-%d %H:%M:%S')}")

                # 启动接收线程
                self.receive_thread = threading.Thread(target=self._receive_loop, daemon=True)
                self.receive_thread.start()

                return True

            except socket.timeout:
                print(f"❌ 连接超时! 请检查:")
                print(f"   1. 边缘网关({self.host})是否开机")
                print(f"   2. 网络连接是否正常")
                print(f"   3. 端口{self.port}是否正确")
                print(f"\n⏳ {retry_interval}秒后重连...")
                time.sleep(retry_interval)

            except ConnectionRefusedError:
                print(f"❌ 连接被拒绝! 边缘网关可能未在端口{self.port}上监听")
                print(f"⏳ {retry_interval}秒后重连...")
                time.sleep(retry_interval)

            except Exception as e:
                print(f"❌ 连接失败: {e}")
                print(f"⏳ {retry_interval}秒后重连...")
                time.sleep(retry_interval)

    def disconnect(self):
        """断开连接"""
        print(f"\n🔌 断开连接...")
        self.running = False
        self.connected = False

        if self.socket:
            try:
                self.socket.close()
            except:
                pass

        print(f"✅ 已断开连接")

    def _receive_loop(self):
        """接收数据循环"""
        buffer = bytearray()

        while self.running and self.connected:
            try:
                # 接收数据
                data = self.socket.recv(4096)
                if not data:
                    print(f"\n⚠️  连接已关闭!")
                    self.connected = False
                    break

                # 更新统计
                self.stats['bytes_received'] += len(data)

                # 处理接收到的数据
                buffer.extend(data)

                # 查找完整的数据帧（0xAA开头，0x55结尾）
                while True:
                    # 查找帧头
                    frame_start = buffer.find(0xAA)
                    if frame_start == -1:
                        buffer.clear()
                        break

                    # 删除帧头之前的数据
                    if frame_start > 0:
                        del buffer[:frame_start]

                    # 检查是否有足够的数据（最小帧长度：7字节）
                    if len(buffer) < 7:
                        break

                    # 查找帧尾
                    frame_end = buffer.find(0x55, 1)
                    if frame_end == -1:
                        break

                    # 提取完整帧
                    frame = bytes(buffer[:frame_end + 1])
                    del buffer[:frame_end + 1]

                    # 处理数据帧
                    self._process_frame(frame)

            except socket.timeout:
                continue
            except Exception as e:
                print(f"\n❌ 接收数据错误: {e}")
                self.connected = False
                break

    def _process_frame(self, frame: bytes):
        """
        处理RS485数据帧

        Args:
            frame: 完整的RS485帧 (0xAA...0x55)
        """
        self.stats['frames_received'] += 1

        # 打印原始帧（十六进制）
        frame_hex = frame.hex().upper()
        print(f"\n📨 收到数据帧 [{self.stats['frames_received']}]")
        print(f"   原始数据: {frame_hex}")

        # 解析帧结构
        if len(frame) < 7:
            print(f"   ⚠️  帧长度不足: {len(frame)}字节")
            return

        # 解析各个字段
        frame_header = frame[0]
        address = frame[1]
        command = frame[2]
        length = frame[3]

        # 检查数据长度
        if len(frame) < 5 + length:
            print(f"   ⚠️  数据长度不匹配")
            return

        data = frame[4:4 + length]
        crc_received = int.from_bytes(frame[4 + length:6 + length], 'little')
        frame_tail = frame[6 + length]

        # 打印解析结果
        print(f"   解析结果:")
        print(f"   - 帧头: 0x{frame_header:02X}")
        print(f"   - 地址: 0x{address:02X} ({address})")
        print(f"   - 命令: 0x{command:02X}")
        print(f"   - 长度: {length}")
        print(f"   - 数据: {data.hex().upper() if data else '(无)'}")
        print(f"   - 校验: 0x{crc_received:04X}")
        print(f"   - 帧尾: 0x{frame_tail:02X}")

        # 如果是读卡响应命令 (0x02)
        if command == 0x02:
            if length > 0:
                uid = data.hex().upper()
                print(f"\n🎯 NFC标签检测到!")
                print(f"   UID: {uid}")
                print(f"   长度: {length}字节")

                # 调用回调函数
                if self.data_callback:
                    self.data_callback({
                        'type': 'card_read',
                        'reader_address': address,
                        'uid': uid,
                        'uid_length': length,
                        'timestamp': datetime.now().isoformat()
                    })

        # 如果是状态响应命令 (0x04)
        elif command == 0x04:
            if length >= 5:
                status = data[0]
                rssi = data[1]
                temp = data[2] - 40  # 转换为实际温度
                voltage = int.from_bytes(data[3:5], 'little') / 1000  # 转换为伏特

                print(f"\n📊 设备状态:")
                print(f"   - 状态码: {status}")
                print(f"   - 信号强度: {rssi}%")
                print(f"   - 温度: {temp}°C")
                print(f"   - 电压: {voltage}V")

    def send_command(self, address: int, command: int, data: bytes = b'') -> bool:
        """
        发送命令到读卡器

        Args:
            address: 读卡器地址
            command: 命令码
            data: 命令数据

        Returns:
            bool: 发送是否成功
        """
        if not self.connected:
            print(f"❌ 未连接到网关!")
            return False

        try:
            # 构建RS485帧
            frame = bytearray()
            frame.append(0xAA)                      # 帧头
            frame.append(address)                   # 地址
            frame.append(command)                   # 命令
            frame.append(len(data))                 # 长度
            frame.extend(data)                      # 数据

            # 计算CRC16
            crc = self._calculate_crc(frame[1:])    # 不包含帧头
            frame.extend(crc.to_bytes(2, 'little')) # 小端序
            frame.append(0x55)                      # 帧尾

            # 发送帧
            self.socket.sendall(bytes(frame))

            print(f"\n📤 发送命令:")
            print(f"   地址: 0x{address:02X}")
            print(f"   命令: 0x{command:02X}")
            print(f"   数据: {data.hex().upper() if data else '(无)'}")
            print(f"   完整帧: {frame.hex().upper()}")

            return True

        except Exception as e:
            print(f"❌ 发送命令失败: {e}")
            return False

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

    def set_data_callback(self, callback: Callable):
        """
        设置数据接收回调函数

        Args:
            callback: 回调函数，接收字典参数
        """
        self.data_callback = callback

    def print_statistics(self):
        """打印统计信息"""
        print(f"\n📊 连接统计:")
        print(f"   - 连接时间: {self.stats['connected_at']}")
        if self.stats['connected_at']:
            duration = datetime.now() - self.stats['connected_at']
            print(f"   - 持续时长: {duration}")
        print(f"   - 接收字节: {self.stats['bytes_received']}")
        print(f"   - 接收帧数: {self.stats['frames_received']}")
        print(f"   - 连接次数: {self.stats['connection_count']}")


def main():
    """主函数 - 交互式命令行界面"""

    print(f"\n🎯 工厂NFC系统 - TCP客户端模式")
    print(f"边缘网关: {GATEWAY_HOST}:{GATEWAY_PORT}")
    print(f"提示: 确保边缘网关({GATEWAY_HOST})在端口{GATEWAY_PORT}上监听")
    print("-" * 60)

    # 创建客户端
    client = TCPNFCClient()

    # 设置数据回调
    def on_data_received(data):
        """数据接收回调"""
        print(f"\n🔔 数据回调触发:")
        print(json.dumps(data, indent=2, ensure_ascii=False))

    client.set_data_callback(on_data_received)

    # 连接到网关
    if not client.connect():
        print(f"❌ 无法连接到边缘网关!")
        return

    # 命令菜单
    print(f"\n📋 命令菜单:")
    print(f"   1. 查询设备状态")
    print(f"   2. 读取NFC卡")
    print(f"   3. 控制LED")
    print(f"   4. 控制蜂鸣器")
    print(f"   5. 查看统计信息")
    print(f"   0. 退出")

    # 命令循环
    while client.connected:
        try:
            choice = input(f"\n请输入命令 (0-5): ").strip()

            if choice == '0':
                print(f"👋 退出程序...")
                break

            elif choice == '1':
                # 查询设备状态
                address = int(input(f"请输入读卡器地址 (1-255, 默认1): ").strip() or '1')
                client.send_command(address, 0x03, b'')

            elif choice == '2':
                # 读取NFC卡
                address = int(input(f"请输入读卡器地址 (1-255, 默认1): ").strip() or '1')
                timeout = int(input(f"请输入超时时间(秒, 默认10): ").strip() or '10')
                client.send_command(address, 0x01, bytes([timeout]))

            elif choice == '3':
                # 控制LED
                address = int(input(f"请输入读卡器地址 (1-255, 默认1): ").strip() or '1')
                print(f"LED模式:")
                print(f"  0=熄灭  1=红灯  2=绿灯  3=黄灯")
                print(f"  4=闪烁  5=呼吸")
                mode = int(input(f"请选择模式 (0-5): ").strip())
                duration = int(input(f"持续时间(×10ms, 默认50): ").strip() or '50')
                client.send_command(address, 0x07, bytes([mode, duration]))

            elif choice == '4':
                # 控制蜂鸣器
                address = int(input(f"请输入读卡器地址 (1-255, 默认1): ").strip() or '1')
                print(f"蜂鸣器模式:")
                print(f"  0=静音  1=短滴  2=长滴  3=连续")
                mode = int(input(f"请选择模式 (0-3): ").strip())
                duration = int(input(f"持续时间(×10ms, 模式3有效): ").strip() or '10')
                client.send_command(address, 0x08, bytes([mode, duration]))

            elif choice == '5':
                # 查看统计
                client.print_statistics()

            else:
                print(f"❌ 无效的命令!")

        except KeyboardInterrupt:
            print(f"\n\n👋 用户中断，退出程序...")
            break
        except Exception as e:
            print(f"❌ 命令执行错误: {e}")

    # 断开连接
    client.disconnect()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n👋 程序已退出!")
