import os
from datetime import datetime, date
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

st.set_page_config(
    page_title="3 Gün",
    page_icon="📸",
    layout="centered",
)

BASLANGIC_SANIYE = 3 * 86400  # 3 gün üzerine sayar
KLASOR_ADI = "ani_fotograflari"
os.makedirs(KLASOR_ADI, exist_ok=True)

if "acilis_zamani_ms" not in st.session_state:
    st.session_state.acilis_zamani_ms = int(datetime.now().timestamp() * 1000)

# --- EN ÜSTTE KOCAMAN GÜN SAYACI ---
sayac_html = f"""
<div style="
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    text-align: center;
    padding: 24px 12px;
    margin: 6px 0 12px 0;
    border-radius: 20px;
    background: rgba(128, 128, 128, 0.12);
    border: 1px solid rgba(128, 128, 128, 0.22);
">
    <div style="
        font-size: 84px;
        font-weight: 900;
        line-height: 1;
        letter-spacing: -2px;
    ">
        <span id="gun_sayisi">3</span> <span style="font-size: 42px; font-weight: 700;">GÜN</span>
    </div>
    <div id="alt_zaman" style="
        font-size: 14px;
        opacity: 0.72;
        margin-top: 10px;
        font-variant-numeric: tabular-nums;
    ">
        00:00:00
    </div>
</div>

<script>
const bazSaniye = {BASLANGIC_SANIYE};
const acilisMs = {st.session_state.acilis_zamani_ms};

function ikiBasamak(n) {{
    return String(n).padStart(2, "0");
}}

function sayaciGuncelle() {{
    const ekSaniye = Math.max(0, Math.floor((Date.now() - acilisMs) / 1000));
    const toplamSn = bazSaniye + ekSaniye;

    const gun = Math.floor(toplamSn / 86400);
    const saat = Math.floor((toplamSn % 86400) / 3600);
    const dakika = Math.floor((toplamSn % 3600) / 60);
    const saniye = toplamSn % 60;

    document.getElementById("gun_sayisi").textContent = gun.toLocaleString("tr-TR");
    document.getElementById("alt_zaman").textContent =
        `${{ikiBasamak(saat)}}:${{ikiBasamak(dakika)}}:${{ikiBasamak(saniye)}}`;
}}

sayaciGuncelle();
setInterval(sayaciGuncelle, 1000);
</script>
"""

components.html(sayac_html, height=165)

st.divider()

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
