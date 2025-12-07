import pandas as pd
import yfinance as yf
import pymysql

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

# AND investmentCompany = '{company}'

df_target_price = pd.read_sql(query2, conn2)
conn2.close()

split_filenames = df_target_price['filename'].str.split('_', expand=True)
print(split_filenames)

grouped_sorted = (
    split_filenames.groupby(0).size().reset_index(name='count')
    .sort_values('count', ascending=False)
    .head(20)
)
print(grouped_sorted[0])


# ========================================= 資料下載 ============================================


for index, row in grouped_sorted.iterrows():
    stock_id = f"{row[0]}.TW"

    print(f"正在下載 {stock_id} 從 {date_start} 到現在的資料...")

    df_stock_price = yf.download(stock_id, start=date_start)

    if df_stock_price.empty:
        print(f"錯誤：找不到 {stock_id} {date_start} 之後的資料，請檢查日期或代號。")
    else:
        print("\n--- 前 5 筆資料 (Head) ---")
        print(df_stock_price.head())

        print("\n--- 後 5 筆資料 (Tail) ---")
        print(df_stock_price.tail())

        filename = f"{row[0]}.csv"
        df_stock_price.to_csv(filename)
        print(f"\n已儲存為 {filename}")