TASKS = [
    # --- DATA EXPLORATION (VERİ KEŞFİ) ---
    {
        "id": "basic-exploration",
        "title": "Temel Veri Keşfi",
        "difficulty": "Beginner",
        "description": "Bir veri setinin yapısını anlamak için temel Pandas fonksiyonlarını kullanın.",
        "dataset": "ecommerce_data.csv",
        "steps": [
            {"type": "data", "goal": "Pandas kütüphanesini içeri aktarın (import pandas as pd) ve 'ecommerce_data.csv' dosyasını yükleyerek 'veri' değişkenine atayın. İlk satırları (veri.head()) görüntüleyerek hangi sütunların olduğunu keşfedin."},
            {"type": "info", "goal": "Veri setinin künyesini çıkartın. Hangi sütunların sayısal (int/float) hangilerinin metin (object) olduğunu anlamak için 'veri.info()' komutunu kullanın ve eksik değer olup olmadığını kontrol edin."},
            {"type": "describe", "goal": "Tablodaki sayısal bir sütunu (örneğin satışların olduğu sütun) seçin ve istatistiksel özetini (veri.describe() veya veri['sütun_adı'].mean()) çıkararak ortalamasını bulun."},
            {"type": "unique", "goal": "Kategorik bir sütun seçin (örneğin ürün kategorileri). Bu sütunda kaç farklı grup olduğunu keşfetmek için 'veri['sütun_adı'].unique()' ve her gruptan kaç tane olduğunu görmek için 'value_counts()' kullanın."}
        ]
    },

    # --- DATA SLICING (VERİ DİLİMLEME) ---
    {
        "id": "advanced-slicing",
        "title": "Veri Dilimleme ve Filtreleme",
        "difficulty": "Intermediate",
        "description": "Belirli koşullara göre veriyi parçalara ayırma ve alt küme oluşturma teknikleri.",
        "dataset": "customer_behavior.csv",
        "steps": [
            {"type": "filter", "goal": "Yaşı 25-35 arası olan ve harcama puanı 80'den yüksek olan müşterileri filtreleyin."},
            {"type": "loc", "goal": ".loc kullanarak sadece 'Name', 'Age' ve 'City' sütunlarını içeren yeni bir DataFrame oluşturun."},
            {"type": "iloc", "goal": ".iloc yardımıyla veri setinin son 10 satırını ve ilk 3 sütununu çekin."},
            {"type": "query", "goal": ".query() metodunu kullanarak 'İstanbul' veya 'Ankara'da yaşayan müşterileri seçin."}
        ]
    },

    # --- DATA MANIPULATION (VERİ MANİPÜLASYONU) ---
    {
        "id": "manipulation-pro",
        "title": "Veri Manipülasyonu ve Dönüşüm",
        "difficulty": "Intermediate",
        "description": "Ham veriyi analiz edilebilir formata getirmek için sütun işlemleri ve gruplama yapın.",
        "dataset": "sensor_readings.csv",
        "steps": [
            {"type": "rename", "goal": "Sütun isimlerini daha anlamlı hale getirin (Örn: 'temp_c' -> 'Celcius')."},
            {"type": "apply", "goal": "Lambda veya bir fonksiyon kullanarak sıcaklık verilerini Celcius'tan Fahrenheit'a dönüştürün."},
            {"type": "groupby", "goal": "Sensör kimliğine (sensor_id) göre gruplama yaparak her sensörün maksimum değerini bulun."},
            {"type": "pivot", "goal": "Veriyi tarih bazlı pivot tabloya dönüştürerek günlük ortalamaları görüntüleyin."}
        ]
    },

    # --- GENERAL EXAMPLES (GENEL ÖRNEKLER) ---
    {
        "id": "full-analysis-workflow",
        "title": "Uçtan Uca Veri Analiz Akışı",
        "difficulty": "Advanced",
        "description": "Gerçek dünya senaryosunda veri temizleme, manipülasyon ve basit görselleştirme.",
        "dataset": "marketing_campaign.csv",
        "steps": [
            {"type": "cleaning", "goal": "Eksik verileri sütun ortalaması ile doldurun ve mükerrer kayıtları silin."},
            {"type": "feature", "goal": "'Harcama' ve 'Gelir' sütunlarını kullanarak 'Harcama_Orani' adında yeni bir özellik türetin."},
            {"type": "analysis", "goal": "Kampanya türlerine göre toplam geri dönüş oranlarını hesaplayın."},
            {"type": "visual", "goal": "Sonuçları bir bar grafik (matplotlib/seaborn) ile görselleştirerek en başarılı kampanyayı gösterin."}
        ]
    },

    # --- DATA SLICING 2 ---
    {
        "id": "advanced-slicing-2",
        "title": "İleri Seviye Filtreleme Teknikleri",
        "difficulty": "Intermediate",
        "description": "Karmaşık koşullar ve string operasyonları ile veriyi derinlemesine inceleyin.",
        "dataset": "sales_data.csv",
        "steps": [
            {"type": "boolean", "goal": "Satış miktarı 100'den büyük olan ve 'Bursa' dışındaki illeri filtreleyin."},
            {"type": "isin", "goal": ".isin() kullanarak sadece 'Kitap' ve 'Kırtasiye' kategorilerini seçin."},
            {"type": "string", "goal": "Ürün adı 'Smart' ile başlayan tüm kayıtları .str.startsWith() ile bulun."},
            {"type": "index", "goal": "Tarih sütununu index olarak ayarlayın ve belirli bir tarih aralığını dilimleyin."}
        ]
    },

    # --- DATA MANIPULATION 2 ---
    {
        "id": "manipulation-2",
        "title": "Veri Temizleme ve Eksik Veri",
        "difficulty": "Beginner",
        "description": "Kirli veriyi temizleyerek analize hazır hale getirin.",
        "dataset": "dirty_data.csv",
        "steps": [
            {"type": "nulls", "goal": "Eksik değerleri (NaN) tespit edin ve her sütun için toplam sayısını bulun."},
            {"type": "fillna", "goal": "Sayısal eksik verileri sütun ortalaması ile doldurun."},
            {"type": "duplicates", "goal": "Mükerrer (duplicate) satırları bulun ve temizleyin."},
            {"type": "dtype", "goal": "Hatalı girilmiş veri tiplerini (Örn: string görünen sayıları) düzeltin."}
        ]
  },

    # --- DATA MANIPULATION 3 ---
    {
        "id": "manipulation-3",
        "title": "Veri Birleştirme (Join & Merge)",
        "difficulty": "Intermediate",
        "description": "Farklı kaynaklardan gelen verileri ilişkilendirerek tek bir DataFrame'de toplayın.",
        "dataset": "orders.csv",
        "steps": [
            {"type": "merge", "goal": "Müşteri ve sipariş tablolarını 'customer_id' üzerinden 'inner join' ile birleştirin."},
            {"type": "join", "goal": "Eksik müşteri bilgilerini korumak için 'left join' uygulayın."},
            {"type": "concat", "goal": "Farklı aylara ait iki satış tablosunu alt alta (concatenate) ekleyin."},
            {"type": "suffix", "goal": "Çakışan sütun isimleri için anlamlı sonekler (_left, _right) ekleyin."}
        ]
    },

    # --- DATA MANIPULATION 4 ---
    {
        "id": "manipulation-4",
        "title": "Zaman Serisi Analizi",
        "difficulty": "Advanced",
        "description": "Zaman damgalı veriler üzerinde trend ve hareketli ortalama analizleri yapın.",
        "dataset": "stock_prices.csv",
        "steps": [
            {"type": "resample", "goal": "Günlük verileri haftalık ortalamalara (resample) dönüştürün."},
            {"type": "rolling", "goal": "7 günlük hareketli ortalama (rolling window) hesaplayarak trendi gözlemleyin."},
            {"type": "shift", "goal": "Bir önceki günün kapanış fiyatını yeni bir sütun (lag) olarak ekleyin."},
            {"type": "extract", "goal": "Tarih verisinden 'Haftanın Günü' ve 'Ay' bilgilerini yeni sütun olarak türetin."}
        ]
    },

    # --- VISUALIZATION 1 ---
    {
        "id": "visualization-1",
        "title": "Dağılım ve Değişken Analizi",
        "difficulty": "Beginner",
        "description": "Verinin nasıl dağıldığını anlamak için temel grafikler oluşturun.",
        "dataset": "exam_scores.csv",
        "steps": [
            {"type": "hist", "goal": "Sınav notlarının dağılımını gösteren bir histogram çizin."},
            {"type": "box", "goal": "Aykırı değerleri (outliers) görmek için bir Box Plot oluşturun."},
            {"type": "kde", "goal": "Yoğunluk grafiği (KDE) ile verinin sürekliliğini inceleyin."},
            {"type": "violin", "goal": "Kategorilere göre not dağılımını Violin Plot ile karşılaştırın."}
        ]
    },

    # --- VISUALIZATION 2 ---
    {
        "id": "visualization-2",
        "title": "İlişki ve Korelasyon Görselleştirme",
        "difficulty": "Intermediate",
        "description": "Değişkenler arasındaki bağlantıları ve korelasyonları keşfedin.",
        "dataset": "house_pricing.csv",
        "steps": [
            {"type": "scatter", "goal": "Metrekare ve fiyat arasındaki ilişkiyi gösteren bir Scatter Plot çizin."},
            {"type": "heatmap", "goal": "Korelasyon matrisini bir Isı Haritası (Heatmap) üzerinde gösterin."},
            {"type": "reg", "goal": "Scatter plot üzerine regresyon doğrusu ekleyerek eğilimi analiz edin."},
            {"type": "pair", "goal": "Tüm sayısal değişkenlerin birbirleriyle ilişkisini gösteren bir Pair Plot oluşturun."}
        ]
    },

    # --- VISUALIZATION 3 ---
    {
        "id": "visualization-3",
        "title": "Kategorik Karşılaştırmalar",
        "difficulty": "Intermediate",
        "description": "Farklı gruplar arasındaki farkları görsel olarak raporlayın.",
        "dataset": "survey_results.csv",
        "steps": [
            {"type": "count", "goal": "Anket yanıtlarının frekansını gösteren bir Count Plot çizin."},
            {"type": "bar", "goal": "Eğitim seviyesine göre ortalama gelirleri gösteren bir Bar Plot oluşturun."},
            {"type": "pie", "goal": "Pazar payı dağılımını bir Pasta Grafiği (Pie Chart) ile gösterin."},
            {"type": "stack", "goal": "Şehirlere göre ürün tercihlerini yığılmış (Stacked) bar grafik ile karşılaştırın."}
        ]
    }
]
