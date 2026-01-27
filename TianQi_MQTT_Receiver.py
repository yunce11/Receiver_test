# -*- coding: utf-8 -*-
"""
MQTT 消息接收与处理脚本
功能：
1. 订阅指定 MQTT 主题
2. 接收 JSON 格式消息
3. 解析字段：fromCard, toCard, time, content
4. 将 time 转换为时间戳（int）
5. 将 content（十六进制字符串）转为 bytes
6. 存入 SQLite 数据库
7. 使用 logging 输出中文日志
"""

# import json
# import logging
# import sqlite3
# import time
# from datetime import datetime
# import paho.mqtt.client as mqtt

# # ================== 配置 ==================

# # MQTT 配置
# MQTT_BROKER = "tq.ronghuiiot.com"      # MQTT 服务器地址
# MQTT_PORT = 1883               # 端口
# MQTT_TOPIC = "bd/100005/TQ_MQTT" # 订阅的主题
# MQTT_USERNAME = "ZGKXJSDX"      # 用户名
# MQTT_PASSWORD = "test123456"  # 密码

# # 数据库文件
# DB_FILE = "messages.db"

# # 日志配置
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s - %(levelname)s - %(message)s",
#     handlers=[
#         logging.FileHandler("mqtt_receiver.log", encoding="utf-8"),
#         logging.StreamHandler()
#     ]
# )

# # ================== 初始化数据库 ==================

# def init_db():
#     """初始化 SQLite 数据库，创建消息表"""
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS messages (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             from_card TEXT NOT NULL,
#             to_card TEXT NOT NULL,
#             timestamp INTEGER NOT NULL,   -- Unix 时间戳
#             content BLOB NOT NULL         -- 原始字节数据
#         )
#     """)
#     conn.commit()
#     conn.close()
#     logging.info("数据库初始化完成")

# # ================== 处理接收到的消息 ==================

# def on_message(client, userdata, msg):
#     """MQTT 消息回调函数"""
#     try:
#         # 解码消息负载为字符串
#         payload_str = msg.payload.decode('utf-8')
#         logging.info(f"收到 MQTT 消息: {payload_str}")

#         # 解析 JSON
#         data = json.loads(payload_str)

#         # 提取字段
#         from_card = data.get("fromCard")
#         to_card = data.get("toCard")
#         time_str = data.get("time")          # 格式: "2023-02-06 09:25:50"
#         content_hex = data.get("content")    # 十六进制字符串，如 "68656C6C6FB1B1B6B7"

#         if not all([from_card, to_card, time_str, content_hex]):
#             logging.warning("消息字段缺失，跳过处理")
#             return

#         # 将时间字符串转为时间戳（秒）
#         dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
#         timestamp = int(dt.timestamp())

#         # 将十六进制字符串转为 bytes
#         try:
#             content_bytes = bytes.fromhex(content_hex)
#         except ValueError as e:
#             logging.error(f"content 字段不是有效的十六进制字符串: {content_hex}, 错误: {e}")
#             return

#         # 存入数据库
#         conn = sqlite3.connect(DB_FILE)
#         cursor = conn.cursor()
#         cursor.execute("""
#             INSERT INTO messages (from_card, to_card, timestamp, content)
#             VALUES (?, ?, ?, ?)
#         """, (from_card, to_card, timestamp, content_bytes))
#         conn.commit()
#         conn.close()

#         logging.info(f"消息已存入数据库: from={from_card}, to={to_card}, time={timestamp}, content_len={len(content_bytes)}")

#     except json.JSONDecodeError as e:
#         logging.error(f"JSON 解析失败: {e}")
#     except Exception as e:
#         logging.error(f"处理消息时发生异常: {e}")

# def on_connect(client, userdata, connect_flags, reason_code, properties):
#     """MQTT 连接回调（v2 API）"""
#     if reason_code == 0:
#         logging.info("✅ 成功连接到 MQTT 服务器")
#         client.subscribe(MQTT_TOPIC)
#         logging.info(f"已订阅主题: {MQTT_TOPIC}")
#     else:
#         logging.error(f"❌ MQTT 连接失败，返回码: {reason_code}")

# # ================== MQTT 客户端设置 ==================

# def start_mqtt_client():
#     """启动 MQTT 客户端并订阅主题"""
#     client = mqtt.Client(
#         callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
#         client_id="mqtt_receiver_v2")
#     client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
#     client.on_connect = on_connect
#     client.on_message = on_message

#     client.connect(MQTT_BROKER, MQTT_PORT, 60)

#     # 开始循环监听
#     try:
#         client.loop_forever()
#     except KeyboardInterrupt:
#         logging.info("MQTT 客户端已停止")

# def TQ_MQTT_Receiver_main():
#     init_db()
#     start_mqtt_client()


# -*- coding: utf-8 -*-
"""
MQTT 消息接收与处理脚本（paho-mqtt v2 + 天启分包协议组包）
"""

import json
import logging
import sqlite3
import time
import uuid
from datetime import datetime
import paho.mqtt.client as mqtt

# ================== 配置 ==================

MQTT_BROKER = "tq.ronghuiiot.com"
MQTT_PORT = 1883
MQTT_TOPIC = "bd/100005/TQ_MQTT"
MQTT_USERNAME = "ZGKXJSDX"
MQTT_PASSWORD = "test123456"

DB_FILE = "messages.db"

# 分包缓存超时（秒）
PACKET_TIMEOUT = 60

# ================== 日志配置 ==================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("mqtt_receiver.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# ================== 数据库 ==================

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_card TEXT NOT NULL,
            group_id INTEGER NOT NULL,
            start_time INTEGER NOT NULL,
            compressed BLOB NOT NULL,
            created_at INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    logging.info("数据库初始化完成")

# ================== 分包缓存 ==================

packet_cache = {}

def cleanup_packet_cache():
    now = time.time()
    for gid in list(packet_cache.keys()):
        if now - packet_cache[gid]["first_seen"] > PACKET_TIMEOUT:
            logging.warning(f"GID={gid} 分包超时，已丢弃")
            del packet_cache[gid]

# ================== MQTT 回调（v2 API） ==================

def on_connect(client, userdata, connect_flags, reason_code, properties):
    if reason_code == 0:
        logging.info("成功连接到 MQTT 服务器（v2 API）")
        client.subscribe(MQTT_TOPIC)
        logging.info(f"已订阅主题: {MQTT_TOPIC}")
    else:
        logging.error(f"MQTT 连接失败，reason_code={reason_code}")

def on_disconnect(client, userdata, reason_code, properties, packet_from_broker):
    logging.warning(
        f"MQTT 断开连接，reason_code={reason_code}, "
        f"packet_from_broker={packet_from_broker}"
    )

def on_full_frame(group_id: int, frame: bytes, meta: dict):
    if len(frame) < 1:
        logging.warning(f"GID={group_id} 拼包后数据长度异常")
        return

    # ========= 业务解析（只做这一步） =========
    start_time = frame[0]          # 时间字节
    compressed_data = frame[1:]    # 压缩数据

    logging.info(
        f"GID={group_id} 解析完成: "
        f"start_time={start_time}, "
        f"compressed_len={len(compressed_data)}"
    )

    # ========= 入库 =========
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO messages (
            from_card,
            group_id,
            start_time,
            compressed,
            created_at
        ) VALUES (?, ?, ?, ?, ?)
        """,
        (
            meta.get("from", ""),
            group_id,
            start_time,
            sqlite3.Binary(compressed_data),
            int(time.time())
        )
    )

    conn.commit()
    conn.close()

    logging.info(f"GID={group_id} 数据已入库")


def on_message(client, userdata, msg):
    try:
        payload_str = msg.payload.decode("utf-8")
        logging.info(f"收到 MQTT 消息: {payload_str}")

        data = json.loads(payload_str)

        from_card = data.get("fromCard", "")

        content_hex = data.get("content")
        content_bytes = bytes.fromhex(content_hex)
        if len(content_bytes) < 2:
            logging.warning("content 长度不足，丢弃")
            return

        # ========== 解析分包头 ==========
        group_id = content_bytes[0]
        header1 = content_bytes[1]

        seq = (header1 >> 4) & 0x0F
        total = header1 & 0x0F
        payload = content_bytes[2:]

        if total == 0 or seq >= total:
            logging.warning(
                f"GID={group_id} 非法分包头 seq={seq}, total={total}"
            )
            return

        logging.info(f"GID={group_id} 收到分包 {seq+1}/{total}, payload_len={len(payload)}")

        # ========== 缓存 ==========
        if group_id not in packet_cache:
            packet_cache[group_id] = {
                "total": total,
                "fragments": {},   # seq -> raw_fragment_bytes
                "from": from_card,
                "first_seen": time.time()
            }

        group = packet_cache[group_id]

        if group["total"] != total:
            logging.warning(f"GID={group_id} total 不一致，清空该 GID")
            del packet_cache[group_id]
            return


        group["fragments"][seq] = payload

        # ========== 组包 ==========
        if len(group["fragments"]) == group["total"]:
            logging.info(f"GID={group_id} 分包收齐，开始组装")

            full_frame = bytearray()
            for i in range(group["total"]):
                if i not in group["fragments"]:
                    logging.error(f"GID={group_id} 缺失分包 seq={i}")
                    del packet_cache[group_id]
                    return
                full_frame.extend(group["fragments"][i])

            # 入库
            meta = {
                "from": group["from"]
            }

            on_full_frame(group_id, bytes(full_frame), meta)

            del packet_cache[group_id]


        cleanup_packet_cache()

    except Exception:
        logging.exception("处理 MQTT 消息时发生异常")

# ================== 启动 ==================

def start_mqtt_client():
    client = mqtt.Client(
        client_id=f"mqtt_receiver_{uuid.uuid4().hex}",
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2
    )

    logging.warning("🚨 start_mqtt_client 被调用了一次")

    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_forever()

def TQ_MQTT_Receiver_main():
    init_db()
    start_mqtt_client()

if __name__ == "__main__":
    TQ_MQTT_Receiver_main()
