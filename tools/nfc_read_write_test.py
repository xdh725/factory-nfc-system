#!/usr/bin/env python3
"""
NFC 设备读写测试工具

基于 MODBUS 设备规范 v1.5，通过 RS485 测试 NFC 读卡器的：
- 读 UID（0xB000）
- 读 Mifare 块（如块4 @ 0x0040）
- 写 Mifare 块（功能码 0x10）
- 可选：设置扇区密钥后再写

默认：设备地址 0xF8，波特率 115200。
可与 MODBUS 演示程序保持一致：例如 --port COM3 --baud 9600 --addr 10
"""

import argparse
import serial
import time
import sys
from datetime import datetime

# Windows 控制台 GBK 兼容：避免 emoji 导致 UnicodeEncodeError
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 默认参数（与协议文档一致；演示程序常用 9600、地址 10）
DEFAULT_SLAVE_ADDR = 0xF8
DEFAULT_BAUDRATE = 115200
REG_UID = 0xB000
REG_MIFARE_BLOCK_BASE = 0x0040   # 块4 = 16 字节 = 8 个寄存器
REG_SECTOR1_KEY = 0x3EC6         # 扇区1密钥地址（6 字节 = 3 个 Word）
REG_KEY_TYPE_0_3 = 0x3FB0        # 扇区 0–3 密钥类型（KEYA=0x60）
DEFAULT_KEY = bytes([0xFF] * 6)  # 出厂默认密钥


def calculate_crc_modbus(data: bytes) -> int:
    """计算 CRC16-MODBUS"""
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
    """追加 CRC 到帧。设备期望 CRC 低字节在前（与标准 Modbus RTU 一致）。"""
    crc = calculate_crc_modbus(bytes(frame))
    frame.extend(crc.to_bytes(2, 'little'))


def find_serial_port():
    """自动查找 USB/串口设备"""
    import serial.tools.list_ports
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        if 'usb' in (p.device or '').lower() or 'serial' in (p.device or '').lower():
            return p.device
    return ports[0].device if ports else None


def open_serial(port=None, baudrate=DEFAULT_BAUDRATE):
    """打开串口"""
    port = port or find_serial_port()
    if not port:
        print("❌ 未找到串口设备")
        return None
    try:
        ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=2,
            write_timeout=2,
        )
        ser.reset_input_buffer()
        ser.reset_output_buffer()
        return ser
    except Exception as e:
        print(f"❌ 打开串口失败: {e}")
        return None


def send_modbus(ser, frame: bytes) -> bytes:
    """发送 Modbus 帧并返回响应（空表示超时/无响应）"""
    ser.reset_input_buffer()
    ser.write(frame)
    time.sleep(0.05)
    response = ser.read(256)
    return response


def read_holding_registers(ser, slave_addr: int, start_addr: int, count: int):
    """
    读保持寄存器 (功能码 0x03)。
    返回 (成功, 数据字节)；失败时数据为空。
    """
    frame = bytearray()
    frame.append(slave_addr)
    frame.append(0x03)
    frame.extend(start_addr.to_bytes(2, 'big'))
    frame.extend(count.to_bytes(2, 'big'))
    append_crc_modbus(frame)

    resp = send_modbus(ser, bytes(frame))
    if len(resp) < 5:
        return False, b''
    if resp[0] != slave_addr:
        return False, b''
    if resp[1] & 0x80:
        return False, b''  # 异常响应
    if resp[1] != 0x03:
        return False, b''
    byte_count = resp[2]
    data = resp[3:3 + byte_count]
    # 简单 CRC 校验
    recv_crc = int.from_bytes(resp[-2:], 'big')
    calc_crc = calculate_crc_modbus(resp[:-2])
    if recv_crc != calc_crc:
        return False, b''
    return True, data


def write_multiple_registers(ser, slave_addr: int, start_addr: int, data: bytes) -> bool:
    """
    写多个保持寄存器 (功能码 0x10)。
    data 长度为偶数，按字节写入，每 2 字节为一个寄存器。
    返回是否成功。
    """
    if len(data) % 2 != 0:
        return False
    reg_count = len(data) // 2
    frame = bytearray()
    frame.append(slave_addr)
    frame.append(0x10)
    frame.extend(start_addr.to_bytes(2, 'big'))
    frame.extend(reg_count.to_bytes(2, 'big'))
    frame.append(len(data))
    frame.extend(data)
    append_crc_modbus(frame)

    resp = send_modbus(ser, bytes(frame))
    if len(resp) < 6:
        return False
    if resp[0] != slave_addr:
        return False
    if resp[1] & 0x80:
        return False  # 异常
    if resp[1] != 0x10:
        return False
    return True


def set_sector_key(ser, slave_addr: int, key: bytes) -> bool:
    """设置扇区1密钥为 key（6 字节），用于 Mifare 块 4（扇区1）。"""
    if len(key) != 6:
        return False
    return write_multiple_registers(ser, slave_addr, REG_SECTOR1_KEY, key)


def set_key_type_keya(ser, slave_addr: int) -> bool:
    """设置扇区 0–3 密钥类型为 KEYA。"""
    # 0x3FB0 写 2 个寄存器，4 字节：60 60 60 60
    return write_multiple_registers(ser, slave_addr, REG_KEY_TYPE_0_3, bytes([0x60, 0x60, 0x60, 0x60]))


def write_single_register(ser, slave_addr: int, reg_addr: int, value: int) -> bool:
    """写单个寄存器 (功能码 0x06)，返回是否成功。"""
    frame = bytearray()
    frame.append(slave_addr)
    frame.append(0x06)
    frame.extend(reg_addr.to_bytes(2, 'big'))
    frame.extend(value.to_bytes(2, 'big'))
    append_crc_modbus(frame)
    resp = send_modbus(ser, bytes(frame))
    if len(resp) < 6:
        return False
    if resp[0] != slave_addr or resp[1] != 0x06:
        return False
    if resp[1] & 0x80:
        return False
    return True


def test_connection(ser, slave_addr: int) -> bool:
    """测试 NFC 读写器连接：先断开再重连，再读地址 0xD000（1 寄存器）。"""
    print("\n--- 连接测试 ---")
    print("   步骤1: 断开连接")
    ser.close()
    time.sleep(0.5)
    print("   步骤2: 重新连接")
    ser.open()
    time.sleep(0.2)

    print("   步骤3: 读地址 (0xD000, 1 寄存器)")
    frame = bytearray()
    frame.append(slave_addr)
    frame.append(0x03)
    frame.extend((0xD000).to_bytes(2, 'big'))
    frame.extend((1).to_bytes(2, 'big'))  # 读 1 个寄存器
    append_crc_modbus(frame)
    frame_hex = ' '.join(f'{b:02X}' for b in frame)
    print(f"   发送: {frame_hex}")

    resp = send_modbus(ser, bytes(frame))
    resp_hex = ' '.join(f'{b:02X}' for b in resp) if resp else '(无)'
    print(f"   返回: {resp_hex}")

    if len(resp) >= 5 and resp[0] == slave_addr and resp[1] == 0x03:
        byte_count = resp[2]
        data = resp[3:3 + byte_count]
        if byte_count >= 2:
            # 0xD000 返回格式：高字节为设备地址
            dev_addr = data[0] if data[0] != 0 else int.from_bytes(data[0:2], 'big')
            print(f"   ✅ 连接正常！设备地址: {dev_addr} (0x{dev_addr:02X})")
        else:
            print(f"   ✅ 连接正常！")
        return True

    print("   ❌ 无响应，请检查：串口、接线、设备地址、波特率")
    return False


def test_read_uid(ser, slave_addr: int) -> bool:
    """测试读 UID，返回是否读到有效 UID。"""
    print("\n--- 1. 读 NFC UID (0xB000) ---")
    ok, data = read_holding_registers(ser, slave_addr, REG_UID, 6)
    if not ok or len(data) < 2:
        print("❌ 读 UID 失败或无响应")
        return False
    uid_len = data[0]
    print(f"   UID 长度: {uid_len} 字节")
    if uid_len > 0 and uid_len <= len(data) - 1:
        uid = data[1:1 + uid_len]
        print(f"   ✅ UID: {uid.hex().upper()}")
        return True
    print("   📝 未检测到卡片，请将卡片放在读卡区域")
    return False


def test_read_block4(ser, slave_addr: int):
    """读 Mifare 块 4（8 个寄存器 = 16 字节）。返回 (成功, 16字节数据)。"""
    print("\n--- 2. 读 Mifare 块 4 (0x0040) ---")
    ok, data = read_holding_registers(ser, slave_addr, REG_MIFARE_BLOCK_BASE, 8)
    if not ok:
        print("❌ 读块 4 失败")
        return False, b''
    if len(data) < 16:
        data = data.ljust(16, b'\x00')
    print(f"   ✅ 块 4 数据 ({len(data)} 字节): {data.hex().upper()}")
    return True, data[:16]


def test_write_block4(ser, slave_addr: int, payload: bytes) -> bool:
    """写 Mifare 块 4（16 字节）。"""
    if len(payload) != 16:
        print("❌ 写入数据必须为 16 字节")
        return False
    print("\n--- 3. 写 Mifare 块 4 (0x0040) ---")
    ok = write_multiple_registers(ser, slave_addr, REG_MIFARE_BLOCK_BASE, payload)
    if ok:
        print(f"   ✅ 写入成功: {payload.hex().upper()}")
    else:
        print("   ❌ 写入失败（可能是密钥错误或卡片不可写）")
    return ok


def main():
    parser = argparse.ArgumentParser(
        description="NFC 设备读写测试（与 MODBUS 演示程序参数可一致）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python nfc_read_write_test.py -c -p COM3 -b 9600 -a 10   # 仅测试连接
  python nfc_read_write_test.py -p COM3 -b 9600 -a 10     # 完整读写测试
  python nfc_read_write_test.py -p COM3 -b 9600 -a 10 write
        """,
    )
    parser.add_argument("-p", "--port", default=None, help="串口，如 COM3（不填则自动检测）")
    parser.add_argument("-b", "--baud", type=int, default=DEFAULT_BAUDRATE, help=f"波特率（默认 {DEFAULT_BAUDRATE}，演示程序常用 9600）")
    parser.add_argument("-a", "--addr", type=int, default=DEFAULT_SLAVE_ADDR, help=f"设备地址 1–255（默认 0x{DEFAULT_SLAVE_ADDR:02X}，演示程序常用 10）")
    parser.add_argument("-c", "--connection", action="store_true", help="仅测试连接（读 0xD000），不执行读卡")
    parser.add_argument("-r", "--read", action="store_true", help="仅读块 4 (0x0040)，跳过连接测试，需先放好卡片")
    parser.add_argument("write_mode", nargs="?", choices=["write", "w"], help="加上 write 则直接执行写块 4 测试")
    parser.add_argument("hex_data", nargs="?", help="可选：16 字节十六进制数据，用于写块 4")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("NFC 设备读写测试")
    print("=" * 60)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    port = args.port or find_serial_port()
    if not port:
        print("❌ 未找到串口，请用 --port COM3 指定")
        return 1
    baud = args.baud
    slave_addr = args.addr
    print(f"串口: {port}  波特率: {baud}  设备地址: {slave_addr} (0x{slave_addr:02X})")

    ser = open_serial(port, baudrate=baud)
    if not ser:
        return 1
    try:
        # -w write <hex> 仅写模式：跳过连接测试和读步骤，直接写地址 64
        if args.write_mode and args.hex_data:
            reg_addr = 64
            reg_count = 8
            try:
                raw = args.hex_data.replace(' ', '')[:32]
                payload = bytes.fromhex(raw).ljust(16, b'\x00')[:16]
            except Exception:
                print("❌ 十六进制数据格式错误，示例: 31000000000000000000000000000000")
                return 1
            print("\n--- 写存储 (地址 64, 长度 8, 编码 ASC) ---")
            print(f"   地址: {reg_addr} (0x{reg_addr:04X})  长度: {reg_count} 寄存器")
            print(f"   数据: {payload.hex().upper()}  ASC: {repr(payload.decode('ascii', errors='replace').rstrip(chr(0)))}")
            print("   请确保卡片已放在读卡区域")
            set_sector_key(ser, slave_addr, DEFAULT_KEY)
            time.sleep(0.1)
            set_key_type_keya(ser, slave_addr)
            time.sleep(0.1)
            frame = bytearray()
            frame.append(slave_addr)
            frame.append(0x10)
            frame.extend(reg_addr.to_bytes(2, 'big'))
            frame.extend(reg_count.to_bytes(2, 'big'))
            frame.append(16)
            frame.extend(payload)
            append_crc_modbus(frame)
            print(f"   发送: {' '.join(f'{b:02X}' for b in frame)}")
            resp = send_modbus(ser, bytes(frame))
            print(f"   返回: {' '.join(f'{b:02X}' for b in resp) if resp else '(无)'}")
            if len(resp) >= 6 and resp[0] == slave_addr and resp[1] == 0x10:
                print("   ✅ 写入成功")
            else:
                print("   ❌ 写入失败")
            print("\n" + "=" * 60)
            return 0

        # -r 仅读块 4：跳过连接测试，直接读 0x0040
        if args.read:
            # 地址 64 (0x0040) = Mifare 块 4，长度 8 寄存器，数据编码 ASC
            reg_addr = 64
            reg_count = 8
            print("\n--- 读存储 (地址 64, 长度 8, 编码 ASC) ---")
            print(f"   地址: {reg_addr} (0x{reg_addr:04X})  长度: {reg_count} 寄存器")
            print("   请确保卡片已放在读卡区域")
            frame = bytearray()
            frame.append(slave_addr)
            frame.append(0x03)
            frame.extend(reg_addr.to_bytes(2, 'big'))
            frame.extend(reg_count.to_bytes(2, 'big'))
            append_crc_modbus(frame)
            print(f"   发送: {' '.join(f'{b:02X}' for b in frame)}")
            resp = send_modbus(ser, bytes(frame))
            print(f"   返回: {' '.join(f'{b:02X}' for b in resp) if resp else '(无)'}")
            if len(resp) >= 5 and resp[0] == slave_addr and resp[1] == 0x03:
                byte_count = resp[2]
                data = resp[3:3 + byte_count]
                print(f"   ✅ 数据 ({byte_count} 字节): {data.hex().upper()}")
                if data:
                    try:
                        ascii_str = data.decode('ascii', errors='replace').rstrip('\x00')
                        print(f"   ASC 解码: {repr(ascii_str)}")
                    except Exception:
                        pass
            else:
                print("   ❌ 读失败或无响应")
            print("\n" + "=" * 60)
            return 0

        # 0) 连接测试（读设备配置，无需卡片）
        if not test_connection(ser, slave_addr):
            print("\n连接失败，请检查串口、接线、地址、波特率后重试。")
            return 1
        time.sleep(0.2)

        if args.connection:
            print("\n" + "=" * 60)
            print("连接测试完成")
            print("=" * 60)
            return 0

        # 1) 读 UID
        if not test_read_uid(ser, slave_addr):
            print("\n请放好卡片后重新运行，或继续尝试读块（可能仍可读）")
        time.sleep(0.3)

        # 2) 读块 4
        ok_read, old_data = test_read_block4(ser, slave_addr)
        if not ok_read:
            print("\n读块失败，请检查接线与卡片。")
            return 1
        time.sleep(0.3)

        # 3) 是否写测试
        do_write = args.write_mode in ('write', 'w')
        if not do_write:
            try:
                ans = input("\n是否执行写块 4 测试？(y/N): ").strip().lower()
                do_write = ans == 'y' or ans == 'yes'
            except EOFError:
                pass

        if do_write:
            # 可选：先设置默认密钥与 KEYA（多数出厂卡为 FF FF FF FF FF FF + KEYA）
            print("\n设置扇区 1 默认密钥 (FF FF FF FF FF FF) 与 KEYA...")
            set_sector_key(ser, slave_addr, DEFAULT_KEY)
            time.sleep(0.1)
            set_key_type_keya(ser, slave_addr)
            time.sleep(0.2)

            # 写入 16 字节测试数据（可从命令行传入十六进制）
            if args.hex_data and len(args.hex_data.replace(' ', '')) >= 32:
                try:
                    raw = args.hex_data.replace(' ', '')[:32]
                    test_data = bytes.fromhex(raw).ljust(16, b'\x00')[:16]
                except Exception:
                    test_data = b'NFCTEST' + bytes(9)
            else:
                test_data = b'NFCTEST' + bytes(9)

            if not test_write_block4(ser, slave_addr, test_data):
                return 1
            time.sleep(0.3)

            # 4) 读回验证
            print("\n--- 4. 读回验证 ---")
            ok_verify, verify_data = test_read_block4(ser, slave_addr)
            if ok_verify and verify_data == test_data:
                print("   ✅ 读写校验一致")
            elif ok_verify:
                print(f"   ⚠️ 数据不一致\n     期望: {test_data.hex().upper()}\n     实际: {verify_data.hex().upper()}")
        else:
            print("\n跳过写测试。若要写测试，请运行: python nfc_read_write_test.py write")
            print("与演示程序一致时: python nfc_read_write_test.py -p COM3 -b 9600 -a 10 write")

    finally:
        ser.close()

    print("\n" + "=" * 60)
    print("测试结束")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
