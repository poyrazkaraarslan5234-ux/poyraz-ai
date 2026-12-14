import random
import streamlit as st
from datetime import date

st.set_page_config(
    page_title="Sana Özel",
    page_icon="✨",
    layout="centered",
)

# --- KENDİ BİLGİLERİNİ BURADAN DÜZENLEYEBİLİRSİN ---
BASLIK = "Sana Özel Küçük Alan"
ALT_BASLIK = "Aklından geçenleri, sürprizleri ve anılarımızı tek bir yerde topladım."
TANISMA_TARIHI = date(2025, 1, 1)  # Yıl, Ay, Gün olarak güncelle

SURPRIZLER = [
    "Bugün senin seçtiğin bir tatlıyı ısmarlıyorum.",
    "Akşam kısa bir yürüyüş ve sevdiğin sıcak içecek.",
    "Hiç bahane yok: bugün ikimizden birinin seçtiği filmi izliyoruz.",
    "Küçük bir not: Seni düşündüğüm anlar sandığından daha fazla.",
    "Bir sonraki buluşmada telefonları sessize alıp sadece sohbet.",
]

ANILAR = [
    {
        "baslik": "İlk Kıvılcım",
        "tarih": "Unutulmayan Gün",
        "not": "Buraya o günle ilgili aklında kalan ilk cümleyi yazabilirsin.",
    },
    {
        "baslik": "En Güldüğümüz An",
        "tarih": "Güzel Bir Gün",
        "not": "Beraber en çok güldüğünüz o ufak detayı buraya not düş.",
    },
    {
        "baslik": "Gelecek Planı",
        "tarih": "Yakında",
        "not": "İleride birlikte gitmek istediğiniz o yeri veya yapmak istediğiniz şeyi yaz.",
    },
]
# ----------------------------------------------------

st.title(BASLIK)
st.caption(ALT_BASLIK)

st.divider()

# 1. Gün Sayacı
gecen_gun = (date.today() - TANISMA_TARIHI).days
if gecen_gun >= 0:
    st.metric(label="Birlikte Geçen Süre", value=f"{gecen_gun} Gün")

st.divider()

# 2. Sürpriz / Mini Plan Butonu
st.subheader("Tek Tık Sürpriz")
if "secili_surpriz" not in st.session_state:
    st.session_state.secili_surpriz = None

if st.button("Bana Bir Sürpriz / Plan Çıkar", use_container_width=True):
    st.session_state.secili_surpriz = random.choice(SURPRIZLER)

if st.session_state.secili_surpriz:
    st.info(st.session_state.secili_surpriz)

st.divider()

# 3. Açılır Anı & Not Kartları
st.subheader("Notlar & Anılar")
for ani in ANILAR:
    with st.expander(f"{ani['baslik']}  —  {ani['tarih']}"):
        st.write(ani["not"])
