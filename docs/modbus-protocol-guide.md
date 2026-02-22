MODBUS 设备规范
V1.5
MODBUS 设备规范...........................................................................................................................1
V1.4 ...........................................................................................................................................1
一 协议规范.....................................................................................................................................3
1.1 读保持寄存器...............................................................................................................3
1.2 写单个保持寄存器.......................................................................................................3
1.3 写多个保持寄存器.......................................................................................................4
1.4 异常反馈.......................................................................................................................5
二 功能细则.....................................................................................................................................5
读写 Mifare Class 卡................................................................................................................5
设置 Mifare Class 卡密钥........................................................................................................6
设置 Mifare Class 卡密码类型................................................................................................6
读写 ISO15693 卡....................................................................................................................7
读写超高频 UHF 标签 EPC 码..................................................................................................7
获取非接触式卡的 UID............................................................................................................8
设置设备地址...........................................................................................................................8
设置设备波特率.......................................................................................................................9
一 协议规范
本设备通信协议执行标准 MODBUS 协议通行规范，物理接口采用 RS485。支持 MODBUS 常
用的功能码 03-读保持寄存器， 06-写单个保持寄存器，10-写多个保持寄存器。
MODBUS-RTU 协议帧格式如下：
设备地址 功能码 寄存器地址 寄存器长度/值 *数据长度 *数据 校验
Byte Byte Word Word Byte Word Word
其中，设备地址和功能码各占用 1 个字节，寄存器地址占用一个字（一个字占用 2 个字节，
下同）,寄存器长度或值占一个字。
若有用户数据，后面跟一个字节的数据长度，以及按字为单位的数据内容，若无，则略过该
两项。
最后一个是校验位，占用 1 个字，是采用 CRC-16/MODBUS 冗余校验算法，对从设备地址
开始的数据进行计算。
1.1 读保持寄存器
该类型帧主机发送的格式为:
域 说明
Device Address 设备地址，1 Byte
Function Code 功能码, 1 Byte， 03
Register Address 寄存器地址， 2 Bytes， 高位在前
Register Quantity 寄存器长度，2 Bytes，高位在前
Data Length 无
Data 无
CRC 校验值，2 Bytes，高位在前
设备返回的帧格式为
域 说明
Device Address 设备地址，1 Byte
Function Code 功能码, 1 Byte， 03
Data Length 返回数据长度，1 Byte
Data Byte
CRC 校验值，2 Bytes，高位在前
1.2 写单个保持寄存器
该类型帧主机发送的格式为:
域 说明
Device Address 设备地址，1 Byte
Function Code 功能码, 1 Byte， 06
Register Address 寄存器地址， 2 Bytes， 高位在前
Register Value 寄存器值，2 Bytes，高位在前
Data Length 无
Data 无
CRC 校验值，2 Bytes，高位在前
设备返回的帧格式为
域 说明
Device Address 设备地址，1 Byte
Function Code 功能码, 1 Byte， 06
Register Address 寄存器地址， 2 Bytes， 高位在前，同发送
Register Value 寄存器值，2 Bytes，高位在前，同发送
CRC 校验值，2 Bytes，高位在前
1.3 写多个保持寄存器
该类型帧主机发送的格式为:
域 说明
Device Address 设备地址，1 Byte
Function Code 功能码, 1 Byte， 10
Register Address 寄存器地址， 2 Bytes， 高位在前
Register Quantity 寄存器长度，2 Bytes，高位在前
Data Length 数据长度，1 Byte
Data 数据
CRC 校验值，2 Bytes，高位在前
设备返回的帧格式为
域 说明
Device Address 设备地址，1 Byte
Function Code 功能码, 1 Byte， 10，同发送
Register Address 寄存器地址， 2 Bytes， 高位在前，同发送
Register Quantity 寄存器长度，2 Bytes，高位在前，同发送
CRC 校验值，2 Bytes，高位在前
1.4 异常反馈
当设备返回的帧中，功能码最高位为 1（比如 06 功能码返回 86），表示执行功能异常。
二 功能细则
本设备支持 NFC 近场感应通信协议中的 ISO14443-A, ISO15693 协议， 可通过 MODBUS 协议
的方式，完成诸如读写卡，以及必要的参数设定。
默认情况下，设备在识别到卡靠近后，会通过指示灯来提示。
读写 Mifare Class 卡
寄存器地址： 0000 ~ 07FF
支持功能码： 03，10
应用举例：
读块 4
发送：
Device Address Function Code Register Address Register Quantity CRC
F8 03 0040 0008 51B1
返回：
Device 
Address
Function 
Code
Data 
Length
Data CRC
F8 03 10 01020405060708090A0B0C0D0E0F10111 13D2
写块 4
发送：
Device 
Addres
s
Functio
n Code
Registe
r 
Addres
s
Register 
Quantit
y
Data 
Lengt
h
Data CRC
F8 10 0040 0008 10 01020405060708090A0B0C0D0E0F10
11
ED7
B
返回：
Device Address Function Code Register Address Register Quantity CRC
F8 10 0040 0008 D472
设置 Mifare Class 卡密钥
寄存器地址： 3EC0 ~ 3FAE
支持功能码： 10
说明： 每组密码的长度为 6 字节，也就是 3 个字。设备上电复位后，所有扇区的
默认密钥将被重置为 FF，用户通过该功能设置的密钥仅在设备通电时期
内有效，建议在读写卡之前，先行执行设置密钥。
应用举例：
设置扇区 1 的密码
寄存器地址 3EC6~3ECB 为扇区 1 的密码地址
发送：
Device 
Address
Function 
Code
Register 
Address
Register 
Quantity
Data 
Length
Data CRC
F8 10 3EC6 0003 06 FFFFFFFFFFFF 94FC
返回：
Device Address Function Code Register Address Register Quantity CRC
F8 10 3EC6 0003 79B4
设置 Mifare Class 卡密码类型
寄存器地址： 3FB0 ~ 3FD7
支持功能码： 10
说明： 密码类型分为 KEYA(60)和 KEYB(61)，长度为 1 字节，也就是半个字。设备
上电复位后，所有扇区的默认密钥将被重置为 KEYA，用户通过该功能设
置的密钥类型仅在设备通电时期内有效，建议在读写卡之前，先行执行设
置。该命令一次至少设置 4 个扇区的密钥类型。
应用举例：
设置扇区 0，1，2，3 的密码
寄存器地址 3FB0 为扇区 0，1，2，3，的密码类型地址
发送：
Device 
Address
Function 
Code
Register 
Address
Register 
Quantity
Data 
Length
Data CRC
F8 10 3FB0 0002 04 60606060 F683
返回：
Device Address Function Code Register Address Register Quantity CRC
F8 10 3FB0 0002 5852
读写 ISO15693 卡
寄存器地址： 5000 ~ 5FFF
支持功能码： 03，10
应用举例：
读页 4
发送：
Device Address Function Code Register Address Register Quantity CRC
F8 03 5008 0002 40A0
返回：
Device Address Function Code Data Length Data CRC
F8 03 04 01020304 3233
写页 4
发送：
Device 
Address
Function 
Code
Register 
Address
Register 
Quantity
Data 
Length
Data CRC
F8 10 5008 0002 04 01020304 829A
返回：
Device Address Function Code Register Address Register Quantity CRC
F8 10 5008 0002 C563
读写超高频 UHF 标签 EPC 码
寄存器地址： 7000 ~ 701F
支持功能码： 03，10
应用举例：
读 EPC
发送：
Device Address Function Code Register Address Register Quantity CRC
F8 03 7000 0006 CB61
返回：
Device 
Address
Function Code Data Length Data CRC
F8 03 0C 0102030405060708090A0B0C FC64
写 EPC
发送：
Device Function Register Register Data Data CRC
Address Code Address Quantity Length
F8 10 7000 0006 0C 0102030405060708090A0B0C 89F3
返回：
Device Address Function Code Register Address Register Quantity CRC
F8 10 7000 0006 4EA2
获取非接触式卡的 UID
寄存器地址： B000 ~ B005
支持功能码： 03
说明： 若正常返回卡号，返回的第一个字的高字节代表实际卡号的长度，卡号数
据从第 2 个字开始。
应用举例：
发送：
Device 
Address
Function 
Code
Register 
Address
Register 
Quantity
CRC
F8 03 B000 0006 F761
返回：
Device 
Address
Function Code Data Length Data CRC
F8 03 0C 0400AD4DBBA3000000000000 7C1B
设置设备地址
寄存器地址： D000
支持功能码： 06
说明： 发送帧中的设备地址设成 F8 为通行地址，该指令建议使用该设备地址
应用举例：
设置新的设备地址为 02
发送：
Device 
Address
Function 
Code
Register 
Address
Register 
Value
CRC
F8 06 D000 0002 24A2
返回：
Device Address Function Code Register Address Register Value CRC
F8 06 D000 0002 24A2
设置设备波特率
寄存器地址： D001
支持功能码： 06
说明： 寄存器值定义如下：
0001： 9600
0002： 19200
0003：38400
0004：57600
0000 或其它：115200
设备出厂默认为 115200。该指令执行成功，设备重新上电后生效
应用举例：
设置新的设备地址为 115200
发送：
Device 
Address
Function 
Code
Register 
Address
Register 
Value
CRC
F8 06 D001 0000 F4A3
返回：
Device Address Function Code Register Address Register Value CRC
F8 06 D001 0000 F4A3
设置新的设备地址为 57600
发送：
Device 
Address
Function 
Code
Register 
Address
Register 
Value
CRC
F8 06 D001 0004 F560
返回：
Device Address Function Code Register Address Register Value CRC
F8 06 D001 0004 F560