import pandas as pd

# Veri setini yükleyin
df = pd.read_csv('veri.csv')

# Tüm sayısal sütunların istatistiksel özetini çıkarın
print(df.describe())
