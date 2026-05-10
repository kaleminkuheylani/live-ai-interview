import pandas as pd

# Örnek veri seti
veri = pd.DataFrame({
    'id': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    'yas': [20, 30, 25, 40, 35, 22, 38, 45, 28, 32, 39, 41],
    'harcama_puani': [70, 90, 85, 60, 95, 75, 80, 65, 85, 90, 70, 80],
  'sehir': ['Ankara', 'İstanbul', 'İzmir', 'Bursa', 'Adana', 'Ankara', 'İstanbul', 'İzmir', 'Bursa', 'Adana', 'Ankara', 'İstanbul']
})

# Yaşı 25-35 arası olan ve harcama puanı 80'den yüksek olan müşterileri filtreleyin
filtrelenmis_veri = veri[(veri['yas'] >= 25) & (veri['yas'] <= 35) & (veri['harcama_puani'] > 80)]

# Sonuçları yazdırın
print(filtrelenmis_veri)
