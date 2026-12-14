import os
import json
from datetime import datetime, date
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="Bizim Alanımız",
    page_icon="📸",
    layout="centered",
)

# --- AYARLAR ---
TANISMA_TARIHI = datetime(2025, 1, 1, 0, 0)  # Yıl, Ay, Gün, Saat, Dakika olarak güncelle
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


# Oturum içinde yüklenen görselleri yedek tutmak için liste
if "yuklenen_galeri" not in st.session_state:
    st.session_state.yuklenen_galeri = []

# --- 1. TANIŞMA SAYAÇ ALANI ---
st.title("Bizim Küçük Dünyamız")
st.caption("Tanıştığımız günden bugüne geçen süre")

simdi = datetime.now()
fark = simdi - TANISMA_TARIHI

if fark.total_seconds() >= 0:
    toplam_gun = fark.days
    kalan_saat = fark.seconds // 3600
    kalan_dakika = (fark.seconds % 3600) // 60

    c1, c2, c3 = st.columns(3)
    c1.metric("Gün", f"{toplam_gun}")
    c2.metric("Saat", f"{kalan_saat}")
    c3.metric("Dakika", f"{kalan_dakika}")
else:
    st.warning("Kodun başındaki TANISMA_TARIHI değerini geçmiş bir tarih olarak güncelle.")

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

            # Diske kaydet
            img.save(kayit_yolu, format="JPEG", quality=90)

            not_kaydi = not_metni.strip() if not_metni.strip() else "Güzel bir anı"
            tarih_kaydi = date.today().strftime("%d.%m.%Y")

            notlar = notlari_yukle()
            notlar[dosya_adi] = {
                "not": not_kaydi,
                "eklenme_tarihi": tarih_kaydi,
            }
            notlari_kaydet(notlar)

            # Oturum yedeğine ekle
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
