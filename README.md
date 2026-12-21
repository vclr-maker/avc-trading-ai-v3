# AVC TRADING AI V3.1 — TradingView Hybrid Mobile

Android + GitHub + Streamlit Community Cloud üzerinde çalışacak şekilde hazırlanmış hibrit analiz paneli.

## V3.1 yenilikleri
- TradingView Advanced Real-Time Chart Web Component gömülü grafik.
- Altın, gümüş, WTI ve Brent için TradingView sembol eşleştirmeleri.
- 1m, 5m, 15m, 30m, 1h, 4h, günlük ve haftalık grafik aralıkları.
- TradingView grafiğinin altında AVC teknik analiz, destek/direnç ve risk paneli.
- TradingView Pine Editor'a eklenmek üzere örnek EMA + RSI + MACD + ATR stratejisi (`strategies/avc_ema_rsi_atr_strategy.pine`).
- Pine dosyasını uygulamadan indirme ve TradingView Supercharts'ı açma bağlantısı.

## Önemli veri ayrımı
TradingView gömülü grafik kendi TradingView veri akışını kullanır. Widget'ın OHLC mum verisi bu Streamlit uygulamasındaki Python koduna aktarılmaz. Bu nedenle mevcut AVC BUY/SELL/WAIT, RSI, MACD, ATR ve destek/direnç hesaplamaları hâlâ Yahoo Finance vadeli işlem verisiyle üretilir. Bunlar TradingView grafiğiyle birebir aynı sembol veya fiyat olmayabilir. Ekranda bu ayrım açıkça belirtilir.

TradingView'in ücretsiz gömülü widget'ı grafik içindir. Pine Editor ve Strategy Tester TradingView'in kendi Supercharts sayfasında kullanılır; uygulama içine gömülmez. Advanced Charts/Trading Platform kütüphaneleri kişisel/deneme projeleri için genel olarak sağlanmadığından bu projede resmi ücretsiz widget tercih edilmiştir.

## Pine stratejisini grafiğe ekleme (Android)
1. AVC uygulamasında Pine Script bölümüne gel veya `strategies/avc_ema_rsi_atr_strategy.pine` dosyasını indir.
2. TradingView Supercharts bağlantısını aç.
3. Pine Editor'ı aç; kodu yapıştır.
4. Save ve Add to chart seç.
5. Strategy Tester bölümünde geçmiş sonuçları incele.
6. Farklı sembol ve zaman dilimlerinde, komisyon ve kayma varsayımlarını değiştirerek test et.

Strateji örnek amaçlıdır; kârlılık garantisi yoktur. Kod strateji simülasyonu üretir, AVC uygulaması veya broker hesabına emir göndermez.

## Güvenlik ve çalışma modu
- Analiz modu; MT5 bağlantısı, broker kimlik bilgisi ve gerçek emir gönderimi yoktur.
- Risk hesaplayıcısı kullanıcı girdisine dayanır. Varsayılan lot başına fiyat birimi değeri örnektir; broker kontrat/tick değeri doğrulanmadan kullanılamaz.

## Android'den güncelleme
1. ZIP'i indirip çıkar.
2. GitHub'daki `avc-trading-ai-v3` deposunu aç.
3. Eski dosyaları yeni ZIP'teki dosyalarla değiştir; `app.py` depo ana dizininde kalmalı.
4. `strategies` klasörünü ve içindeki `.pine` dosyasını da yükle.
5. Commit changes yap.
6. Streamlit Community Cloud'da uygulama çoğunlukla otomatik yeniden başlar. Başlamazsa Manage app > Reboot.

## Gereksinimler
`pip install -r requirements.txt`

Streamlit Cloud giriş dosyası: `app.py`.
