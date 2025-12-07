import pandas as pd
import yfinance as yf
import time
import random
import os
import io

# 讀取 CSV
df = pd.read_csv('stock_count_summary.csv')

# 2. 條件過濾：只要 count > 10 的資料
target_df = df[df['count'] > 10].copy()

# 設定儲存資料夾
output_folder = "historical_prices"
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

print(f"篩選出 {len(target_df)} 檔股票，準備開始下載...")
print("為避免 IP 被封鎖，每檔股票下載後將隨機暫停 2~4 秒...")

# 3. 定義下載函式 (包含自動切換 TW/TWO 的邏輯)
def download_stock(ticker):
    """
    嘗試下載台股資料，自動判斷是上市 (.TW) 還是上櫃 (.TWO)
    """
    # 策略 1: 先試上市 (.TW)
    symbol = f"{ticker}.TW"
    start_date = "2023-01-01"
    end_date = "2025-12-01"
    try:
        # progress=False 不顯示進度條，避免洗版
        stock = yf.Ticker(symbol)
        # 下載歷史資料 (例如過去 5 年)
        hist = stock.history(start=start_date, end=end_date) 
        
        if not hist.empty:
            return symbol, hist
        
        # 策略 2: 如果是空的，嘗試上櫃 (.TWO)
        symbol_two = f"{ticker}.TWO"
        stock_two = yf.Ticker(symbol_two)
        hist_two = stock_two.history(start=start_date, end=end_date)
        
        if not hist_two.empty:
            return symbol_two, hist_two
            
        return None, None # 兩者都失敗

    except Exception as e:
        print(f"下載過程發生錯誤: {e}")
        return None, None

# 4. 主迴圈
success_count = 0
fail_count = 0

for index, row in target_df.iterrows():
    ticker_id = str(row['ticker_id'])
    company_name = row['ticker_company']
    
    # 檔案名稱 (包含代號與公司名)
    file_path = f"{output_folder}/{ticker_id}_{company_name}.csv"
    
    # 斷點續傳：如果檔案已經存在，就跳過，節省時間與流量
    if os.path.exists(file_path):
        print(f"[{index+1}/{len(target_df)}] {ticker_id} {company_name} 已存在，跳過。")
        continue

    print(f"[{index+1}/{len(target_df)}] 正在下載: {ticker_id} {company_name} ...", end=" ")
    
    # 執行下載
    real_symbol, data = download_stock(ticker_id)
    
    if data is not None and not data.empty:
        # 存檔 (保留 index，因為 index 是日期 Date)
        data.to_csv(file_path, encoding='utf-8-sig')
        print(f"成功 ({real_symbol})")
        success_count += 1
    else:
        print(f"失敗 (找不到資料)")
        fail_count += 1
    
    # 5. 防封鎖機制：隨機睡眠
    # 隨機產生 2 到 4 秒之間的浮點數 (例如 2.34 秒)
    # 這樣看起來比較像人類的操作行為，而不是機器
    sleep_time = random.uniform(2, 4)
    time.sleep(sleep_time)

print("-" * 30)
print(f"全部完成！成功: {success_count}, 失敗: {fail_count}")
print(f"檔案已儲存至 {output_folder} 資料夾")