import pandas as pd

# Veri setinin istatistiklerini görün
print(veri.describe())

# Eksik değerleri kontrol edin
print(veri.isnull().sum())
