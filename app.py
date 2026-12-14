import os
from datetime import datetime, date, timedelta
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

st.set_page_config(
    page_title="3 Gün",
    page_icon="🌈",
    layout="centered",
)

# Rengarenk arka plan ve buton stilleri
st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 35%, #a1c4fd 75%, #c2e9fb 100%);
            background-attachment: fixed;
        }
        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.72);
            backdrop-filter: blur(8px);
            padding: 18px;
            border-radius: 18px;
            border: 2px solid rgba(255, 255, 255, 0.9);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.08);
        }
        div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
            background: linear-gradient(90deg, #ff5e62 0%, #ff9966 33%, #8e54e9 66%, #4776e6 100%);
            color: #ffffff;
            font-weight: 700;
            border: none;
            border-radius: 12px;
            padding: 10px 16px;
            box-shadow: 0 6px 16px rgba(142, 84, 233, 0.25);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 20px rgba(255, 94, 98, 0.35);
            color: #ffffff;
        }
        div[data-testid="stImage"] img {
            border-radius: 14px;
            border: 3px solid #ffffff;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

KLASOR_ADI = "ani_fotograflari"
ZAMAN_DOSYASI = os.path.join(KLASOR_ADI, "baslangic_zamani.txt")
os.makedirs(KLASOR_ADI, exist_ok=True)


def baslangic_zamani_al():
    # Uygulama kapalıyken bile zamanın kesintisiz akması için sabit başlangıç zamanını dosyada tut
    if os.path.exists(ZAMAN_DOSYASI):
        with open(ZAMAN_DOSYASI, "r", encoding="utf-8") as f:
            icerik = f.read().strip()
            if icerik:
                return datetime.fromisoformat(icerik)

    # İlk çalıştırmada tam 3 gün önceyi başlangıç noktası yap ve kaydet
    ilk_baslangic = datetime.now() - timedelta(days=3)
    with open(ZAMAN_DOSYASI, "w", encoding="utf-8") as f:
        f.write(ilk_baslangic.isoformat())
    return ilk_baslangic


baslangic_dt = baslangic_zamani_al()
baslangic_ms = int(baslangic_dt.timestamp() * 1000)

# --- EN ÜSTTE RENGARENK KOCAMAN GÜN SAYACI ---
sayac_html = f"""
<div style="
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    text-align: center;
    padding: 26px 14px;
    margin: 6px 0 12px 0;
    border-radius: 24px;
    background: linear-gradient(120deg, #ff5f6d, #ffc371, #4facfe, #00f2fe, #b721ff);
    background-size: 300% 300%;
    animation: renkAkisi 8s ease infinite;
    box-shadow: 0 14px 30px rgba(0, 0, 0, 0.15);
">
    <div style="
        background: rgba(255, 255, 255, 0.88);
        border-radius: 18px;
        padding: 18px 12px;
    ">
        <div style="
            font-size: 84px;
            font-weight: 900;
            line-height: 1;
            letter-spacing: -2px;
            background: linear-gradient(90deg, #ff2a85, #ff7b00, #00b4db, #7f00ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        ">
            <span id="gun_sayisi">3</span> <span style="font-size: 40px; font-weight: 800;">GÜN</span>
        </div>
        <div id="alt_zaman" style="
            font-size: 15px;
            font-weight: 700;
            color: #333333;
            margin-top: 10px;
            font-variant-numeric: tabular-nums;
        ">
            00:00:00
        </div>
    </div>
</div>

<style>
@keyframes renkAkisi {{
    0% {{ background-position: 0% 50%; }}
    50% {{ background-position: 100% 50%; }}
    100% {{ background-position: 0% 50%; }}
}}
</style>

<script>
const startMs = {baslangic_ms};

function ikiBasamak(n) {{
    return String(n).padStart(2, "0");
}}

function sayaciGuncelle() {{
    const farkSn = Math.max(0, Math.floor((Date.now() - startMs) / 1000));

    const gun = Math.floor(farkSn / 86400);
    const saat = Math.floor((farkSn % 86400) / 3600);
    const dakika = Math.floor((farkSn % 3600) / 60);
    const saniye = farkSn % 60;

    document.getElementById("gun_sayisi").textContent = gun.toLocaleString("tr-TR");
    document.getElementById("alt_zaman").textContent =
        `${{ikiBasamak(saat)}}:${{ikiBasamak(dakika)}}:${{ikiBasamak(saniye)}}`;
}}

sayaciGuncelle();
setInterval(sayaciGuncelle, 1000);
</script>
"""

components.html(sayac_html, height=185)

# --- FOTOĞRAF YÜKLEME ---
with st.form("foto_yukleme", clear_on_submit=True):
    dosya = st.file_uploader("Fotoğraf yükle", type=["jpg", "jpeg", "png", "webp"])
    ekle = st.form_submit_button("Yükle", use_container_width=True)

    if ekle and dosya is not None:
        img = Image.open(dosya).convert("RGB")
        dosya_adi = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        img.save(os.path.join(KLASOR_ADI, dosya_adi), format="JPEG", quality=90)
        st.rerun()

# --- FOTOĞRAFLAR ---
resimler = [
    f
    for f in sorted(os.listdir(KLASOR_ADI), reverse=True)
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
]

if resimler:
    sutunlar = st.columns(2)
    for idx, dosya_adi in enumerate(resimler):
        yol = os.path.join(KLASOR_ADI, dosya_adi)
        with sutunlar[idx % 2]:
            st.image(yol, use_container_width=True)
            st.caption(date.today().strftime("%d.%m.%Y"))
            if st.button("Sil", key=f"sil_{dosya_adi}"):
                os.remove(yol)
                st.rerun()
