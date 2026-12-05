# --- Sertifika ayarı ---
# Klasör adımda Türkçe karakter (ö) olduğu için veri indirme kütüphanesi
# güvenlik sertifikasını bulamıyordu. Sertifikayı C:\certs klasörüne kopyalayıp
# programa oradan okumasını söylüyorum. Projeyle ilgisi yok, sadece teknik bir çözüm.
import os, shutil



os.makedirs(r"C:\certs", exist_ok=True)
shutil.copy(r"C:\Yeni klasör\Library\ssl\cacert.pem", r"C:\certs\cacert.pem")
os.environ["CURL_CA_BUNDLE"] = r"C:\certs\cacert.pem"
os.environ["SSL_CERT_FILE"] = r"C:\certs\cacert.pem"

import yfinance as yf

# --- Veriyi çekme ---
# THYAO'nun 2021-2026 arası günlük fiyatlarını (açılış, kapanış, en yüksek,
# en düşük, hacim) Yahoo Finance'ten indirip "veri" tablosuna koyuyorum.

veri = yf.download("THYAO.IS", start="2021-01-01", end="2026-01-01")
print(veri.head())   # tablonun ilk 5 satırı
print(veri.shape)    # (satır sayısı, sütun sayısı)

# --- Günlük getiri ---
# Her günün kapanışının, bir önceki güne göre yüzde değişimi:
# (bugünkü kapanış - dünkü kapanış) / dünkü kapanış
# İlk günün "dünü" olmadığı için ilk satır NaN (boş) çıkar.

veri["getiri"] = veri["Close"].pct_change()
print(veri[["Close", "getiri"]].head())

# Getirinin özeti: ortalama (mean) ve standart sapma (std, yani volatilite/risk),
# en küçük ve en büyük değerler, çeyreklikler.

print(veri["getiri"].describe())

# --- Şüpheli günü inceleme ---
# En büyük günlük getirinin olduğu tarih.

print(veri["getiri"].idxmax())

# En büyük 3 günlük getiri.

print(veri["getiri"].nlargest(3))

# 2023-02-15 öncesinde tarih boşluğu var (borsa bir hafta kapalıydı).
# borsadaki sert düşüş sebebiyle devre kesici çalıştı (internetten bulduğum sonuç)
# Bu yüzden o günün %21'lik getirisi aslında bir haftalık değişim.

print(veri.loc["2023-02-01":"2023-02-20", ["Close", "getiri"]]) 

# Kapanış fiyatının 20 ve 50 günlük hareketli ortalaması

veri["ort20"] = veri["Close"].rolling(20).mean()
veri["ort50"] = veri["Close"].rolling(50).mean()
print(veri[["Close", "ort20", "ort50"]].head(25))

#hisseyi elde tutma ve dışarıda kalma  kararı 1 ise tut 0 ise dışarıda kal
#(20 günlük ortalama 50den büyükse tut değilse dışarıda kal )

veri["sinyal"] = (veri["ort20"] > veri["ort50"]).astype(int)
print(veri[["ort20", "ort50", "sinyal"]].iloc[45:60])

# Sinyal günün kapanışında belli olur, o gün işlem yapamayız. Bu yüzden sinyali 1 gün
# kaydırıyoruz (shift(1)): dünün sinyali bugünün getirisine uygulanır.

veri["strateji"] =veri["sinyal"].shift(1)*veri["getiri"]
print(veri[["getiri", "sinyal", "strateji"]].iloc[48:56])

# Stratejinin günlük getirilerini birleştiriyorum: her günün (1 + getiri) çarpanını
# birbiriyle çarpıyorum (cumprod). 1 TL ile başlasak strateji sonunda kaç TL olurdu.

veri["strateji_kum"] = (1 + veri["strateji"]).cumprod()
print(veri["strateji_kum"].tail())

# Kıyas: sinyale bakmadan hisseyi 5 yıl hiç satmadan tutsaydık (buy-and-hold)
# 1 TL kaç TL olurdu. Stratejiyi bununla karşılaştırıyorum.

veri["bh_kum"] = (1 + veri["getiri"]).cumprod()
print(veri[["strateji_kum", "bh_kum"]].tail())

# Sinyalin ortalaması = günlerin yüzde kaçında sinyal 1 (strateji hissede).
# Sinyal sadece 0 ve 1'lerden oluştuğu için ortalama bu oranı verir.

print(veri["sinyal"].mean())

# Günleri "dünün sinyali 0 olanlar" ve "dünün sinyali 1 olanlar" diye ikiye ayırıp
# her grubun ortalama günlük getirisini hesaplıyorum. Strateji hisse dışındayken
# (sinyal 0) hisse ne kadar kazandırmış, bunu görmek için.

print(veri.groupby(veri["sinyal"].shift(1))["getiri"].mean())

# İlk, ham grafik: iki yöntemin birikimli getirisini aynı çizimde görmek için.

veri[["strateji_kum", "bh_kum"]].plot()

# README için grafiği düzenliyorum: sütunlara okunur isimler veriyorum
# (lejanttaki parantezler kaybolsun diye) ve başlık ile eksen etiketi ekliyorum.

grafik = veri[["strateji_kum", "bh_kum"]].copy()
grafik.columns = ["Strateji (20/50 ortalama)", "Buy-and-hold"]

ax = grafik.plot(figsize=(10, 5), title="THYAO, 2021-2025: 20/50 günlük ortalama stratejisi ile buy-and-hold karşılaştırması")
ax.set_ylabel("1 TL'nin değeri (TL)")

# "Strateji 5 yılda 100 TL'yi 1303 TL'ye, buy-and-hold ise 2168 TL'ye çıkardı. 
# Strateji zamanın %61,4'ünde hissedeydi ve hissede olduğu günlerin ortalama getirisi daha yüksekti, 
# ama olmadığı günlerdeki kazançlardan faydalanamadı. "
# Neden geçemedi: hareketli ortalamalar geçmiş günlerin ortalaması olduğu için
# fiyat sert yükselince geriden gelir (gecikme). Sinyal yükselişin büyük kısmı
# geçtikten sonra 1 oluyor, ayrıca hissenin dışında kalınan günlerde (para nakitte,
