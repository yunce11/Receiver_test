# -*- coding: utf-8 -*-
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import pandas as pd

# ================== 配置 ==================
DB_FILE = "messages.db"  # 数据库文件路径

# ================== 从数据库读取数据 ==================
def fetch_messages():
    conn = sqlite3.connect(DB_FILE)
    # 查询：id, from_card, timestamp, content（忽略 to_card）
    query = """
        SELECT from_card, timestamp, content
        FROM messages
        ORDER BY timestamp
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# ================== 主程序 ==================
def main():
    try:
        df = fetch_messages()
        if df.empty:
            print("数据库中没有消息记录。")
            return

        print("✅ 成功读取 {} 条消息".format(len(df)))

        # 将 timestamp 转为 datetime 对象（用于绘图）
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='s', utc=True).dt.tz_convert('Asia/Shanghai')

        # 按 from_card 分组
        grouped = df.groupby('from_card')

        # 设置绘图样式
        plt.figure(figsize=(14, 8))
        colors = plt.cm.tab10.colors  # 使用颜色循环
        color_idx = 0

        for from_card, group in grouped:
            x = group['datetime']
            y = [color_idx] * len(x)  # Y 轴用固定值区分不同卡号（或可用随机抖动）

            plt.scatter(x, y, label=f'卡号: {from_card}', color=colors[color_idx % len(colors)], s=30)

            # 打印 content 内容
            print(f"\n--- 卡号 {from_card} 的消息内容 ---")
            for _, row in group.iterrows():
                content_bytes = row['content']
                try:
                    # 尝试用 UTF-8 解码
                    decoded = content_bytes.decode('utf-8')
                    print(f"[{row['datetime']}] {decoded}")
                except (UnicodeDecodeError, AttributeError):
                    # 如果不是有效字符串，显示 hex
                    hex_str = content_bytes.hex() if isinstance(content_bytes, bytes) else str(content_bytes).encode().hex()
                    print(f"[{row['datetime']}] (无法解码) Hex: {hex_str}")

            color_idx += 1

        # 设置 X 轴格式
        # plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
        # plt.gca().xaxis.set_major_locator(mdates.HourLocator(interval=1))  # 每小时一个刻度（可根据数据调整）
        # plt.xticks(rotation=45, ha='right')

        # plt.title('各卡号消息时间分布（散点图）')
        # plt.xlabel('时间')
        # plt.ylabel('卡号（分组）')
        # plt.legend(title="发送卡号", bbox_to_anchor=(1.05, 1), loc='upper left')
        # plt.tight_layout()
        # plt.grid(True, linestyle='--', alpha=0.5)
        # # plt.show()
        # output_file = "message_timeline.png"
        # plt.savefig(output_file, dpi=150, bbox_inches='tight')
        # print(f"✅ 图表已保存为: {output_file}")

    except Exception as e:
        print(f"❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()