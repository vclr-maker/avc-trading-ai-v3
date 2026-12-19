# AVC TRADING AI V3 — MOBILE CLOUD

Android telefonla GitHub + Streamlit Community Cloud üzerinden yayınlanabilen analiz paneli.

## İçerik
- Altın `GC=F`, gümüş `SI=F`, WTI `CL=F`, Brent `BZ=F`
- 15 dakika, 1 saat ve günlük grafik
- EMA 20/50/200, RSI, MACD, ATR, Bollinger bantları
- Teknik BUY / SELL / WAIT görünümü ve gerekçesi
- Son 20 barın yaklaşık destek/direnç aralığı
- Kullanıcı girdilerine bağlı risk ve teorik lot hesaplayıcısı
- Altın, gümüş, petrol ve makro başlıklı RSS haberleri

## Güvenlik
- Analiz modudur; MT5 bağlantısı ve emir gönderimi yoktur.
- Gerçek hesap erişimi yoktur.
- Broker kullanıcı adı/şifresi veya API anahtarı gerektirmez.

## Veri uyarısı
Yahoo Finance vadeli işlem sembolleri, aracı kurumun XAUUSD/XAGUSD/CFD fiyatlarıyla birebir aynı değildir. Veri gecikmeli veya eksik olabilir. 15 dakika ve saatlik verinin geçmiş uzunluğu sağlayıcı tarafından sınırlandırılır. Ücretsiz bulut uygulaması 7/24 arka plan servisi değildir; uykuya geçebilir ve açıldığında veri çeker.

## Android'den yayınlama
1. ZIP'i telefona indirip çıkarın.
2. GitHub'da yeni repository oluşturun (ör. `avc-trading-ai-v3`).
3. ZIP içindeki dosyaları repository ana dizinine yükleyin. `app.py`, `data.py`, `indicators.py`, `news.py`, `risk.py`, `requirements.txt` aynı seviyede olmalı.
4. Streamlit Community Cloud'a GitHub ile giriş yapın.
5. Create app > repository > branch `main` > main file `app.py` seçin.
6. Deploy'a basın. Açılan uygulama bağlantısını Android ana ekranına ekleyebilirsiniz.

## Risk hesaplayıcı
Lot hesabındaki “1 lot için 1 fiyat biriminin USD değeri” varsayılan 100'dür ve örnek amaçlıdır. Broker sözleşme büyüklüğü, tick size ve tick value değerleri doğrulanmadan işlem büyüklüğü için kullanılmamalıdır.

## Yerel başlatma
```bash
pip install -r requirements.txt
streamlit run app.py
```
