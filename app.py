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

# --- BAŞLANGIÇ DEĞERLERİ (Bunun üzerine canlı sayacak) ---
BASLANGIC_SANIYE = 820800  # 228 saat = 13.680 dakika = 820.800 saniye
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

# Sayfa ilk açıldığı anı sabit referans noktası olarak tut
if "acilis_zamani_ms" not in st.session_state:
    st.session_state.acilis_zamani_ms = int(datetime.now().timestamp() * 1000)

# --- 1. VERİLEN DEĞERLERİN ÜZERİNE SAYAN CANLI SAYAÇ ---
st.title("Bizim Küçük Dünyamız")
st.caption("Birlikte geçen toplam süre (her saniye artıyor)")

sayac_html = f"""
<div style="
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    margin: 6px 0 10px 0;
">
    <!-- Toplam Birikimli Sayaç (228 saat / 13.680 dk / 820.800 sn üzerine sayar) -->
    <div style="
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 10px;
        margin-bottom: 10px;
    ">
        <div style="background: rgba(128,128,128,0.14); border: 1px solid rgba(128,128,128,0.25); border-radius: 12px; padding: 14px 8px; text-align: center;">
            <div id="toplam_saat" style="font-size: 26px; font-weight: 700;">228</div>
            <div style="font-size: 13px; opacity: 0.75; margin-top: 2px;">Toplam Saat</div>
        </div>
        <div style="background: rgba(128,128,128,0.14); border: 1px solid rgba(128,128,128,0.25); border-radius: 12px; padding: 14px 8px; text-align: center;">
            <div id="toplam_dakika" style="font-size: 26px; font-weight: 700;">13.680</div>
            <div style="font-size: 13px; opacity: 0.75; margin-top: 2px;">Toplam Dakika</div>
        </div>
        <div style="background: rgba(128,128,128,0.14); border: 1px solid rgba(128,128,128,0.25); border-radius: 12px; padding: 14px 8px; text-align: center;">
            <div id="toplam_saniye" style="font-size: 26px; font-weight: 700;">820.800</div>
            <div style="font-size: 13px; opacity: 0.75; margin-top: 2px;">Toplam Saniye</div>
        </div>
    </div>

    <!-- Gün / Saat / Dakika / Saniye Kırılımı -->
    <div style="
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 8px;
    ">
        <div style="background: rgba(128,128,128,0.08); border: 1px solid rgba(128,128,128,0.18); border-radius: 10px; padding: 10px 6px; text-align: center;">
            <div id="gun" style="font-size: 20px; font-weight: 600;">9</div>
            <div style="font-size: 12px; opacity: 0.7;">Gün</div>
        </div>
        <div style="background: rgba(128,128,128,0.08); border: 1px solid rgba(128,128,128,0.18); border-radius: 10px; padding: 10px 6px; text-align: center;">
            <div id="saat" style="font-size: 20px; font-weight: 600;">12</div>
            <div style="font-size: 12px; opacity: 0.7;">Saat</div>
        </div>
        <div style="background: rgba(128,128,128,0.08); border: 1px solid rgba(128,128,128,0.18); border-radius: 10px; padding: 10px 6px; text-align: center;">
            <div id="dakika" style="font-size: 20px; font-weight: 600;">00</div>
            <div style="font-size: 12px; opacity: 0.7;">Dakika</div>
        </div>
        <div style="background: rgba(128,128,128,0.08); border: 1px solid rgba(128,128,128,0.18); border-radius: 10px; padding: 10px 6px; text-align: center;">
            <div id="saniye" style="font-size: 20px; font-weight: 600;">00</div>
            <div style="font-size: 12px; opacity: 0.7;">Saniye</div>
        </div>
    </div>
</div>

<script>
const bazSaniye = {BASLANGIC_SANIYE};
const acilisMs = {st.session_state.acilis_zamani_ms};

function formatla(sayi) {{
    return sayi.toLocaleString("tr-TR");
}}

function ikiBasamak(n) {{
    return String(n).padStart(2, "0");
}}

function sayaciGuncelle() {{
    const gecenEkSaniye = Math.max(0, Math.floor((Date.now() - acilisMs) / 1000));
    const toplamSn = bazSaniye + gecenEkSaniye;

    const toplamDk = Math.floor(toplamSn / 60);
    const toplamSaat = Math.floor(toplamSn / 3600);

    document.getElementById("toplam_saat").textContent = formatla(toplamSaat);
    document.getElementById("toplam_dakika").textContent = formatla(toplamDk);
    document.getElementById("toplam_saniye").textContent = formatla(toplamSn);

    const gun = Math.floor(toplamSn / 86400);
    const saat = Math.floor((toplamSn % 86400) / 3600);
    const dakika = Math.floor((toplamSn % 3600) / 60);
    const saniye = toplamSn % 60;

    document.getElementById("gun").textContent = formatla(gun);
    document.getElementById("saat").textContent = ikiBasamak(saat);
    document.getElementById("dakika").textContent = ikiBasamak(dakika);
    document.getElementById("saniye").textContent = ikiBasamak(saniye);
}}

sayaciGuncelle();
setInterval(sayaciGuncelle, 1000);
</script>
"""

components.html(sayac_html, height=195)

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
