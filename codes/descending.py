import pandas as pd

sol = pd.read_csv('trial_result.csv', dtype=str)
fafb_ids = set(sol.iloc[:, 1].str.strip().tolist())
cls = pd.read_csv('classification.csv', dtype=str)

dns = cls[(cls['root_id'].isin(fafb_ids)) & (cls['super_class'] == 'descending')]

print("Descending neurons:")
print(dns[['root_id', 'class', 'sub_class']].head(5))