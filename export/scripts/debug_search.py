from pathlib import Path

path = Path('../data/Timeseries_48.137_11.575_SA3_1kWp_crystSi_14_35deg_0deg_2023_2023.csv')
text = path.read_text(encoding='utf-8')
print('contains P: PV system power (W)?', 'P: PV system power (W)' in text)
for i, line in enumerate(text.splitlines()):
    if 'P: PV system power (W)' in line:
        print('found at line', i)
        print(repr(line))
        break
else:
    print('not found')
