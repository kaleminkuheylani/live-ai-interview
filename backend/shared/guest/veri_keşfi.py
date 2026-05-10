import pandas as pd

# Örnek veri seti
veri = pd.DataFrame({
    'urun_id': [1, 2, 3, 4, 5],
   'satis': [100, 200, 150, 120, 250],
    'fiyat': [10, 20, 15, 12, 25]
})

# Satışların istatistiksel özetini çıkarın
satis_istatistik = veri['satis'].describe()

# Satışların ortalamasını bulun
satis_ortalamasi = veri['satis'].mean()

# Sonuçları yazdırın
print("Satışların İstatistiksel Özetini:")
print(satis_istatistik)
print("\nSatışların Ortalaması:")
print(satis_ortalamasi)
