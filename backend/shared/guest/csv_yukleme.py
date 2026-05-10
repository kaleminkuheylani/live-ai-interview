import pandas as pd

# CSV dosyasını yükleyin
df = pd.read_csv('veriler.csv')

# Yüklenen verilerin ilk 5 satırını görüntüleyin
print(df.head())
