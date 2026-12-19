import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
from data import ASSETS, download_market_data
from indicators import add_indicators, build_signal
from news import get_market_news
from risk import calculate_risk

st.set_page_config(page_title="AVC TRADING AI V3", page_icon="📊", layout="wide")
st.title("📊 AVC TRADING AI V3")
st.caption("Android uyumlu piyasa analiz paneli | Analiz modu | Otomatik emir kapalı")

st.warning(
    "Veriler Yahoo Finance vadeli işlem sembollerinden gelir; Exbina CFD kotasyonu değildir. "
    "Gecikme ve veri kesintisi olabilir. İşlem öncesinde aracı kurum fiyatını kontrol edin."
)

with st.sidebar:
    st.header("Piyasa")
    asset_label = st.selectbox("Enstrüman", list(ASSETS))
    timeframe = st.selectbox("Zaman dilimi", ["15 Dakika", "1 Saat", "Günlük"])
    lookback = st.selectbox("Veri aralığı", ["1 Ay", "3 Ay", "6 Ay", "1 Yıl"], index=1)
    if st.button("Veriyi yenile", use_container_width=True):
        download_market_data.clear()
        get_market_news.clear()
        st.rerun()

    st.divider()
    st.header("Risk hesaplayıcı")
    balance = st.number_input("Bakiye (USD)", min_value=1.0, value=840.0, step=10.0)
    risk_pct = st.number_input("Risk (%)", min_value=0.01, max_value=5.0, value=0.25, step=0.05)
    stop_distance = st.number_input("Stop mesafesi (fiyat birimi)", min_value=0.0001, value=5.0, step=0.1)
    unit_value = st.number_input(
        "1 lot için 1 fiyat biriminin USD değeri",
        min_value=0.0001, value=100.0, step=1.0,
        help="Örnek varsayımdır. Broker kontrat/tick değerinden doğrulayın."
    )
    risk = calculate_risk(balance, risk_pct, stop_distance, unit_value)
    st.metric("Risk bütçesi", f"${risk['risk_cash']:.2f}")
    st.metric("Teorik lot", f"{risk['lot']:.4f}")
    st.caption("Lot hesabı yalnızca girilen varsayımlara dayanır; broker sözleşme özellikleri doğrulanmadan kullanılmamalıdır.")

symbol = ASSETS[asset_label]
raw, note = download_market_data(symbol, timeframe, lookback)

if raw.empty:
    st.error("Veri alınamadı. Biraz sonra tekrar deneyin veya farklı zaman dilimi seçin.")
    st.caption(note)
    st.stop()

df = add_indicators(raw)
if df.empty:
    st.error("Gösterge hesaplamak için yeterli veri bulunamadı.")
    st.stop()

last = df.iloc[-1]
signal, score, reason = build_signal(last)
price = float(last["Close"])
previous = float(df["Close"].iloc[-2]) if len(df) > 1 else price
change = price - previous
change_pct = change / previous * 100 if previous else 0

a, b, c, d = st.columns(4)
a.metric("Son fiyat", f"{price:,.2f}", f"{change:+.2f} ({change_pct:+.2f}%)")
b.metric("Teknik görünüm", signal, f"Puan: {score:+d}")
c.metric("RSI (14)", f"{last['RSI']:.1f}")
d.metric("ATR (14)", f"{last['ATR']:.2f}")

st.subheader(f"{asset_label} · {timeframe}")
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05, row_heights=[0.72, 0.28])
fig.add_trace(go.Candlestick(
    x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"], name="Fiyat"
), row=1, col=1)
for col, label in [("EMA20", "EMA 20"), ("EMA50", "EMA 50"), ("EMA200", "EMA 200")]:
    fig.add_trace(go.Scatter(x=df.index, y=df[col], name=label), row=1, col=1)
fig.add_trace(go.Scatter(x=df.index, y=df["BB_UPPER"], name="Bollinger üst", line=dict(dash="dot")), row=1, col=1)
fig.add_trace(go.Scatter(x=df.index, y=df["BB_LOWER"], name="Bollinger alt", line=dict(dash="dot")), row=1, col=1)
fig.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI"), row=2, col=1)
fig.add_hline(y=70, line_dash="dash", row=2, col=1)
fig.add_hline(y=30, line_dash="dash", row=2, col=1)
fig.update_layout(height=620, xaxis_rangeslider_visible=False, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig, use_container_width=True)

recent = df.tail(20)
support = float(recent["Low"].min())
resistance = float(recent["High"].max())
x, y, z = st.columns(3)
x.metric("Yakın destek · 20 bar", f"{support:,.2f}")
y.metric("Yakın direnç · 20 bar", f"{resistance:,.2f}")
z.metric("MACD", f"{last['MACD']:.4f}")

if signal == "BUY":
    st.success("BUY eğilimli teknik görünüm. Bu bir emir veya garanti değildir.")
elif signal == "SELL":
    st.error("SELL eğilimli teknik görünüm. Bu bir emir veya garanti değildir.")
else:
    st.info("WAIT: Göstergeler net yön birliği oluşturmuyor.")
st.write(reason)

with st.expander("Son gösterge değerleri"):
    st.dataframe(df[["Close", "EMA20", "EMA50", "EMA200", "RSI", "MACD", "ATR"]].tail(10), use_container_width=True)

st.caption(note)
st.divider()
st.subheader("Küresel piyasa haber akışı")
st.caption("RSS başlıkları otomatik doğrulanmış işlem sinyali değildir.")
news = get_market_news()
if news:
    for item in news:
        st.markdown(f"- **{item['source']}** · {item['date']} · [{item['title']}]({item['link']})")
else:
    st.info("Haber akışı şu anda alınamadı; daha sonra yeniden deneyin.")

st.divider()
st.caption(f"Son sorgu: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')} · AVC TRADING AI V3.0.0")
st.caption(
    "Yalnızca eğitim ve bilgilendirme amaçlıdır; yatırım tavsiyesi değildir. "
    "MT5 bağlantısı, gerçek hesap erişimi ve otomatik emir gönderimi bulunmaz."
)
