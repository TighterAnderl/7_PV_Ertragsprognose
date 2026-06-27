from pathlib import Path
import pandas as pd

path = Path('../data/Timeseries_48.137_11.575_SA3_1kWp_crystSi_14_35deg_0deg_2023_2023.csv')
with path.open('r', encoding='utf-8') as f:
    lines = f.readlines()
print('lines total', len(lines))
for i, line in enumerate(lines[:20]):
    print(i, repr(line))

idx = next((i for i, line in enumerate(lines) if line.startswith('time,')), None)
print('header idx', idx)
print('header line:', repr(lines[idx]))
for j in range(idx+1, idx+6):
    print('data', j, repr(lines[j]))
raw = ''.join(lines[idx:])
df = pd.read_csv(pd.io.common.StringIO(raw), sep=',')
print('df columns', df.columns.tolist())
print('first time rows', df['time'].head(10).tolist())
print('first rows', df.head(5).to_dict('records'))
