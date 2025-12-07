import pymysql
import csv
import os

# === 設定區 (Config) ===
# 建議之後這些要改用環境變數讀取，不要寫死
DB_CONFIG = {
    "host": "140.116.214.134",
    "port": 3306,
    "user": "financialSite",
    "password": "624001479", # 請填入你的密碼
    "database": "financial",
    "charset": "utf8mb4"
}

def dump_data_by_date(start_date, end_date, output_dir="./dump_data"):
    """
    依據日期區間 Dump 資料庫內容並存成 CSV
    """
    # 確保輸出目錄存在
    os.makedirs(output_dir, exist_ok=True)
    filename = f"financial_data_{start_date}_to_{end_date}.csv"
    output_path = os.path.join(output_dir, filename)

    print(f"[Start] 準備撈取 {start_date} ~ {end_date} 的資料...")

    try:
        conn = pymysql.connect(**DB_CONFIG)
        # 使用 SSCursor (Server Side Cursor) 
        # 這對大數據很重要，它不會一次把資料全拉回 Client 端 RAM，而是像串流一樣一筆筆讀
        with conn.cursor(pymysql.cursors.SSCursor) as cursor:
            
            # 這裡改成 SELECT * 可以抓全部欄位，方便你之後分析
            # 注意：這裡我加了 ORDER BY date，讓資料出來是有序的
            sql = f"""
                SELECT *
                FROM financialData 
                WHERE DATE(date) BETWEEN '{start_date}' AND '{end_date}'
                AND target_price != 'NULL'
                ORDER BY date ASC;
            """
            
            cursor.execute(sql)
            
            print("[Exporting] 正在寫入 CSV，請稍候...")
            
            with open(output_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.writer(csvfile)
                
                # 1. 寫入欄位名稱 (Header)
                # cursor.description 包含欄位資訊
                if cursor.description:
                    headers = [desc[0] for desc in cursor.description]
                    writer.writerow(headers)
                
                # 2. 分批寫入資料 (避免記憶體炸掉)
                row_count = 0
                while True:
                    rows = cursor.fetchmany(1000) # 一次抓 1000 筆
                    if not rows:
                        break
                    writer.writerows(rows)
                    row_count += len(rows)
                    if row_count % 10000 == 0:
                        print(f" -> 已處理 {row_count} 筆...")

            print(f"[Success] 匯出完成！共 {row_count} 筆。")
            print(f"檔案位置: {output_path}")

    except Exception as e:
        print(f"[Error] 資料庫連線或寫入失敗: {e}")
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

# === 執行區 ===
if __name__ == "__main__":
    # 你可以在這裡自由設定要 Dump 的區間
    s_date = "2023-01-01"
    e_date = "2025-12-01"
    
    dump_data_by_date(s_date, e_date)