from csv_yukleme import *

# CSV dosyasını yükleyin ve işleyin
df = pd.read_csv('veriler.csv')
print(df.head())
