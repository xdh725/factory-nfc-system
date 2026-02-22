# 工厂NFC工具管理系统 - NFC集成方案

## 1. NFC技术概述

### 1.1 ISO 14443A协议

**技术参数**:
| 参数 | 值 |
|------|-----|
| 标准 | ISO/IEC 14443 Type A |
| 频率 | 13.56 MHz |
| 通信距离 | 0-10 cm |
| 数据速率 | 106 kbit/s |
| 编码方式 | Modified Miller (PCD→PICC), Manchester (PICC→PCD) |
| 防冲突 | 位帧防冲突机制 |

### 1.2 NFC标签选型

#### 1.2.1 推荐标签类型

| 标签类型 | 芯片型号 | 容量 | 特性 | 适用场景 |
|---------|---------|------|------|---------|
| Mifare Classic 1K | MF1S503X | 1KB | 加密区, 成本低 | 一般工具 |
| NTAG213 | NTAG213 | 144字节 | 低成本, 可读写 | 一次性工具 |
| NTAG216 | NTAG216 | 888字节 | 大容量, 可读写 | 需存储信息的工具 |
| 抗金属标签 | Mifare+铁氧体 | - | 抗金属干扰 | 金属工具表面 |

#### 1.2.2 标签物理特性

- **工作温度**: -25℃ ~ +70℃
- **存储温度**: -40℃ ~ +85℃
- **擦写次数**: >100,000次
- **数据保存**: >10年
- **封装材料**: PVC/PET/抗金属
- **安装方式**: 背胶/螺丝固定/铆钉

### 1.3 UID格式

ISO 14443A标签的UID长度:
- **单倍UID**: 4字节 (NXP Mifare Classic)
- **双重UID**: 7字节 (部分NXP芯片)
- **三倍UID**: 10字节 (NXP Mifare Ultralight/NTAG)

**UID示例**:
```
4字节UID: 04 52 34 56
7字节UID: 04 52 34 56 78 9A BC
10字节UID: 04 52 34 56 78 9A BC DE F0
```

## 2. 身份标签管理

### 2.1 身份标签分类

| 类型 | UID范围 | 用途 | 权限 |
|------|---------|------|------|
| 普通员工卡 | 0x04XXXXXX | 日常借还工具 | 借/还自己使用的工具 |
| 管理员卡 | 0x05XXXXXX | 系统管理 | 全部权限 |
| 维护卡 | 0x06XXXXXX | 设备维护 | 设备调试 |
| 测试卡 | 0x07XXXXXX | 系统测试 | 只读测试 |

### 2.2 标签注册流程

```python
def register_identity_card(uid: str, user_info: dict) -> bool:
    """
    注册身份标签

    Args:
        uid: NFC标签UID (hex字符串)
        user_info: 用户信息
            {
                'name': '张三',
                'employee_id': 'EMP001',
                'department': '生产部',
                'role': 'user'
            }

    Returns:
        bool: 注册成功/失败
    """
    # 1. 验证UID格式
    if not is_valid_uid(uid):
        return False

    # 2. 检查UID是否已注册
    if is_uid_registered(uid):
        return False

    # 3. 加密存储UID
    encrypted_uid = encrypt_uid(uid)

    # 4. 保存到数据库
    db.insert('users', {
        'uid_encrypted': encrypted_uid,
        'uid_hash': hash_uid(uid),
        'name': user_info['name'],
        'employee_id': user_info['employee_id'],
        'department': user_info['department'],
        'role': user_info['role'],
        'status': 'active',
        'created_at': datetime.now()
    })

    return True
```

### 2.3 身份验证流程

```
用户刷卡
   │
   ↓
读取UID
   │
   ↓
数据库查询
   ├─ 未找到 → 提示"未注册卡"
   │
   ├─ 找到但禁用 → 提示"卡已禁用"
   │
   └─ 找到且有效 → 验证通过
        │
        ↓
   创建会话 (Session)
   ├─ 记录登录时间
   ├─ 记录读卡器位置
   └─ 设置会话超时 (30秒)
        │
        ↓
   进入借还模式
```

## 3. 工具标签管理

### 3.1 工具标签注册

```python
def register_tool_card(uid: str, tool_info: dict) -> bool:
    """
    注册工具标签

    Args:
        uid: NFC标签UID
        tool_info: 工具信息
            {
                'name': '扳手10号',
                'model': 'BW-10',
                'category': '手动工具',
                'zone': '区域A',
                'location': '工具柜1-层3'
            }

    Returns:
        bool: 注册成功/失败
    """
    # 1. 验证UID
    if not is_valid_uid(uid):
        return False

    # 2. 检查是否已注册
    if is_tool_registered(uid):
        return False

    # 3. 保存工具信息
    db.insert('tools', {
        'uid_encrypted': encrypt_uid(uid),
        'uid_hash': hash_uid(uid),
        'name': tool_info['name'],
        'model': tool_info['model'],
        'category': tool_info['category'],
        'zone': tool_info['zone'],
        'location': tool_info['location'],
        'status': 'available',  # available/borrowed
        'current_user_id': None,
        'created_at': datetime.now()
    })

    return True
```

### 3.2 工具状态管理

```python
class ToolStatus:
    """工具状态枚举"""
    AVAILABLE = 'available'  # 在库
    BORROWED = 'borrowed'    # 已借出
    MAINTENANCE = 'maintenance'  # 维修中
    SCRAPPED = 'scrapped'    # 已报废

def update_tool_status(tool_id: int, new_status: str, user_id: int = None):
    """
    更新工具状态

    Args:
        tool_id: 工具ID
        new_status: 新状态
        user_id: 用户ID (借出时必填)
    """
    tool = db.get_tool(tool_id)

    # 状态转换验证
    valid_transitions = {
        'available': ['borrowed', 'maintenance', 'scrapped'],
        'borrowed': ['available', 'maintenance'],
        'maintenance': ['available', 'scrapped'],
        'scrapped': []
    }

    if new_status not in valid_transitions[tool.status]:
        raise ValueError(f"无效的状态转换: {tool.status} → {new_status}")

    # 更新状态
    updates = {
        'status': new_status,
        'updated_at': datetime.now()
    }

    if new_status == 'borrowed':
        updates['current_user_id'] = user_id
        updates['borrowed_at'] = datetime.now()
        updates['borrowed_from'] = tool.location
    elif new_status == 'available':
        updates['current_user_id'] = None
        updates['returned_at'] = datetime.now()
        updates['borrow_count'] = tool.borrow_count + 1

    db.update('tools', tool_id, updates)
```

## 4. 借还工作流

### 4.1 借出工作流

```python
class BorrowWorkflow:
    """借出工作流引擎"""

    def __init__(self, reader_address: int):
        self.reader_address = reader_address
        self.session = None
        self.state = 'IDLE'

    def start(self, user_uid: str) -> dict:
        """
        开始借出流程

        Args:
            user_uid: 用户身份标签UID

        Returns:
            dict: 操作结果
        """
        # 1. 验证用户
        user = authenticate_user(user_uid)
        if not user:
            return {'success': False, 'message': '用户未注册或已禁用'}

        # 2. 创建会话
        self.session = {
            'user_id': user['id'],
            'user_name': user['name'],
            'reader_address': self.reader_address,
            'zone': get_zone_by_reader(self.reader_address),
            'start_time': datetime.now(),
            'timeout': 30  # 30秒超时
        }

        self.state = 'WAITING_FOR_TOOL'

        # 3. 提示用户刷工具卡
        send_feedback(
            reader_address=self.reader_address,
            led_mode='blink_green',
            buzzer_mode='short'
        )

        return {
            'success': True,
            'message': f"{user['name']}, 请刷工具卡",
            'timeout': 30
        }

    def scan_tool(self, tool_uid: str) -> dict:
        """
        扫描工具标签

        Args:
            tool_uid: 工具标签UID

        Returns:
            dict: 操作结果
        """
        if self.state != 'WAITING_FOR_TOOL':
            return {'success': False, 'message': '请先刷身份卡'}

        # 1. 查询工具
        tool = get_tool_by_uid(tool_uid)
        if not tool:
            send_feedback(self.reader_address, 'red', 'long')
            return {'success': False, 'message': '工具未注册'}

        # 2. 检查工具状态
        if tool['status'] != 'available':
            send_feedback(self.reader_address, 'red', 'long')
            borrower = get_user_name(tool['current_user_id'])
            return {
                'success': False,
                'message': f"工具已被 {borrower} 借出"
            }

        # 3. 执行借出
        try:
            borrow_tool(
                tool_id=tool['id'],
                user_id=self.session['user_id'],
                zone=self.session['zone'],
                reader_address=self.reader_address
            )

            # 4. 成功反馈
            send_feedback(
                self.reader_address,
                led_mode='solid_green',
                buzzer_mode='short',
                duration=500
            )

            self.state = 'IDLE'

            return {
                'success': True,
                'message': f"成功借出: {tool['name']}",
                'tool': tool['name']
            }

        except Exception as e:
            logger.error(f"借出失败: {e}")
            send_feedback(self.reader_address, 'red', 'long')
            return {'success': False, 'message': '借出失败, 请重试'}
```

### 4.2 归还工作流

```python
class ReturnWorkflow:
    """归还工作流引擎"""

    def __init__(self, reader_address: int):
        self.reader_address = reader_address
        self.session = None
        self.state = 'IDLE'

    def start(self, user_uid: str) -> dict:
        """开始归还流程"""
        # 类似借出流程
        user = authenticate_user(user_uid)
        if not user:
            return {'success': False, 'message': '用户未注册'}

        self.session = {
            'user_id': user['id'],
            'user_name': user['name'],
            'reader_address': self.reader_address,
            'zone': get_zone_by_reader(self.reader_address),
            'start_time': datetime.now()
        }

        self.state = 'WAITING_FOR_TOOL'

        send_feedback(self.reader_address, 'blink_blue', 'short')

        return {
            'success': True,
            'message': f"{user['name']}, 请刷工具卡",
            'timeout': 30
        }

    def scan_tool(self, tool_uid: str) -> dict:
        """扫描工具归还"""
        if self.state != 'WAITING_FOR_TOOL':
            return {'success': False, 'message': '请先刷身份卡'}

        # 1. 查询工具
        tool = get_tool_by_uid(tool_uid)
        if not tool:
            send_feedback(self.reader_address, 'red', 'long')
            return {'success': False, 'message': '工具未注册'}

        # 2. 检查状态
        if tool['status'] != 'borrowed':
            send_feedback(self.reader_address, 'red', 'long')
            return {'success': False, 'message': f"工具{tool['name']}未被借出'}

        # 3. 验证归还者 (可选策略)
        allow_cross_return = get_config('allow_cross_return', False)
        if not allow_cross_return and tool['current_user_id'] != self.session['user_id']:
            borrower = get_user_name(tool['current_user_id'])
            send_feedback(self.reader_address, 'red', 'long')
            return {
                'success': False,
                'message': f"工具由 {borrower} 借出, 只能由本人归还"
            }

        # 4. 执行归还
        try:
            return_tool(
                tool_id=tool['id'],
                user_id=self.session['user_id'],
                zone=self.session['zone'],
                reader_address=self.reader_address
            )

            # 5. 成功反馈
            send_feedback(self.reader_address, 'solid_green', 'short', 500)

            self.state = 'IDLE'

            return {
                'success': True,
                'message': f"成功归还: {tool['name']}",
                'tool': tool['name']
            }

        except Exception as e:
            logger.error(f"归还失败: {e}")
            send_feedback(self.reader_address, 'red', 'long')
            return {'success': False, 'message': '归还失败'}
```

## 5. 数据加密与安全

### 5.1 UID加密存储

```python
from cryptography.fernet import Fernet
import hashlib

class UIDSecurity:
    """UID安全管理"""

    def __init__(self, encryption_key: bytes):
        self.cipher = Fernet(encryption_key)

    def encrypt_uid(self, uid: str) -> str:
        """加密UID"""
        return self.cipher.encrypt(uid.encode()).decode()

    def decrypt_uid(self, encrypted_uid: str) -> str:
        """解密UID"""
        return self.cipher.decrypt(encrypted_uid.encode()).decode()

    def hash_uid(self, uid: str) -> str:
        """UID哈希(用于快速查找)"""
        return hashlib.sha256(uid.encode()).hexdigest()

    def verify_uid(self, uid: str, encrypted_uid: str) -> bool:
        """验证UID"""
        return self.decrypt_uid(encrypted_uid) == uid
```

### 5.2 防重放攻击

```python
from collections import defaultdict
import time

class AntiReplay:
    """防重放攻击"""

    def __init__(self, window_seconds: int = 5):
        self.window = window_seconds
        self.recent_uids = defaultdict(list)  # {reader_address: [(uid, timestamp)]}

    def is_duplicate(self, reader_address: int, uid: str) -> bool:
        """
        检查是否重复读卡

        Args:
            reader_address: 读卡器地址
            uid: 卡片UID

        Returns:
            bool: True=重复卡, False=新卡
        """
        current_time = time.time()

        # 清理过期记录
        self.recent_uids[reader_address] = [
            (u, t) for u, t in self.recent_uids[reader_address]
            if current_time - t < self.window
        ]

        # 检查是否存在
        for recent_uid, _ in self.recent_uids[reader_address]:
            if recent_uid == uid:
                return True

        # 记录新UID
        self.recent_uids[reader_address].append((uid, current_time))
        return False
```

## 6. 异常处理

### 6.1 常见异常场景

| 异常场景 | 处理策略 |
|---------|---------|
| 读卡失败 | 重读3次, 仍失败则提示"请重新刷卡" |
| 未注册卡 | LED红色闪烁, 蜂鸣器长滴, 提示"卡未注册" |
| 超时未操作 | 会话超时, LED熄灭, 需重新刷卡 |
| 工具已借出 | 提示借用人, 允许取消 |
| 非本人归还 | 可配置是否允许, 记录异常 |
| 网络中断 | 本地缓存, 恢复后上传 |

### 6.2 异常处理代码

```python
class ExceptionHandler:
    """异常处理器"""

    @staticmethod
    def handle_read_failure(reader_address: int, retry_count: int = 3):
        """处理读卡失败"""
        for i in range(retry_count):
            time.sleep(0.1)
            # 重试读卡
            card_data = rs485_driver.query_card(reader_address, timeout=1)
            if 'uid' in card_data:
                return card_data

        # 重试失败
        send_feedback(reader_address, 'blink_red', 'long', 1000)
        return {'error': 'read_failed'}

    @staticmethod
    def handle_unregistered_card(reader_address: int):
        """处理未注册卡"""
        send_feedback(reader_address, 'blink_red', 'long', 1000)
        logger.warning(f"读卡器{reader_address}检测到未注册卡")
        return {'success': False, 'message': '卡未注册'}

    @staticmethod
    def handle_session_timeout(session):
        """处理会话超时"""
        if datetime.now() - session['start_time'] > timedelta(seconds=session['timeout']):
            send_feedback(session['reader_address'], 'off', 'off')
            logger.info(f"用户{session['user_name']}会话超时")
            return True
        return False
```

## 7. 标签安装指南

### 7.1 工具标签安装

**位置选择**:
- 避开金属表面 (使用抗金属标签)
- 避开凹凸不平处
- 避开手握位置
- 便于读卡器读取

**安装方式**:
1. **背胶粘贴**: 适用于平整表面
2. **螺丝固定**: 适用于需长期固定
3. **尼龙扎带**: 适用于工具手柄
4. **铆钉固定**: 适用于金属工具

**注意事项**:
- 安装前清洁表面
- 确保标签平整无翘曲
- 测试读卡距离
- 做好防护标记

### 7.2 标签测试

```python
def test_tag_placement(reader_address: int, test_uid: str) -> dict:
    """
    测试标签安装位置

    Args:
        reader_address: 读卡器地址
        test_uid: 测试标签UID

    Returns:
        dict: 测试结果
    """
    results = {
        'uid': test_uid,
        'success_count': 0,
        'fail_count': 0,
        'avg_read_time': 0,
        'recommendation': ''
    }

    read_times = []

    for i in range(10):
        start_time = time.time()
        result = rs485_driver.query_card(reader_address, timeout=2)
        elapsed = time.time() - start_time

        if 'uid' in result and result['uid'] == test_uid:
            results['success_count'] += 1
            read_times.append(elapsed)
        else:
            results['fail_count'] += 1

        time.sleep(0.5)

    if read_times:
        results['avg_read_time'] = sum(read_times) / len(read_times)

    # 评估
    success_rate = results['success_count'] / 10
    if success_rate >= 0.95 and results['avg_read_time'] < 0.5:
        results['recommendation'] = '安装位置良好'
    elif success_rate >= 0.8:
        results['recommendation'] = '建议调整位置或更换抗金属标签'
    else:
        results['recommendation'] = '安装位置不合格, 需重新安装'

    return results
```

## 8. 性能优化

### 8.1 读卡优化

- **读卡器轮询**: 采用轮询机制, 避免冲突
- **读卡超时**: 根据实际场景调整超时时间
- **防冲突**: 使用防冲突算法处理多卡
- **预读机制**: 在用户接近时提前激活读卡

### 8.2 缓存策略

```python
from functools import lru_cache
import time

class ToolCache:
    """工具信息缓存"""

    def __init__(self, ttl: int = 300):
        self.ttl = ttl  # 5分钟
        self.cache = {}

    @lru_cache(maxsize=1000)
    def get_tool_by_uid(self, uid: str):
        """获取工具信息(带缓存)"""
        # 先查缓存
        if uid in self.cache:
            data, timestamp = self.cache[uid]
            if time.time() - timestamp < self.ttl:
                return data

        # 缓存未命中, 查数据库
        tool = db.query("SELECT * FROM tools WHERE uid_hash = ?", hash_uid(uid))

        if tool:
            self.cache[uid] = (tool, time.time())

        return tool

    def invalidate(self, uid: str):
        """失效缓存"""
        if uid in self.cache:
            del self.cache[uid]
        self.get_tool_by_uid.cache_clear()
```

---

**文档版本**: v1.0
**创建日期**: 2026-01-27
**最后更新**: 2026-01-27
**作者**: Claude Code Assistant
