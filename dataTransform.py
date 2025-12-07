import pandas as pd
import os
import re

df = pd.read_csv('dump_data/financial_data_2023-01-01_to_2025-12-01.csv')
split_data = df['filename'].str.split(r'[-_]', n=2, expand=True)

df['ticker_id'] = split_data[0]
df['ticker_company'] = split_data[1]

result_df = pd.DataFrame()
result_df['date'] = df['date']
result_df['investmentCompany'] = df['investmentCompany']
result_df['ticker_id'] = df['ticker_id']
result_df['ticker_company'] = df['ticker_company']
result_df['recommend'] = df['recommend']
result_df['target_price'] = df['target_price'].fillna('null')

result_df = result_df.sort_values(by=['ticker_id', 'date'], ascending=[True, True])
output_dir = 'stock_reports'
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

grouped = result_df.groupby('ticker_id')
print(f"開始差分檔案至 {output_dir} 資料夾...")

summary_list = []

for stock_id, group_data in grouped:
    company_name = str(group_data['ticker_company'].iloc[0])
    company_name = re.sub(r'[\\/*?:"<>|]', '', company_name)
    company_name = company_name.strip()
    if pd.isna(company_name) or company_name is None:
        company_name = "Unknown"
    else:
        company_name = str(company_name).replace('/', '_')
    filename = f"{output_dir}/{stock_id}_{company_name}.csv"
    group_data.to_csv(filename, index=False, encoding='utf-8-sig')
    summary_list.append({
        'ticker_id': stock_id,
        'ticker_company': company_name,
        'count': len(group_data),
    })
    print(f"已輸出: {filename} (共 {len(group_data)} 筆)")

if summary_list:
    summary_df = pd.DataFrame(summary_list)
    summary_df = summary_df.sort_values(by='count', ascending=False)
    summary_filename = 'stock_count_summary.csv'
    summary_df.to_csv(summary_filename, index=False, encoding='utf-8-sig')
    print("-"*30)
    print(f"統計總表已產出: {summary_filename}")
    print(summary_df.head())
else:
    print("沒有產生任何統計資料")