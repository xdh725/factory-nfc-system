#!/usr/bin/env python3
"""
NFC 设备 TCP 测试（经 GE 串口服务器）

通过 TCP 连接 GE 串口服务器 (192.168.0.253:1030)，透传 Modbus RTU 与 NFC 读写器通信。
用法与串口版一致：-c 测连接，-r 读地址 64，write <hex> 写地址 64。

注意：若 GE 配置中开启了「Modbus 主动轮询」，可能只推送轮询结果（JSON），
不会透传本脚本发出的 Modbus 指令。请关闭「Modbus 主动轮询」使用纯透传后再测。
"""

import argparse
import socket
import sys
import time
from datetime import datetime

# GE 串口服务器（与网络调试助手连接一致）
DEFAULT_HOST = '192.168.0.253'
DEFAULT_PORT = 1030
DEFAULT_SLAVE_ADDR = 10
REG_ADDR_64 = 64
REG_COUNT = 8


def calculate_crc_modbus(data: bytes) -> int:
    """CRC16-MODBUS"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc


def append_crc_modbus(frame: bytearray) -> None:
    """追加 CRC（低字节在前）"""
    crc = calculate_crc_modbus(bytes(frame))
    frame.extend(crc.to_bytes(2, 'little'))


def find_modbus_response(data: bytes, slave_addr: int) -> bytes:
    """从接收缓冲中提取一条 Modbus RTU 响应（可能混有 JSON 等）。"""
    if len(data) < 5:
        return b''
    i = 0
    while i <= len(data) - 5:
        if data[i] != slave_addr:
            i += 1
            continue
        fc = data[i + 1]
        if fc == 0x03:  # 读响应
            if i + 3 <= len(data):
                n = data[i + 2]
                total = 3 + n + 2  # 地址+功能码+字节数+数据+CRC
                if i + total <= len(data):
                    return data[i:i + total]
            i += 1
        elif fc == 0x10:  # 写响应
            if i + 8 <= len(data):  # 最小写响应 8 字节
                return data[i:i + 8]
            i += 1
        elif fc & 0x80:  # 异常
            if i + 5 <= len(data):
                return data[i:i + 5]
            i += 1
        else:
            i += 1
    return b''


def tcp_send_recv(sock: socket.socket, frame: bytes, slave_addr: int, timeout: float = 2.0) -> bytes:
    """发送一帧，接收并从中提取 Modbus 响应（兼容 GE 主动轮询混发 JSON）"""
    sock.settimeout(timeout)
    sock.sendall(frame)
    time.sleep(0.15)
    buf = b''
    try:
        for _ in range(20):
            chunk = sock.recv(512)
            if not chunk:
                break
            buf += chunk
            out = find_modbus_response(buf, slave_addr)
            if out:
                return out
            if len(buf) > 1024:
                buf = buf[-256:]
    except socket.timeout:
        pass
    return find_modbus_response(buf, slave_addr)


def main():
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

    parser = argparse.ArgumentParser(description='NFC TCP 测试（GE 串口服务器 192.168.0.253:1030）')
    parser.add_argument('-H', '--host', default=DEFAULT_HOST, help=f'GE 服务器 IP（默认 {DEFAULT_HOST}）')
    parser.add_argument('-P', '--port', type=int, default=DEFAULT_PORT, help=f'端口（默认 {DEFAULT_PORT}）')
    parser.add_argument('-a', '--addr', type=int, default=DEFAULT_SLAVE_ADDR, help=f'NFC 设备地址（默认 {DEFAULT_SLAVE_ADDR}）')
    parser.add_argument('-c', '--connection', action='store_true', help='仅测试连接（读 0xD000）')
    parser.add_argument('-r', '--read', action='store_true', help='仅读地址 64，长度 8，编码 ASC')
    parser.add_argument('write_mode', nargs='?', choices=['write', 'w'], help='写操作')
    parser.add_argument('hex_data', nargs='?', help='写数据：16 字节十六进制，如 313638...')
    args = parser.parse_args()

    host = args.host
    port = args.port
    slave = args.addr

    print('\n' + '=' * 60)
    print('NFC 设备 TCP 测试（GE 串口服务器）')
    print('=' * 60)
    print(f'时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'服务器: {host}:{port}  设备地址: {slave} (0x{slave:02X})')

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect((host, port))
        print('TCP 连接成功')
    except Exception as e:
        print(f'连接失败: {e}')
        return 1

    try:
        # 写操作：地址 64，写入 hex_data
        if args.write_mode and args.hex_data:
            try:
                raw = args.hex_data.replace(' ', '')[:32]
                payload = bytes.fromhex(raw).ljust(16, b'\x00')[:16]
            except Exception:
                print('十六进制数据格式错误，示例: 31000000000000000000000000000000')
                return 1
            print('\n--- 写存储 (地址 64, 长度 8, 编码 ASC) ---')
            print(f'数据: {payload.hex().upper()}  ASC: {repr(payload.decode("ascii", errors="replace").rstrip(chr(0)))}')
            frame = bytearray()
            frame.append(slave)
            frame.append(0x10)
            frame.extend(REG_ADDR_64.to_bytes(2, 'big'))
            frame.extend(REG_COUNT.to_bytes(2, 'big'))
            frame.append(16)
            frame.extend(payload)
            append_crc_modbus(frame)
            print(f'发送: {" ".join(f"{b:02X}" for b in frame)}')
            resp = tcp_send_recv(sock, bytes(frame), slave)
            print(f'返回: {" ".join(f"{b:02X}" for b in resp) if resp else "(无)"}')
            if len(resp) >= 6 and resp[0] == slave and resp[1] == 0x10:
                print('写入成功')
            else:
                print('写入失败')
            print('=' * 60)
            return 0

        # 仅读：地址 64，长度 8
        if args.read:
            print('\n--- 读存储 (地址 64, 长度 8, 编码 ASC) ---')
            frame = bytearray()
            frame.append(slave)
            frame.append(0x03)
            frame.extend(REG_ADDR_64.to_bytes(2, 'big'))
            frame.extend(REG_COUNT.to_bytes(2, 'big'))
            append_crc_modbus(frame)
            print(f'发送: {" ".join(f"{b:02X}" for b in frame)}')
            resp = tcp_send_recv(sock, bytes(frame), slave)
            print(f'返回: {" ".join(f"{b:02X}" for b in resp) if resp else "(无)"}')
            if len(resp) >= 5 and resp[0] == slave and resp[1] == 0x03:
                n = resp[2]
                data = resp[3:3 + n]
                print(f'数据 ({n} 字节): {data.hex().upper()}')
                try:
                    asc = data.decode('ascii', errors='replace').rstrip('\x00')
                    print(f'ASC 解码: {repr(asc)}')
                except Exception:
                    pass
            else:
                print('读失败或无响应')
            print('=' * 60)
            return 0

        # 连接测试：读 0xD000，1 寄存器
        if args.connection:
            print('\n--- 连接测试（读 0xD000）---')
            frame = bytearray()
            frame.append(slave)
            frame.append(0x03)
            frame.extend((0xD000).to_bytes(2, 'big'))
            frame.extend((1).to_bytes(2, 'big'))
            append_crc_modbus(frame)
            print(f'发送: {" ".join(f"{b:02X}" for b in frame)}')
            resp = tcp_send_recv(sock, bytes(frame), slave)
            print(f'返回: {" ".join(f"{b:02X}" for b in resp) if resp else "(无)"}')
            if len(resp) >= 5 and resp[0] == slave and resp[1] == 0x03 and resp[2] >= 2:
                dev_addr = resp[3]
                print(f'连接正常，设备地址: {dev_addr} (0x{dev_addr:02X})')
            else:
                print('未收到 Modbus 响应。若 GE 已开启「Modbus 主动轮询」，请关闭后使用透传，或先试 -r 读地址 64。')
            print('=' * 60)
            return 0

        # 默认：连接测试 + 读地址 64
        print('\n--- 连接测试 ---')
        frame = bytearray()
        frame.append(slave)
        frame.append(0x03)
        frame.extend((0xD000).to_bytes(2, 'big'))
        frame.extend((1).to_bytes(2, 'big'))
        append_crc_modbus(frame)
        resp = tcp_send_recv(sock, bytes(frame), slave)
        if len(resp) < 5 or resp[0] != slave or resp[1] != 0x03:
            print('连接测试无响应')
            return 1
        print('连接正常')
        time.sleep(0.2)

        print('\n--- 读存储 (地址 64, 长度 8) ---')
        frame = bytearray()
        frame.append(slave)
        frame.append(0x03)
        frame.extend(REG_ADDR_64.to_bytes(2, 'big'))
        frame.extend(REG_COUNT.to_bytes(2, 'big'))
        append_crc_modbus(frame)
        print(f'发送: {" ".join(f"{b:02X}" for b in frame)}')
        resp = tcp_send_recv(sock, bytes(frame), slave)
        print(f'返回: {" ".join(f"{b:02X}" for b in resp) if resp else "(无)"}')
        if len(resp) >= 5 and resp[0] == slave and resp[1] == 0x03:
            data = resp[3:3 + resp[2]]
            print(f'数据: {data.hex().upper()}  ASC: {repr(data.decode("ascii", errors="replace").rstrip(chr(0)))}')
        else:
            print('读失败')
        print('=' * 60)

    finally:
        sock.close()

    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('\n用户中断')
        sys.exit(130)
    except Exception as e:
        print(f'错误: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)
