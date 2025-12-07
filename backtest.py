import pandas as pd
import os
import pymysql


# ========================================= 抓取資料庫資料 ============================================


date_start = "2024-06-01"
date_end = "2024-06-15"

conn2 = pymysql.connect(
    host="140.116.214.134",
    port=3306,
    user="financialSite",
    password="624001479",
    database="financial",
    charset="utf8mb4"
)
query2 = f"""
SELECT filename
FROM financialData 
WHERE DATE(date) BETWEEN '{date_start}' AND '{date_end}' 
AND target_price != 'NULL';
"""

df_target_price = pd.read_sql(query2, conn2)
conn2.close()


# ========================================= 篩選前20筆最多券商報告的股票 ============================================


split_filenames = df_target_price['filename'].str.split('_', expand=True)
# print(split_filenames)

grouped_sorted = (
    split_filenames.groupby(0).size().reset_index(name='count')
    .sort_values('count', ascending=False)
    .head(20)
)

top_20_codes = grouped_sorted[0].tolist()

print(f"前 20 名代號清單: {top_20_codes}")


# ========================================= 計算勝率 ============================================


count_success = 0
count = 0

for stock_id in top_20_codes:
    filename = f"{stock_id}.csv"

    if os.path.exists(filename):
        count += 1

        stock_price = pd.read_csv(filename)
        stock_price = stock_price.iloc[2:]

        first_open = float(stock_price.iloc[0]['Open'])

        take_profit = first_open * 1.1
        stop_loss = first_open * 0.9

        stock_price['High'] = pd.to_numeric(stock_price['High'], errors='coerce')
        stock_price['Low'] = pd.to_numeric(stock_price['Low'], errors='coerce')

        hit_tp_mask = stock_price['High'] >= take_profit
        hit_sl_mask = stock_price['Low'] <= stop_loss

        has_tp = hit_tp_mask.any()
        has_sl = hit_sl_mask.any()

        if has_tp and not has_sl:
            count_success += 1
            print(f"{stock_id} 成功獲利")

        elif has_sl and not has_tp:
            print(f"{stock_id} 失敗出場")

        elif has_tp and has_sl:

            tp_idx = hit_tp_mask.idxmax()
            sl_idx = hit_sl_mask.idxmax()
            
            if tp_idx < sl_idx:
                count_success += 1
                print(f"{stock_id} 成功獲利")
            elif sl_idx < tp_idx:
                print(f"{stock_id} 失敗出場")
            else:
                print(f"{stock_id} 失敗出場")

        else:
            print("未觸發")
    
    else:
        print(f"{filename} 不存在，跳過此檔案。")

print(f"\n總共回測 {count} 檔股票資料")
print(f"成功獲利次數: {count_success}")
win_rate = (count_success / count) * 100
print(f"勝率: {win_rate:.2f}%")