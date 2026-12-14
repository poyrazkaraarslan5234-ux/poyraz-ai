import os
import json
from datetime import datetime, date
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

st.set_page_config(
    page_title="Bizim Alanımız",
    page_icon="📸",
    layout="centered",
)

# --- BAŞLANGIÇ ZAMANI (4 Aralık 2026 Cuma, 23:12) ---
BASLANGIC_TARIHI = datetime(2026, 12, 4, 23, 12, 0)
KLASOR_ADI = "ani_fotograflari"
VERI_DOSYASI = os.path.join(KLASOR_ADI, "notlar.json")

os.makedirs(KLASOR_ADI, exist_ok=True)


def notlari_yukle():
    if os.path.exists(VERI_DOSYASI):
        with open(VERI_DOSYASI, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def notlari_kaydet(notlar):
    with open(VERI_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(notlar, f, ensure_ascii=False, indent=2)


if "yuklenen_galeri" not in st.session_state:
    st.session_state.yuklenen_galeri = []

# --- 1. KENDİLİĞİNDEN SAYAN CANLI SAYAÇ ---
st.title("Bizim Küçük Dünyamız")
st.caption("4 Aralık 2026 Cuma • 23:12'den beri geçen süre")

baslangic_ms = int(BASLANGIC_TARIHI.timestamp() * 1000)

sayac_html = f"""
<div style="
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin: 8px 0 12px 0;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
">
    <div style="background: rgba(128,128,128,0.12); border: 1px solid rgba(128,128,128,0.22); border-radius: 12px; padding: 14px 8px; text-align: center;">
        <div id="gun" style="font-size: 28px; font-weight: 700;">0</div>
        <div style="font-size: 13px; opacity: 0.75; margin-top: 2px;">Gün</div>
    </div>
    <div style="background: rgba(128,128,128,0.12); border: 1px solid rgba(128,128,128,0.22); border-radius: 12px; padding: 14px 8px; text-align: center;">
        <div id="saat" style="font-size: 28px; font-weight: 700;">00</div>
        <div style="font-size: 13px; opacity: 0.75; margin-top: 2px;">Saat</div>
    </div>
    <div style="background: rgba(128,128,128,0.12); border: 1px solid rgba(128,128,128,0.22); border-radius: 12px; padding: 14px 8px; text-align: center;">
        <div id="dakika" style="font-size: 28px; font-weight: 700;">00</div>
        <div style="font-size: 13px; opacity: 0.75; margin-top: 2px;">Dakika</div>
    </div>
    <div style="background: rgba(128,128,128,0.12); border: 1px solid rgba(128,128,128,0.22); border-radius: 12px; padding: 14px 8px; text-align: center;">
        <div id="saniye" style="font-size: 28px; font-weight: 700;">00</div>
        <div style="font-size: 13px; opacity: 0.75; margin-top: 2px;">Saniye</div>
    </div>
</div>

<script>
const startMs = {baslangic_ms};

function ikiBasamak(n) {{
    return String(n).padStart(2, "0");
}}

function sayaciGuncelle() {{
    const simdiMs = Date.now();
    let farkSn = Math.floor((simdiMs - startMs) / 1000);
    if (farkSn < 0) farkSn = 0;

    const gun = Math.floor(farkSn / 86400);
    const saat = Math.floor((farkSn % 86400) / 3600);
    const dakika = Math.floor((farkSn % 3600) / 60);
    const saniye = farkSn % 60;

    document.getElementById("gun").textContent = gun;
    document.getElementById("saat").textContent = ikiBasamak(saat);
    document.getElementById("dakika").textContent = ikiBasamak(dakika);
    document.getElementById("saniye").textContent = ikiBasamak(saniye);
}}

sayaciGuncelle();
setInterval(sayaciGuncelle, 1000);
</script>
"""

components.html(sayac_html, height=115)

st.divider()

# --- 2. UYGULAMA İÇİNDEN FOTOĞRAF YÜKLEME ---
st.subheader("➕ Uygulama İçinden Fotoğraf Yükle")

with st.form("foto_yukleme_formu", clear_on_submit=True):
    dosya = st.file_uploader(
        "Fotoğraf seçin",
        type=["jpg", "jpeg", "png", "webp"],
    )
    not_metni = st.text_input("Fotoğraf notu (isteğe bağlı)")
    gonder = st.form_submit_button("Albüme Yükle", use_container_width=True)

    if gonder:
        if dosya is not None:
            img = Image.open(dosya).convert("RGB")
            zaman_damgasi = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            dosya_adi = f"{zaman_damgasi}.jpg"
            kayit_yolu = os.path.join(KLASOR_ADI, dosya_adi)

            img.save(kayit_yolu, format="JPEG", quality=90)

            not_kaydi = not_metni.strip() if not_metni.strip() else "Güzel bir anı"
            tarih_kaydi = date.today().strftime("%d.%m.%Y")

            notlar = notlari_yukle()
            notlar[dosya_adi] = {
                "not": not_kaydi,
                "eklenme_tarihi": tarih_kaydi,
            }
            notlari_kaydet(notlar)

            st.session_state.yuklenen_galeri.insert(
                0,
                {
                    "dosya_adi": dosya_adi,
                    "dosya_yolu": kayit_yolu,
                    "not": not_kaydi,
                    "eklenme_tarihi": tarih_kaydi,
                },
            )
            st.success("Fotoğraf uygulama içinden yüklendi.")
            st.rerun()
        else:
            st.warning("Önce bir fotoğraf dosyası seçmelisin.")

st.divider()

# --- 3. YÜKLENEN FOTOĞRAFLAR GALERİSİ ---
st.subheader("📸 Yüklenen Fotoğraflar")

notlar = notlari_yukle()
disk_dosyalari = [
    f
    for f in sorted(os.listdir(KLASOR_ADI), reverse=True)
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
]

if not disk_dosyalari:
    st.info("Henüz fotoğraf yüklenmemiş. Yukarıdaki alandan ilk fotoğrafınızı ekleyebilirsiniz.")
else:
    sutunlar = st.columns(2)
    for idx, dosya_adi in enumerate(disk_dosyalari):
        yol = os.path.join(KLASOR_ADI, dosya_adi)
        bilgi = notlar.get(dosya_adi, {"not": "", "eklenme_tarihi": ""})

        with sutunlar[idx % 2]:
            st.image(yol, use_container_width=True)
            if bilgi.get("not"):
                st.write(f"**{bilgi['not']}**")
            if bilgi.get("eklenme_tarihi"):
                st.caption(f"Tarih: {bilgi['eklenme_tarihi']}")

            if st.button("Sil", key=f"sil_{dosya_adi}"):
                if os.path.exists(yol):
                    os.remove(yol)
                if dosya_adi in notlar:
                    del notlar[dosya_adi]
                    notlari_kaydet(notlar)
                st.session_state.yuklenen_galeri = [
                    item
                    for item in st.session_state.yuklenen_galeri
                    if item["dosya_adi"] != dosya_adi
                ]
                st.rerun()
