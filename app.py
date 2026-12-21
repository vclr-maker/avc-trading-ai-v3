import html
from datetime import datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from data import ASSETS, download_market_data
from indicators import add_indicators, build_signal
from news import get_market_news
from risk import calculate_risk

st.set_page_config(page_title="AVC TRADING AI V3", page_icon="📈", layout="wide")
st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: #0b1220; }
[data-testid="stHeader"] { background: rgba(11,18,32,.92); }
[data-testid="stMetric"] { background:#111c2e; border:1px solid #25344b; padding:12px; border-radius:12px; }
.block-container { padding-top:1.1rem; padding-bottom:2rem; max-width:1500px; }
.tv-wrap { border:1px solid #26364d; border-radius:14px; overflow:hidden; background:#0b1220; }
.small-note { color:#9aa9bd; font-size: .82rem; }
</style>
""", unsafe_allow_html=True)

st.title("📈 AVC TRADING AI V3")
st.caption("TradingView grafik + AVC analiz paneli | Android uyumlu | Yalnızca analiz — otomatik emir kapalı")

TV_ASSETS = {
    "Altın (XAUUSD)": {"tv": "OANDA:XAUUSD", "analysis": "GC=F", "url": "https://www.tradingview.com/chart/?symbol=OANDA%3AXAUUSD"},
    "Gümüş (XAGUSD)": {"tv": "OANDA:XAGUSD", "analysis": "SI=F", "url": "https://www.tradingview.com/chart/?symbol=OANDA%3AXAGUSD"},
    "WTI Petrol": {"tv": "TVC:USOIL", "analysis": "CL=F", "url": "https://www.tradingview.com/chart/?symbol=TVC%3AUSOIL"},
    "Brent Petrol": {"tv": "TVC:UKOIL", "analysis": "BZ=F", "url": "https://www.tradingview.com/chart/?symbol=TVC%3AUKOIL"},
}
TIMEFRAMES = {"1 Dakika": "1", "5 Dakika": "5", "15 Dakika": "15", "30 Dakika": "30", "1 Saat": "60", "4 Saat": "240", "Günlük": "1D", "Haftalık": "1W"}

with st.sidebar:
    st.header("Piyasa")
    asset_label = st.selectbox("Enstrüman", list(TV_ASSETS.keys()), index=0)
    timeframe_label = st.selectbox("Grafik zaman dilimi", list(TIMEFRAMES.keys()), index=2)
    st.caption("Grafik TradingView tarafından sağlanır. Sembolün veri sağlayıcısını grafiğin üst kısmından değiştirebilirsin.")
    st.divider()
    st.header("AVC risk hesaplayıcı")
    balance = st.number_input("Bakiye (USD)", min_value=1.0, value=840.0, step=10.0)
    risk_pct = st.number_input("Risk (%)", min_value=0.01, max_value=5.0, value=0.25, step=0.05)
    stop_distance = st.number_input("Stop mesafesi (fiyat birimi)", min_value=0.0001, value=5.0, step=0.1)
    unit_value = st.number_input("1 lot için 1 fiyat biriminin USD değeri", min_value=0.0001, value=100.0, step=1.0,
        help="Örnek varsayımdır. Broker kontrat/tick değerinden doğrulayın.")
    risk = calculate_risk(balance, risk_pct, stop_distance, unit_value)
    st.metric("Risk bütçesi", f"${risk['risk_cash']:.2f}")
    st.metric("Teorik lot", f"{risk['lot']:.4f}")
    st.caption("Teorik hesap. Broker minimum lot, kontrat büyüklüğü ve tick değeri doğrulanmadan işlem boyutu olarak kullanmayın.")

asset = TV_ASSETS[asset_label]
symbol = asset["tv"]
interval = TIMEFRAMES[timeframe_label]

st.markdown(f"### {asset_label} · TradingView grafiği")
chart_html = f'''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="margin:0;background:#0b1220;">
<script type="module" src="https://widgets.tradingview-widget.com/w/en/tv-advanced-chart.js"></script>
<tv-advanced-chart symbol="{html.escape(symbol)}" interval="{html.escape(interval)}" theme="dark" autosize="true" style="width:100%;height:640px;display:block;"></tv-advanced-chart>
</body></html>'''
components.html(chart_html, height=650, scrolling=False)
st.markdown(f'<div class="small-note">Grafik sembolü: <b>{html.escape(symbol)}</b> · Kaynak: TradingView · <a href="{asset["url"]}" target="_blank" rel="noopener">TradingView Supercharts\'ta aç</a></div>', unsafe_allow_html=True)
st.caption("TradingView widget fiyat ve grafik gösterimidir. Gömülü widget'ın OHLC verisi Python analiz motoruna aktarılmaz. Pine Editor ve Strategy Tester, TradingView Supercharts üzerinde kullanılır.")

st.divider()
st.subheader("AVC analiz paneli")
st.warning("Şeffaf veri ayrımı: Aşağıdaki otomatik göstergeler ve BUY/SELL/WAIT değerlendirmesi mevcut projedeki Yahoo Finance vadeli işlem verisiyle hesaplanır; TradingView grafiğiyle aynı sembol/veri akışı olmak zorunda değildir.")

analysis_symbol = asset["analysis"]
analysis_name = {"GC=F": "Altın vadeli (GC=F)", "SI=F": "Gümüş vadeli (SI=F)", "CL=F": "WTI vadeli (CL=F)", "BZ=F": "Brent vadeli (BZ=F)"}[analysis_symbol]
analysis_timeframe = "15 Dakika" if timeframe_label in ("1 Dakika", "5 Dakika", "15 Dakika", "30 Dakika") else ("1 Saat" if timeframe_label in ("1 Saat", "4 Saat") else "Günlük")
lookback = "3 Ay"

with st.spinner("AVC teknik göstergeleri hesaplanıyor..."):
    raw, note = download_market_data(analysis_symbol, analysis_timeframe, lookback)

if raw.empty:
    st.info("AVC hesaplama verisi şu anda alınamadı. TradingView grafiği bundan bağımsız olarak görüntülenebilir.")
else:
    df = add_indicators(raw)
    if not df.empty:
        last = df.iloc[-1]
        signal, score, reason = build_signal(last)
        price = float(last["Close"])
        previous = float(df["Close"].iloc[-2]) if len(df) > 1 else price
        change = price - previous
        change_pct = change / previous * 100 if previous else 0
        a, b, c, d = st.columns(4)
        a.metric("AVC hesaplama fiyatı", f"{price:,.2f}", f"{change:+.2f} ({change_pct:+.2f}%)")
        b.metric("Teknik görünüm", signal, f"Puan: {score:+d}")
        c.metric("RSI (14)", f"{last['RSI']:.1f}")
        d.metric("ATR (14)", f"{last['ATR']:.2f}")
        recent = df.tail(20)
        x, y, z = st.columns(3)
        x.metric("Yakın destek · 20 bar", f"{float(recent['Low'].min()):,.2f}")
        y.metric("Yakın direnç · 20 bar", f"{float(recent['High'].max()):,.2f}")
        z.metric("MACD", f"{last['MACD']:.4f}")
        if signal == "BUY": st.success("BUY eğilimli teknik görünüm. Emir değildir, garanti değildir.")
        elif signal == "SELL": st.error("SELL eğilimli teknik görünüm. Emir değildir, garanti değildir.")
        else: st.info("WAIT: Göstergeler net yön birliği oluşturmuyor.")
        st.write(reason)
        with st.expander("Son gösterge değerleri"):
            st.dataframe(df[["Close", "EMA20", "EMA50", "EMA200", "RSI", "MACD", "ATR"]].tail(10), use_container_width=True)
        st.caption(f"AVC hesaplama veri kaynağı: {analysis_name} · {note}")

st.divider()
st.subheader("TradingView stratejisi · Pine Script")
st.write("Aşağıdaki örnek stratejiyi TradingView Supercharts içindeki Pine Editor'a kopyalayıp grafiğe ekleyebilirsin. Önce geçmiş veride Strategy Tester ile test et; gerçek emir göndermez.")
pine_path = Path(__file__).parent / "strategies" / "avc_ema_rsi_atr_strategy.pine"
pine_code = pine_path.read_text(encoding="utf-8") if pine_path.exists() else "Strateji dosyası bulunamadı."
st.code(pine_code, language="pine")
col1, col2 = st.columns(2)
col1.link_button("TradingView Supercharts'ı aç", asset["url"], use_container_width=True)
col2.download_button("Pine Script dosyasını indir", pine_code, file_name="AVC_EMA_RSI_ATR_Strategy.pine", mime="text/plain", use_container_width=True)
st.caption("Pine stratejileri TradingView hesabında Pine Editor'a eklenir. Gömülü grafikte Pine Editor/Strategy Tester çalışmaz. Strateji geçmiş performansı gelecekteki sonucu garanti etmez.")

st.divider()
st.subheader("Küresel piyasa haber akışı")
st.caption("Haber başlıkları bilgi amaçlıdır; otomatik doğrulanmış işlem sinyali değildir.")
news = get_market_news()
if news:
    for item in news:
        st.markdown(f"- **{item['source']}** · {item['date']} · [{item['title']}]({item['link']})")
else:
    st.info("Haber akışı şu anda alınamadı; daha sonra yeniden deneyin.")

st.divider()
st.caption(f"Son sorgu: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')} · AVC TRADING AI V3.1.0")
st.caption("Analiz/eğitim amaçlıdır. MT5 bağlantısı, broker hesabı, gerçek hesap erişimi veya otomatik emir gönderimi yoktur.")
