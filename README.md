# THYAO: Hareketli Ortalama Stratejisi Backtest'i

Python ile BIST'te işlem gören THYAO hissesinin 2021-2025 arasındaki günlük fiyatlarını kullanarak basit bir **20/50 günlük hareketli ortalama stratejisini** geçmiş veriyle test ettim ve sonucu hisseyi hiç satmadan tutmakla (buy-and-hold) karşılaştırdım.

> Bu çalışma bir öğrenme projesidir, yatırım tavsiyesi değildir.

## Soru

Kısa dönem (20 gün) ortalama fiyat uzun dönem (50 gün) ortalamanın üstüne çıkınca hisse alıp altına inince satmak, hisseyi 5 yıl boyunca tutmaktan daha çok kazandırır mıydı?

## Veri

- Kaynak: Yahoo Finance (`yfinance` kütüphanesi), sembol `THYAO.IS`
- Dönem: 2021-01-04 ile 2025-12-31, 1250 işlem günü
- Kullanılan alan: günlük kapanış fiyatı

## Yöntem

1. Günlük getiriyi hesapladım: her günün kapanışının bir önceki güne göre yüzde değişimi.
2. Kapanış fiyatının 20 ve 50 günlük hareketli ortalamasını çıkardım.
3. Kural: 20 günlük ortalama 50 günlükten büyükse hissede ol (sinyal 1), değilse dışarıda kal (sinyal 0). Ortalamaların hesaplanamadığı ilk 49 gün strateji hissenin dışında.
4. Sinyal günün kapanışında belli olduğu için sinyali **1 gün kaydırdım**: dünün sinyali bugünün getirisine uygulanır. Böylece sinyalin oluştuğu günün getirisini kazanılmış saymıyorum.
5. Günlük getirileri çarparak birleştirdim (birikimli getiri) ve 1 TL ile başlasaydık ne olurdu hesapladım.

## Sonuç

![Strateji ve buy-and-hold karşılaştırması](grafik.png)

Strateji 5 yılda 100 TL'yi 1303 TL'ye, buy-and-hold ise 2168 TL'ye çıkardı. Strateji zamanın %61,4'ünde hissedeydi ve hissede olduğu günlerin ortalama getirisi daha yüksekti (günlük yaklaşık %0,38, dışarıdayken %0,13), ama hissede olmadığı günlerdeki kazançlardan faydalanamadı.

Neden geçemedi: hareketli ortalamalar geçmiş günlerin ortalaması olduğu için fiyat sert yükselince geriden gelir (gecikme). Sinyal yükselişin büyük kısmı geçtikten sonra 1 oluyor. Ayrıca hissenin dışında kalınan günlerde para nakitte tutulup getirisi 0 varsayıldı, o günlerde hisse ortalama olarak yine kazandırmış.

## Veride fark ettiğim bir detay

2023-02-15 tarihinde günlük getiri yaklaşık %21,7 görünüyor. Bu tek günlük bir hareket değil: Borsa İstanbul'da sert düşüş sonrası işlemler bir hafta durdu, tabloda 8 Şubat'tan sonra doğrudan 15 Şubat geliyor ve bu getiri bir haftalık değişimi tek güne yansıtıyor. Aynı boşluk GARAN verisinde de çıktı, yani veri hatası değil, piyasanın kendisiyle ilgili. Bu günü silmeden olduğu gibi bıraktım.

## Sınırlamalar

- **İşlem maliyeti yok:** Komisyon, hizmet bedeli ve varsa vergi hesaba katılmadı. Strateji çok al-sat yaptığı için gerçekte sonuç daha da düşük olurdu.
- **Nakdin getirisi 0 alındı:** Hisse dışındayken para günlük faizde değerlendirilebilirdi. Bu stratejinin sonucunu yukarı çekerdi.
- **Tek hisse, tek dönem:** THYAO bu dönemde 1 TL'yi yaklaşık 21,7 TL'ye çıkardı, çok güçlü bir yükseliş. Böyle bir hissede hisse dışında kalmak pahalıya mal olur. Hisse yatay gitseydi fark küçülürdü ve nakit faiziyle strateji öne bile geçebilirdi. Sonuçlar başka hisse ve dönemlerde farklı çıkabilir.
- Geçmişte işleyen bir kuralın gelecekte de işleyeceğinin garantisi yok.

## Dosyalar

- `backtest.py`: tüm analiz kodu, adım adım açıklamalarıyla
- `grafik.png`: karşılaştırma grafiği

## Çalıştırmak için

```
pip install yfinance pandas matplotlib
python backtest.py
```

(`backtest.py`'nin en üstündeki sertifika ayarı benim bilgisayarımdaki klasör adından kaynaklanan teknik bir çözümdü, kendi bilgisayarında gerekmez.)
