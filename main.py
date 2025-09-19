import re
from datetime import datetime
from pymongo import MongoClient

# --- 資料準備 ---
with open("logging.log", 'r', encoding='utf-8') as log_file:
    log_data = log_file.read()

# --- 連線到 MongoDB ---
# 假設 MongoDB 正在本機運行
client = MongoClient('mongodb://localhost:27017/')
db = client['user_storage']  # 請替換成您的資料庫名稱
collection = db['user'] # 請替換成您的集合名稱

# --- 解析與處理資料 ---
# 設置日期篩選條件
threshold_date = datetime.strptime("2025/09/18 00:00:00", "%Y/%m/%d %H:%M:%S")

# 使用正規表示法解析每一行日誌
log_pattern = re.compile(r"time:(?P<time>.*?) user:(?P<user>.*?) way:(?P<way>.*?) information:(?P<info>.*)")

for line in log_data.strip().split('\n'):
    match = log_pattern.search(line)
    if match:
        log_dict = match.groupdict()
        log_time_str = log_dict['time'].strip()
        log_time = datetime.strptime(log_time_str, "%Y/%m/%d %H:%M:%S")

        # 檢查日期是否在 2025/09/18 之後 (包含當天)
        if log_time >= threshold_date:
            info_str = log_dict.get('info', '').replace("Create user ", "")

            if "Create group" in info_str:
                # 使用正規表示法從 'info' 字串中提取 'group_id'
                group_id_match = re.search(r"'group_id':\s*'(.*?)'", info_str)
                if group_id_match:
                    group_id = group_id_match.group(1)
                    print(f"提取到 group_id: {group_id}")

                    # --- 更新資料庫 ---
                    # 根據 'group_id' 作為查詢條件
                    # 將 'acedemic_year' 更新為 114
                    result = collection.update_one(
                        {'group_id': group_id},
                        {'$set': {'acedemic_year': 114}}
                    )

                    
                    if result.matched_count > 0:
                        print(f"成功更新 group_id: {group_id} 的 acedemic_year 為 114")
                    else:
                        print(f"在資料庫中找不到 group_id: {group_id}，未執行更新")
# --- 關閉連線 ---
client.close()