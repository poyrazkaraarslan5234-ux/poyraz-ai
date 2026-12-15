import os
import json
import time
import zipfile
import io
import random
import urllib.request
from datetime import datetime, date, timedelta
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

# ================= AYARLAR (BURAYI DÜZENLE) =================
ISIMLER = ["Ben", "Sevgilim"]   # İkinizin ismi
NTFY = ""                       # Telefon bildirimi için gizli bir kelime yaz (örn: "bizim-3gun-x7k2q9"), boşsa kapalı
PIN = ""                        # İsteğe bağlı giriş şifresi (örn: "1402"), boşsa şifresiz açılır
# ============================================================

st.set_page_config(page_title="3 Gün", page_icon="🌈", layout="centered")

# Klasör ve dosya yolları (eski verilerle tam uyumlu)
KLASOR_ADI = "ani_fotograflari"
SARKI_KLASORU = os.path.join(KLASOR_ADI, "sarkilar")
SOHBET_FOTO_KLASORU = os.path.join(KLASOR_ADI, "sohbet_fotolari")
ZAMAN_DOSYASI = os.path.join(KLASOR_ADI, "baslangic_zamani.txt")
VERI = os.path.join(KLASOR_ADI, "veri.json")
ESKI_SARKI = os.path.join(KLASOR_ADI, "sarki.mp3")
LOCK_DOSYASI = os.path.join(KLASOR_ADI, "veri.lock")

os.makedirs(KLASOR_ADI, exist_ok=True)
os.makedirs(SARKI_KLASORU, exist_ok=True)
os.makedirs(SOHBET_FOTO_KLASORU, exist_ok=True)


# --- PIN KORUMASI ---
if PIN:
    if not st.session_state.get("giris_yapildi"):
        st.markdown("## 🔒 Özel Alan")
        girilen = st.text_input("PIN Kodu", type="password", placeholder="Şifreyi girin...")
        if st.button("Giriş Yap", use_container_width=True):
            if girilen == PIN:
                st.session_state.giris_yapildi = True
                st.rerun()
            else:
                st.error("Hatalı PIN!")
        st.stop()


# --- YARDIMCI FONKSİYONLAR ---
def baslangic_zamani_al():
    if os.path.exists(ZAMAN_DOSYASI):
        with open(ZAMAN_DOSYASI, "r", encoding="utf-8") as f:
            icerik = f.read().strip()
            if icerik:
                return datetime.fromisoformat(icerik)
    ilk_baslangic = datetime.now() - timedelta(days=3)
    with open(ZAMAN_DOSYASI, "w", encoding="utf-8") as f:
        f.write(ilk_baslangic.isoformat())
    return ilk_baslangic


def baslangic_zamani_kaydet(yeni_dt: datetime):
    with open(ZAMAN_DOSYASI, "w", encoding="utf-8") as f:
        f.write(yeni_dt.isoformat())


def yukle():
    try:
        with open(VERI, "r", encoding="utf-8") as f:
            v = json.load(f)
        if not isinstance(v, dict):
            v = {}
    except Exception:
        v = {}
    varsayilanlar = {
        "mesaj": [],
        "sabitle": None,
        "goruldu": {},
        "gunluk": [],
        "kapsul": [],
        "liste": [],
        "gunler": [],
        "foto": {},
        "sarkilar": [],
        "ben_kimim": [],
        "tanim_soru": [],
        "karar_secenekleri": ["Pizza", "Burger", "Evde Film", "Dondurma"],
        "son_karar": None,
        "dm_kart": None,
        "gizli_sayi": None,
        "kelime_zinciri": [],
    }
    for k, d in varsayilanlar.items():
        if k not in v or v[k] is None and k in ["mesaj", "goruldu", "gunluk", "kapsul", "liste", "gunler", "foto", "sarkilar", "ben_kimim", "tanim_soru", "karar_secenekleri", "kelime_zinciri"]:
            v[k] = d if not isinstance(d, (list, dict)) else json.loads(json.dumps(d))
        else:
            v.setdefault(k, json.loads(json.dumps(d)) if isinstance(d, (list, dict)) else d)
    return v


def kaydet(v):
    bekleme = 0
    while os.path.exists(LOCK_DOSYASI) and bekleme < 20:
        time.sleep(0.05)
        bekleme += 1
    try:
        with open(LOCK_DOSYASI, "w") as lf:
            lf.write("1")
        gecici = VERI + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False, indent=1)
        os.replace(gecici, VERI)
    finally:
        if os.path.exists(LOCK_DOSYASI):
            try:
                os.remove(LOCK_DOSYASI)
            except Exception:
                pass


def bildir(alici, metin, gonderen, baslik="Yeni Aktivite 💌"):
    if not NTFY:
        return
    try:
        alici_idx = ISIMLER.index(alici) if alici in ISIMLER else 0
        req = urllib.request.Request(
            f"https://ntfy.sh/{NTFY}-{alici_idx}",
            data=f"{gonderen}: {metin}".encode("utf-8"),
            headers={"Title": baslik.encode("utf-8")},
        )
        urllib.request.urlopen(req, timeout=4)
    except Exception:
        pass


def foto_tarihi(ad):
    try:
        return datetime.strptime(ad[:8], "%Y%m%d").date()
    except Exception:
        return date.today()


def yedek_zip_olustur():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for kok, _, dosyalar in os.walk(KLASOR_ADI):
            for dosya in dosyalar:
                if dosya.endswith(".lock") or dosya.endswith(".tmp"):
                    continue
                tam_yol = os.path.join(kok, dosya)
                arsiv_yolu = os.path.relpath(tam_yol, KLASOR_ADI)
                zf.write(tam_yol, arsiv_yolu)
    buf.seek(0)
    return buf.getvalue()


def turkce_son_harf(kelime: str) -> str:
    temiz = "".join(ch for ch in kelime.strip().lower() if ch.isalpha())
    return temiz[-1] if temiz else ""


baslangic_dt = baslangic_zamani_al()
baslangic_ms = int(baslangic_dt.timestamp() * 1000)

# --- KULLANICI SEÇİMİ ---
_ilk = st.query_params.get("kim", ISIMLER[0])
kim = st.radio(
    "Sen kimsin?",
    ISIMLER,
    index=ISIMLER.index(_ilk) if _ilk in ISIMLER else 0,
    horizontal=True,
    key="kim",
)
diger = [i for i in ISIMLER if i != kim][0]

# --- TEMALAR (GECE MODU DAHİL) ---
TEMALAR = {
    "pembe": ("💗 Pembe Kalpler", "linear-gradient(135deg, #ffdde1 0%, #ee9ca7 55%, #ffc3d0 100%)", ["💗", "💖", "💕", "🩷"], False),
    "mor": ("💜 Mor Rüya", "linear-gradient(135deg, #e0c3fc 0%, #b8a7f5 50%, #8ec5fc 100%)", ["💜", "💙", "🤍", "💞"], False),
    "kirmizi": ("❤️ Kırmızı Aşk", "linear-gradient(135deg, #ff9a9e 0%, #fad0c4 50%, #fbc2eb 100%)", ["❤️", "💘", "💝", "🌹"], False),
    "gokkusagi": ("🌈 Gökkuşağı", "linear-gradient(135deg, #ffecd2 0%, #fcb69f 35%, #a1c4fd 75%, #c2e9fb 100%)", [], False),
    "gece": ("🌙 Gece Modu", "linear-gradient(135deg, #141e30 0%, #243b55 100%)", ["✨", "🌙", "💫", "💜"], True),
}
_t = st.query_params.get("tema", "pembe")
tema = st.selectbox(
    "Tema",
    list(TEMALAR),
    index=list(TEMALAR).index(_t) if _t in TEMALAR else 0,
    format_func=lambda k: TEMALAR[k][0],
    key="tema",
)
st.query_params["tema"] = tema
_, bg, kalpler, karanlik = TEMALAR[tema]

form_bg = "rgba(25, 32, 48, 0.85)" if karanlik else "rgba(25, 22, 42, 0.68)"

spans = ""
if kalpler:
    rnd = random.Random(7)
    spans = "".join(
        f'<span style="left:{rnd.randint(0, 95)}%;font-size:{rnd.randint(18, 42)}px;'
        f'animation-duration:{rnd.randint(12, 26)}s;animation-delay:-{rnd.randint(0, 25)}s">'
        f'{rnd.choice(kalpler)}</span>'
        for _ in range(22)
    )

# --- GENEL STİL & OKUNAKLI YAZILAR ---
st.markdown(
    f"""
    <style>
        .stApp {{
            background: {bg};
            background-attachment: fixed;
            color: #ffffff;
        }}
        .stApp p, .stApp label, .stApp span, .stApp li, .stApp h1, .stApp h2, .stApp h3 {{
            color: #ffffff;
        }}
        div[data-testid="stForm"] {{
            background: {form_bg};
            backdrop-filter: blur(8px);
            padding: 18px;
            border-radius: 18px;
            border: 2px solid rgba(255, 255, 255, 0.35);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
        }}

        /* Oyun & kutu kartları: koyu cam zemin + canlı turkuaz/altın renkler */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: rgba(18, 22, 42, 0.86) !important;
            border-radius: 16px !important;
            border: 1.5px solid rgba(110, 231, 245, 0.65) !important;
            padding: 10px;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"] p,
        div[data-testid="stVerticalBlockBorderWrapper"] span,
        div[data-testid="stVerticalBlockBorderWrapper"] label {{
            color: #7ef9ff !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"] strong {{
            color: #ffd166 !important;
        }}

        /* --- MESAJLAR VE SOHBET ALANI YAZILARI BEYAZ --- */
        div[data-testid="stChatMessage"],
        div[data-testid="stChatMessage"] p,
        div[data-testid="stChatMessage"] span,
        div[data-testid="stChatMessage"] div,
        div[data-testid="stChatMessage"] small {{
            color: #ffffff !important;
        }}
        div[data-testid="stChatMessage"] {{
            background: rgba(0, 0, 0, 0.32) !important;
            border-radius: 16px;
            padding: 12px 16px;
            border: 1px solid rgba(255, 255, 255, 0.25);
        }}

        /* Mesaj ve metin kutuları içi ve placeholder beyaz */
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea,
        div[data-testid="stNumberInput"] input {{
            color: #ffffff !important;
            background-color: rgba(0, 0, 0, 0.38) !important;
            border: 1px solid rgba(255, 255, 255, 0.45) !important;
        }}
        div[data-testid="stTextInput"] input::placeholder,
        div[data-testid="stTextArea"] textarea::placeholder {{
            color: rgba(255, 255, 255, 0.82) !important;
        }}

        /* --- FOTOĞRAF / DOSYA YÜKLEME ALANI VE BUTONU BEYAZ --- */
        div[data-testid="stFileUploader"],
        div[data-testid="stFileUploader"] label,
        div[data-testid="stFileUploader"] span,
        div[data-testid="stFileUploader"] small,
        div[data-testid="stFileUploader"] div,
        section[data-testid="stFileUploaderDropzone"],
        section[data-testid="stFileUploaderDropzone"] * {{
            color: #ffffff !important;
        }}
        section[data-testid="stFileUploaderDropzone"] {{
            background-color: rgba(0, 0, 0, 0.32) !important;
            border: 1.5px dashed rgba(255, 255, 255, 0.65) !important;
            border-radius: 14px;
        }}
        section[data-testid="stFileUploaderDropzone"] button {{
            background: linear-gradient(90deg, #ff5e62 0%, #8e54e9 100%) !important;
            color: #ffffff !important;
            border: none !important;
            font-weight: 700 !important;
        }}

        /* Genel Butonlar */
        div.stButton > button, div[data-testid="stFormSubmitButton"] > button {{
            background: linear-gradient(90deg, #ff5e62 0%, #ff9966 33%, #8e54e9 66%, #4776e6 100%);
            color: #ffffff !important;
            font-weight: 700;
            border: none;
            border-radius: 12px;
            padding: 8px 14px;
            box-shadow: 0 6px 16px rgba(142, 84, 233, 0.25);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {{
            transform: translateY(-1px);
            box-shadow: 0 8px 20px rgba(255, 94, 98, 0.35);
            color: #ffffff !important;
        }}
        div[data-testid="stImage"] img {{
            border-radius: 14px;
            border: 3px solid rgba(255, 255, 255, 0.85);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
        }}
        .kalp-yagmuru {{ position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: 0; }}
        .kalp-yagmuru span {{ position: absolute; bottom: -60px; opacity: 0.55; animation: kalpUc linear infinite; }}
        @keyframes kalpUc {{
            0% {{ transform: translateY(0) rotate(-10deg); }}
            50% {{ transform: translateY(-55vh) rotate(12deg); }}
            100% {{ transform: translateY(-115vh) rotate(-10deg); }}
        }}
    </style>
    <div class="kalp-yagmuru">{spans}</div>
    """,
    unsafe_allow_html=True,
)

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
        background: rgba(255, 255, 255, 0.90);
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
function ikiBasamak(n) {{ return String(n).padStart(2, "0"); }}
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

# --- ROZETLER + BUGÜNÜN ANISI ---
gun = (datetime.now() - baslangic_dt).days
ROZET = [
    (7, "1 Hafta"), (30, "1 Ay"), (50, "50 Gün"), (100, "100 Gün"),
    (182, "6 Ay"), (365, "1 Yıl"), (500, "500 Gün"), (730, "2 Yıl"), (1000, "1000 Gün")
]
kazanilan = [a for g, a in ROZET if gun >= g]
sonraki = next((r for r in ROZET if r[0] > gun), None)
if kazanilan:
    st.markdown("🏅 " + " · ".join(kazanilan))
if sonraki:
    st.caption(f"Sıradaki rozet: {sonraki[1]} ({sonraki[0] - gun} gün kaldı)")
if gun in dict(ROZET) and not st.session_state.get("kutlandi"):
    st.session_state.kutlandi = True
    st.balloons()
    st.success(f"🎉 {dict(ROZET)[gun]} oldu, tebrikler!")

veri = yukle()
resimler = [
    f for f in sorted(os.listdir(KLASOR_ADI), reverse=True)
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
]

adaylar = [("foto", f) for f in resimler] + [("not", g) for g in veri["gunluk"]]
if adaylar:
    tur, x = random.Random(date.today().isoformat()).choice(adaylar)
    with st.expander("✨ Bugünün anısı"):
        if tur == "foto":
            st.image(os.path.join(KLASOR_ADI, x), use_container_width=True)
            st.caption(f"{(date.today() - foto_tarihi(x)).days} gün önce")
        else:
            st.write(f"{x.get('mod', '')} {x['metin']}")
            st.caption(f"{x['kim']} · {x['tarih']}")

sek = st.tabs(["💌 Mesajlar", "📸 Fotoğraflar", "📖 Günlük", "🎮 Oyunlar", "⏳ Özel"])


# ============================================================
# 1. MESAJLAR SEKMESİ (Tepki, Sabitleme, Silme, Görüldü, Foto)
# ============================================================
@st.fragment(run_every=5)
def mesajlar():
    v = yukle()
    m = v["mesaj"]

    if m and v["goruldu"].get(kim) != len(m):
        v["goruldu"][kim] = len(m)
        kaydet(v)

    son = st.session_state.setdefault("son", len(m))
    for x in m[son:]:
        if x["kim"] != kim:
            st.toast(f"💌 {x['kim']}: {x.get('metin') or '📷 Fotoğraf gönderdi'}")
    st.session_state.son = len(m)

    if v.get("sabitle"):
        sb = v["sabitle"]
        c_pin1, c_pin2 = st.columns([6, 1])
        c_pin1.info(f"📌 **Sabit Not ({sb['kim']}):** {sb['metin']}")
        if c_pin2.button("✖", key="pin_kaldir", help="Sabitlemeyi kaldır"):
            v["sabitle"] = None
            kaydet(v)
            st.rerun(scope="fragment")

    baslangic_idx = max(0, len(m) - 40)
    for idx in range(baslangic_idx, len(m)):
        x = m[idx]
        benim = x["kim"] == kim
        with st.chat_message("user" if benim else "assistant", avatar="🧡" if benim else "💙"):
            st.caption(f"{x['kim']} · {x['zaman']}")
            if x.get("metin"):
                st.write(x["metin"])
            if x.get("foto"):
                fyol = os.path.join(SOHBET_FOTO_KLASORU, x["foto"])
                if os.path.exists(fyol):
                    st.image(fyol, width=260)

            tepkiler = x.get("tepkiler", {})
            if tepkiler:
                st.caption("Tepkiler: " + "  ".join(f"{k}: {emo}" for k, emo in tepkiler.items()))

            aksiyonlar = st.columns([1, 1, 1, 1, 1, 1, 1])
            for e_i, emo in enumerate(["❤️", "😂", "🥰", "🥺", "🔥"]):
                if aksiyonlar[e_i].button(emo, key=f"t_{idx}_{emo}"):
                    v = yukle()
                    if idx < len(v["mesaj"]):
                        tp = v["mesaj"][idx].setdefault("tepkiler", {})
                        if tp.get(kim) == emo:
                            tp.pop(kim, None)
                        else:
                            tp[kim] = emo
                            bildir(diger, f"mesajına {emo} tepkisi bıraktı", kim, "Yeni Tepki 💖")
                        kaydet(v)
                        st.rerun(scope="fragment")

            if aksiyonlar[5].button("📌", key=f"pin_{idx}", help="Üste sabitle"):
                v = yukle()
                v["sabitle"] = {"kim": x["kim"], "metin": x.get("metin") or "📷 Fotoğraf"}
                kaydet(v)
                bildir(diger, f"bir mesajı sabitledi: {v['sabitle']['metin']}", kim, "Sabit Mesaj 📌")
                st.rerun(scope="fragment")

            if benim and aksiyonlar[6].button("🗑️", key=f"msil_{idx}", help="Mesajı sil"):
                v = yukle()
                if idx < len(v["mesaj"]):
                    silinen = v["mesaj"].pop(idx)
                    if silinen.get("foto"):
                        sf_yol = os.path.join(SOHBET_FOTO_KLASORU, silinen["foto"])
                        if os.path.exists(sf_yol):
                            os.remove(sf_yol)
                    kaydet(v)
                    st.rerun(scope="fragment")

    if m and m[-1]["kim"] == kim:
        diger_gor = v["goruldu"].get(diger, 0)
        if diger_gor >= len(m):
            st.caption(f"✓✓ {diger} gördü")
        else:
            st.caption(f"✓ {diger} henüz görmedi")

    with st.form("msj", clear_on_submit=True):
        t = st.text_input("Mesaj yaz", label_visibility="collapsed", placeholder="Mesaj yaz...")
        sohbet_foto = st.file_uploader("📷 Sohbete fotoğraf ekle (isteğe bağlı)", type=["jpg", "jpeg", "png", "webp"])
        if st.form_submit_button("Gönder", use_container_width=True):
            if t.strip() or sohbet_foto is not None:
                v = yukle()
                kayitli_foto = None
                if sohbet_foto is not None:
                    img = Image.open(sohbet_foto).convert("RGB")
                    kayitli_foto = f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
                    img.save(os.path.join(SOHBET_FOTO_KLASORU, kayitli_foto), format="JPEG", quality=85)
                v["mesaj"].append({
                    "kim": kim,
                    "metin": t.strip(),
                    "foto": kayitli_foto,
                    "zaman": datetime.now().strftime("%d.%m %H:%M"),
                    "tepkiler": {},
                })
                v["goruldu"][kim] = len(v["mesaj"])
                kaydet(v)
                bildirim_metni = t.strip() if t.strip() else "📷 Sana bir fotoğraf gönderdi!"
                bildir(diger, bildirim_metni, kim, "Yeni Mesaj 💌")
                st.session_state.son = len(v["mesaj"])
                st.rerun(scope="fragment")


with sek[0]:
    mesajlar()


# ============================================================
# 2. FOTOĞRAFLAR SEKMESİ (Etiket, Yorum, Slayt, Silme Onayı)
# ============================================================
with sek[1]:
    ETIKETLER = ["Genel", "Gezi & Tatil", "Yemek", "Özel Gün", "Selfie", "Komik"]
    with st.form("foto_yukleme", clear_on_submit=True):
        dosya = st.file_uploader("Fotoğraf yükle", type=["jpg", "jpeg", "png", "webp"])
        c_f1, c_f2 = st.columns([2, 1])
        baslik = c_f1.text_input("Başlık / Anı notu (isteğe bağlı)")
        etiket = c_f2.selectbox("Kategori", ETIKETLER)
        ekle = st.form_submit_button("Yükle", use_container_width=True)
        if ekle and dosya is not None:
            img = Image.open(dosya).convert("RGB")
            dosya_adi = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
            img.save(os.path.join(KLASOR_ADI, dosya_adi), format="JPEG", quality=90)
            veri["foto"][dosya_adi] = {
                "baslik": baslik.strip(),
                "etiket": etiket,
                "fav": False,
                "yorumlar": [],
            }
            kaydet(veri)
            bildir(diger, f"albüme yeni fotoğraf yükledi ({etiket}): {baslik.strip() or 'Başlıksız'}", kim, "Yeni Fotoğraf 📸")
            st.rerun()

    f1, f2, f3 = st.columns([1.2, 1.5, 1.3])
    sadece_fav = f1.toggle("❤️ Favoriler")
    secili_etiket = f2.selectbox("Kategori Filtresi", ["Tümü"] + ETIKETLER, label_visibility="collapsed")
    slayt_modu = f3.toggle("🎞️ Slayt Modu")

    gosterilecek = []
    for f in resimler:
        meta = veri["foto"].get(f, {"baslik": "", "fav": False, "etiket": "Genel", "yorumlar": []})
        if sadece_fav and not meta.get("fav"):
            continue
        if secili_etiket != "Tümü" and meta.get("etiket", "Genel") != secili_etiket:
            continue
        gosterilecek.append(f)

    if slayt_modu and gosterilecek:
        slayt_idx = st.slider("Fotoğraf Gezgini", 1, len(gosterilecek), 1) - 1
        dosya_adi = gosterilecek[slayt_idx]
        meta = veri["foto"].get(dosya_adi, {"baslik": "", "fav": False, "etiket": "Genel", "yorumlar": []})
        st.image(os.path.join(KLASOR_ADI, dosya_adi), use_container_width=True)
        st.markdown(f"**{meta.get('baslik') or 'Anı'}** · `{meta.get('etiket', 'Genel')}` · {foto_tarihi(dosya_adi).strftime('%d.%m.%Y')}")
        for yrm in meta.get("yorumlar", []):
            st.caption(f"💬 **{yrm['kim']}**: {yrm['metin']}")
    else:
        sutunlar = st.columns(2)
        for idx, dosya_adi in enumerate(gosterilecek):
            yol = os.path.join(KLASOR_ADI, dosya_adi)
            meta = veri["foto"].get(dosya_adi, {"baslik": "", "fav": False, "etiket": "Genel", "yorumlar": []})
            with sutunlar[idx % 2]:
                st.image(yol, use_container_width=True)
                st.caption(
                    f"[{meta.get('etiket', 'Genel')}] {meta.get('baslik', '')} · {foto_tarihi(dosya_adi).strftime('%d.%m.%Y')}".strip(" ·")
                )
                for yrm in meta.get("yorumlar", []):
                    st.caption(f"💬 **{yrm['kim']}:** {yrm['metin']}")

                with st.expander("💬 Not / Yorum yaz"):
                    yeni_yorum = st.text_input("Yorumun", key=f"yrm_in_{dosya_adi}", label_visibility="collapsed", placeholder="Bu fotoğrafa not düş...")
                    if st.button("Ekle", key=f"yrm_btn_{dosya_adi}") and yeni_yorum.strip():
                        v = yukle()
                        m_guncel = v["foto"].setdefault(dosya_adi, meta)
                        m_guncel.setdefault("yorumlar", []).append({"kim": kim, "metin": yeni_yorum.strip()})
                        kaydet(v)
                        bildir(diger, f"bir fotoğrafa yorum yazdı: {yeni_yorum.strip()}", kim, "Fotoğraf Yorumu 💬")
                        st.rerun()

                b1, b2 = st.columns(2)
                if b1.button("❤️" if meta.get("fav") else "🤍", key=f"fav_{dosya_adi}"):
                    veri["foto"][dosya_adi] = {**meta, "fav": not meta.get("fav")}
                    kaydet(veri)
                    if veri["foto"][dosya_adi]["fav"]:
                        bildir(diger, "bir fotoğrafı favorilere ekledi ❤️", kim, "Favori Fotoğraf ❤️")
                    st.rerun()

                onay_key = f"sil_onay_{dosya_adi}"
                if not st.session_state.get(onay_key):
                    if b2.button("Sil", key=f"sil_{dosya_adi}"):
                        st.session_state[onay_key] = True
                        st.rerun()
                else:
                    if b2.button("⚠️ Emin misin?", key=f"sil_kesin_{dosya_adi}"):
                        if os.path.exists(yol):
                            os.remove(yol)
                        veri["foto"].pop(dosya_adi, None)
                        kaydet(veri)
                        st.session_state[onay_key] = False
                        st.rerun()


# ============================================================
# 3. GÜNLÜK & ZAMAN KAPSÜLÜ (Ruh Hali, Arama, Kutlama)
# ============================================================
with sek[2]:
    MODLAR = ["😊 Mutlu", "🥰 Aşık", "🥳 Heyecanlı", "😴 Yorgun", "🥺 Özlemiş", "🌧️ Hüzünlü"]
    with st.form("gunluk_form", clear_on_submit=True):
        mod = st.selectbox("Bugünkü ruh halin", MODLAR)
        metin = st.text_area("Bugün ne oldu? Anı defterine yaz")
        if st.form_submit_button("Kaydet", use_container_width=True) and metin.strip():
            veri["gunluk"].append({
                "kim": kim,
                "mod": mod,
                "metin": metin.strip(),
                "tarih": date.today().strftime("%d.%m.%Y"),
            })
            kaydet(veri)
            bildir(diger, f"günlüğe yeni bir anı yazdı ({mod}): {metin.strip()[:60]}...", kim, "Yeni Günlük 📖")
            st.rerun()

    g_col1, g_col2 = st.columns([2, 1])
    arama = g_col1.text_input("🔍 Günlükte ara", placeholder="Kelime ara...")
    kisi_filtre = g_col2.selectbox("Yazan", ["Tümü"] + ISIMLER)

    for g in reversed(veri["gunluk"]):
        if kisi_filtre != "Tümü" and g["kim"] != kisi_filtre:
            continue
        if arama.strip() and arama.strip().lower() not in g["metin"].lower():
            continue
        st.markdown(f"**{g['kim']}** · {g.get('mod', '')} · {g['tarih']}\n\n{g['metin']}")
        st.divider()

    st.subheader("🔒 Zaman kapsülü")
    with st.form("kapsul_form", clear_on_submit=True):
        kt = st.text_area("Gelecekteki bize not")
        ac = st.date_input("Şu tarihte açılsın", min_value=date.today() + timedelta(days=1))
        if st.form_submit_button("Kapsülü kilitle", use_container_width=True) and kt.strip():
            veri["kapsul"].append({
                "kim": kim,
                "metin": kt.strip(),
                "ac": ac.isoformat(),
                "olusturma": date.today().strftime("%d.%m.%Y"),
            })
            kaydet(veri)
            bildir(diger, f"{ac.strftime('%d.%m.%Y')} tarihinde açılacak bir zaman kapsülü kilitledi! 🔒", kim, "Zaman Kapsülü 🔒")
            st.rerun()

    for idx_k, k in enumerate(veri["kapsul"]):
        kalan = (date.fromisoformat(k["ac"]) - date.today()).days
        if kalan > 0:
            st.info(f"🔒 **{k['kim']}** ({k.get('olusturma', '')}) bir kapsül bıraktı — **{kalan} gün** sonra açılacak.")
        else:
            if not st.session_state.get(f"kapsul_kutlandi_{idx_k}"):
                st.session_state[f"kapsul_kutlandi_{idx_k}"] = True
                st.balloons()
            st.success(f"🎉 **Kapsül Açıldı!** — {k['kim']} ({k['ac']}):\n\n{k['metin']}")


# ============================================================
# 4. OYUNLAR SEKMESİ
# ============================================================
with sek[3]:
    OYUN_LISTESI = [
        "Ben Kimim?",
        "Beni Ne Kadar Tanıyorsun?",
        "Karar Çarkı",
        "Doğruluk mu Cesaret mi?",
        "Aklımdaki Sayı",
        "Kelime Zinciri",
    ]
    oyun_sec = st.selectbox("Oyun Seç", OYUN_LISTESI, key="oyun_sec_box")

    # --- OYUN 1: BEN KİMİM? ---
    if oyun_sec == "Ben Kimim?":
        st.subheader("🕵️ Ben Kimim?")
        st.caption(
            f"Şu an **{kim}** seçili. Burada **sadece {kim} için** hazırlanan gizli kişileri/karakterleri görürsün. "
            f"Eklediğin kişi ise **sadece {diger}** ekranında çıkar, senin ekranında görünmez!"
        )

        with st.form("ben_kimim_form", clear_on_submit=True):
            gizli_kisi = st.text_input(
                f"Gizli Kişi / Karakter ({diger} ekranında çıkacak)",
                placeholder="Örn: Barış Manço, Spider-Man, Bizim İlk Buluşma...",
            )
            ipucu_1 = st.text_input("İpucu 1", placeholder="Örn: Gözlükleriyle ünlü...")
            ipucu_2 = st.text_input("İpucu 2 (isteğe bağlı)", placeholder="Örn: Şarkılarıyla bilinir...")
            ipucu_3 = st.text_input("İpucu 3 (isteğe bağlı)", placeholder="Örn: Anadolu rock...")
            if st.form_submit_button("Gizli Kartı Gönder", use_container_width=True) and gizli_kisi.strip():
                v_yeni = yukle()
                ipuclari = [x.strip() for x in [ipucu_1, ipucu_2, ipucu_3] if x.strip()]
                v_yeni["ben_kimim"].append({
                    "hazirlayan": kim,
                    "hedef": diger,
                    "kisi": gizli_kisi.strip(),
                    "ipuclari": ipuclari,
                    "tahmin": "",
                    "bilindi": False,
                    "tarih": date.today().strftime("%d.%m.%Y"),
                })
                kaydet(v_yeni)
                bildir(diger, "senin için yeni bir 'Ben Kimim?' kartı hazırladı! 🕵️", kim, "Ben Kimim? 🎮")
                st.success(f"Kart oluşturuldu! Sadece **{diger}** ekranında görünecek.")
                st.rerun()

        bana_gelen_kartlar = [
            (i, k) for i, k in enumerate(veri["ben_kimim"]) if k.get("hedef") == kim
        ]

        if not bana_gelen_kartlar:
            st.info(f"Şu an {kim} için bekleyen gizli kart yok. {diger} senin için yeni bir kart ekleyebilir!")
        else:
            for gercek_idx, kart in bana_gelen_kartlar:
                acik_ipuclari = kart.get("ipuclari", [])
                with st.container(border=True):
                    st.markdown(f"**Hazırlayan:** {kart['hazirlayan']} · {kart.get('tarih', '')}")
                    if kart.get("bilindi"):
                        st.success(f"🎉 Bildin! Gizli kişi: **{kart['kisi']}**")
                    else:
                        st.markdown("❓ **Gizli Kişi:** `???` *(İpuçlarına bakarak tahmin et)*")
                        if acik_ipuclari:
                            for idx_ip, ip in enumerate(acik_ipuclari, 1):
                                st.markdown(f"💡 **İpucu {idx_ip}:** {ip}")
                        else:
                            st.caption("İpucu girilmemiş, doğrudan tahmin edebilirsin!")

                        tahmin_girdisi = st.text_input(
                            "Tahminin nedir?",
                            key=f"tahmin_in_{gercek_idx}",
                            placeholder="Kim olduğunu yaz...",
                        )
                        tc1, tc2 = st.columns(2)
                        if tc1.button("Tahmin Et", key=f"tahmin_btn_{gercek_idx}", use_container_width=True):
                            if tahmin_girdisi.strip():
                                v = yukle()
                                guncel_kart = v["ben_kimim"][gercek_idx]
                                guncel_kart["tahmin"] = tahmin_girdisi.strip()
                                if tahmin_girdisi.strip().lower() == guncel_kart["kisi"].strip().lower():
                                    guncel_kart["bilindi"] = True
                                    kaydet(v)
                                    bildir(
                                        diger,
                                        f"'Ben Kimim?' kartında **{guncel_kart['kisi']}** tahminini DOĞRU bildi! 🎉",
                                        kim,
                                        "Doğru Tahmin 🎉",
                                    )
                                    st.balloons()
                                    st.rerun()
                                else:
                                    kaydet(v)
                                    bildir(
                                        diger,
                                        f"'{guncel_kart['kisi']}' kartı için '{tahmin_girdisi.strip()}' tahminini yaptı (henüz bilemedi).",
                                        kim,
                                        "Yeni Tahmin 🕵️",
                                    )
                                    st.warning(f"'{tahmin_girdisi.strip()}' doğru değil, bir ipucu daha dene!")
                                    st.rerun()

                        if tc2.button("Pas / Cevabı Gör", key=f"pas_btn_{gercek_idx}", use_container_width=True):
                            v = yukle()
                            v["ben_kimim"][gercek_idx]["bilindi"] = True
                            kaydet(v)
                            st.rerun()

        benim_eklediklerim = [k for k in veri["ben_kimim"] if k.get("hazirlayan") == kim]
        if benim_eklediklerim:
            with st.expander(f"📋 Senin {diger} için eklediğin kartlar ({len(benim_eklediklerim)})"):
                for i, k in enumerate(veri["ben_kimim"]):
                    if k.get("hazirlayan") == kim:
                        durum_ikonu = "✅ Bilindi" if k.get("bilindi") else "⏳ Bekliyor"
                        c_k1, c_k2 = st.columns([5, 1])
                        c_k1.write(f"**{k['kisi']}** → {durum_ikonu}" + (f" *(Son tahmin: {k['tahmin']})*" if k.get("tahmin") else ""))
                        if c_k2.button("🗑️", key=f"ksil_{i}"):
                            v_sil = yukle()
                            v_sil["ben_kimim"].pop(i)
                            kaydet(v_sil)
                            st.rerun()

    # --- OYUN 2: BENİ NE KADAR TANIYORSUN? ---
    elif oyun_sec == "Beni Ne Kadar Tanıyorsun?":
        st.subheader("🧠 Beni Ne Kadar Tanıyorsun?")
        st.caption(f"Kendinle ilgili çoktan seçmeli soru ekle, **{diger}** çözsün!")

        with st.form("tanim_soru_form", clear_on_submit=True):
            soru_metni = st.text_input("Soru", placeholder="Örn: En sevdiğim tatlı hangisi?")
            o1 = st.text_input("Şık A", placeholder="Örn: Kazandibi")
            o2 = st.text_input("Şık B", placeholder="Örn: Sütlaç")
            o3 = st.text_input("Şık C", placeholder="Örn: Baklava")
            dogru_sec = st.selectbox("Doğru Şık", ["A", "B", "C"])
            if st.form_submit_button("Soruyu Ekle", use_container_width=True) and soru_metni.strip() and o1.strip() and o2.strip() and o3.strip():
                v_yeni = yukle()
                v_yeni["tanim_soru"].append({
                    "soran": kim,
                    "hedef": diger,
                    "soru": soru_metni.strip(),
                    "siklar": {"A": o1.strip(), "B": o2.strip(), "C": o3.strip()},
                    "dogru": dogru_sec,
                    "cevap": None,
                })
                kaydet(v_yeni)
                bildir(diger, f"senin için yeni bir test sorusu ekledi: {soru_metni.strip()}", kim, "Tanıma Testi 🧠")
                st.rerun()

        bana_gelen_sorular = [(idx, s) for idx, s in enumerate(veri["tanim_soru"]) if s.get("hedef") == kim]
        if not bana_gelen_sorular:
            st.info(f"Şu an {kim} için çözülecek test sorusu yok.")
        else:
            for idx, s in bana_gelen_sorular:
                with st.container(border=True):
                    st.markdown(f"**{s['soran']} soruyor:** {s['soru']}")
                    secenek_listesi = [f"{k}) {val}" for k, val in s["siklar"].items()]
                    if s.get("cevap"):
                        if s["cevap"] == s["dogru"]:
                            st.success(f"✅ Doğru bildin! ({s['dogru']})")
                        else:
                            st.warning(f"❌ Senin cevabın: {s['cevap']} · Doğru şık: **{s['dogru']}**")
                    else:
                        secim = st.radio("Cevabını seç", secenek_listesi, key=f"ts_rad_{idx}")
                        if st.button("Cevapla", key=f"ts_btn_{idx}", use_container_width=True):
                            harf = secim[0]
                            v = yukle()
                            v["tanim_soru"][idx]["cevap"] = harf
                            kaydet(v)
                            bildir(
                                diger,
                                f"'{s['soru']}' sorusuna {harf} cevabını verdi! " + ("(Doğru! 🎉)" if harf == s["dogru"] else "(Yanlış 😅)"),
                                kim,
                                "Test Cevabı 🧠",
                            )
                            st.rerun()

    # --- OYUN 3: KARAR ÇARKI ---
    elif oyun_sec == "Karar Çarkı":
        st.subheader("🎡 Karar Çarkı")
        st.caption("Kararsız kaldığınız konularda seçenek ekle ve çarkı çevir!")

        with st.form("karar_ekle_form", clear_on_submit=True):
            yeni_sec = st.text_input("Yeni seçenek ekle", placeholder="Örn: Sinemaya gitmek, Sahil yürüyüşü...")
            if st.form_submit_button("Seçenek Ekle", use_container_width=True) and yeni_sec.strip():
                v_yeni = yukle()
                v_yeni["karar_secenekleri"].append(yeni_sec.strip())
                kaydet(v_yeni)
                st.rerun()

        for s_idx, sec_adi in enumerate(veri["karar_secenekleri"]):
            kc1, kc2 = st.columns([6, 1])
            kc1.write(f"• {sec_adi}")
            if kc2.button("✖", key=f"ksec_sil_{s_idx}"):
                v_sil = yukle()
                v_sil["karar_secenekleri"].pop(s_idx)
                kaydet(v_sil)
                st.rerun()

        if veri["karar_secenekleri"] and st.button("🎡 Çarkı Çevir!", key="cark_cevir_btn", use_container_width=True):
            v_cark = yukle()
            secilen = random.choice(v_cark["karar_secenekleri"])
            v_cark["son_karar"] = {"kim": kim, "secim": secilen, "zaman": datetime.now().strftime("%d.%m %H:%M")}
            kaydet(v_cark)
            bildir(diger, f"Karar Çarkı'nı çevirdi ve şu çıktı: **{secilen}** 🎡", kim, "Karar Çarkı 🎡")
            st.balloons()
            st.rerun()

        if veri.get("son_karar"):
            sk = veri["son_karar"]
            st.success(f"🎯 **Son Seçim:** {sk['secim']} *({sk['kim']} · {sk['zaman']})*")

    # --- OYUN 4: DOĞRULUK MU CESARET Mİ? ---
    elif oyun_sec == "Doğruluk mu Cesaret mi?":
        st.subheader("🎲 Doğruluk mu Cesaret mi?")
        DOGRULUK_KARTLARI = [
            "İkimizle ilgili hiç söylemediğin tatlı bir itirafın ne?",
            "İlk görüşte aklından ne geçmişti?",
            "En sevdiğin ortak anımız hangisi?",
            "Bende en çok sevdiğin huy hangisi?",
        ]
        CESARET_KARTLARI = [
            "Sohbete şu an en tatlı mesajı yaz!",
            "Bir sonraki fotoğrafa komik bir not düş!",
            "Karşı tarafa 3 kelimelik övgü gönder!",
            "Bir sonraki özel gün listesine birlikte yapılacak bir plan ekle!",
        ]
        dc1, dc2 = st.columns(2)
        if dc1.button("💬 Doğruluk Çek", key="dogruluk_btn", use_container_width=True):
            v_dm = yukle()
            kart_metni = f"💬 **Doğruluk:** {random.choice(DOGRULUK_KARTLARI)}"
            v_dm["dm_kart"] = {"kim": kim, "metin": kart_metni, "zaman": datetime.now().strftime("%H:%M")}
            kaydet(v_dm)
            bildir(diger, f"Doğruluk kartı çekti: {kart_metni}", kim, "Doğruluk mu Cesaret mi? 🎲")
            st.rerun()
        if dc2.button("🔥 Cesaret Çek", key="cesaret_btn", use_container_width=True):
            v_dm = yukle()
            kart_metni = f"🔥 **Cesaret:** {random.choice(CESARET_KARTLARI)}"
            v_dm["dm_kart"] = {"kim": kim, "metin": kart_metni, "zaman": datetime.now().strftime("%H:%M")}
            kaydet(v_dm)
            bildir(diger, f"Cesaret kartı çekti: {kart_metni}", kim, "Doğruluk mu Cesaret mi? 🎲")
            st.rerun()

        if veri.get("dm_kart"):
            with st.container(border=True):
                st.markdown(f"**Çeken:** {veri['dm_kart']['kim']} · {veri['dm_kart']['zaman']}")
                st.markdown(veri["dm_kart"]["metin"])

    # --- OYUN 5: AKLIMDAKİ SAYI ---
    elif oyun_sec == "Aklımdaki Sayı":
        st.subheader("🔢 Aklımdaki Sayı (1 - 100)")
        st.caption("Bir kişi gizli sayı tutar (karşı taraf görmez), diğeri tahmin eder.")

        gs = veri.get("gizli_sayi")
        if not gs or gs.get("bitti"):
            with st.form("gizli_sayi_form", clear_on_submit=True):
                tutulan = st.number_input("Gizli Sayını Tut (1-100)", min_value=1, max_value=100, value=42)
                if st.form_submit_button("Gizli Sayıyı Kaydet", use_container_width=True):
                    v_gs = yukle()
                    v_gs["gizli_sayi"] = {
                        "tutan": kim,
                        "tahminci": diger,
                        "sayi": int(tutulan),
                        "denemeler": [],
                        "bitti": False,
                    }
                    kaydet(v_gs)
                    bildir(diger, "1 ile 100 arasında gizli bir sayı tuttu! Tahmin etmeye başla 🔢", kim, "Aklımdaki Sayı 🔢")
                    st.rerun()

        gs = yukle().get("gizli_sayi")
        if gs:
            with st.container(border=True):
                st.markdown(f"**Sayıyı Tutan:** {gs['tutan']} · **Tahmin Eden:** {gs['tahminci']}")
                if gs.get("bitti"):
                    st.success(f"🎉 Sayı bulundu! Gizli sayı: **{gs['sayi']}** ({len(gs['denemeler'])} denemede)")
                    if st.button("Yeni Tur Başlat", key="gs_yeni_tur", use_container_width=True):
                        v_gs = yukle()
                        v_gs["gizli_sayi"] = None
                        kaydet(v_gs)
                        st.rerun()
                else:
                    if kim == gs["tahminci"]:
                        tahmin_s = st.number_input("Tahminin", min_value=1, max_value=100, value=50, key="gs_tahmin_in")
                        if st.button("Sayıyı Tahmin Et", key="gs_tahmin_btn", use_container_width=True):
                            v = yukle()
                            g_curr = v["gizli_sayi"]
                            if int(tahmin_s) == int(g_curr["sayi"]):
                                g_curr["denemeler"].append(f"{tahmin_s} → DOĞRU! 🎉")
                                g_curr["bitti"] = True
                                kaydet(v)
                                bildir(diger, f"gizli sayıyı ({g_curr['sayi']}) DOĞRU bildi! 🎉", kim, "Sayı Bulundu 🎉")
                                st.balloons()
                                st.rerun()
                            elif int(tahmin_s) < int(g_curr["sayi"]):
                                g_curr["denemeler"].append(f"{tahmin_s} → Daha BÜYÜK ↑")
                                kaydet(v)
                                bildir(diger, f"{tahmin_s} tahminini yaptı (Daha büyük lazım)", kim, "Sayı Tahmini 🔢")
                                st.rerun()
                            else:
                                g_curr["denemeler"].append(f"{tahmin_s} → Daha KÜÇÜK ↓")
                                kaydet(v)
                                bildir(diger, f"{tahmin_s} tahminini yaptı (Daha küçük lazım)", kim, "Sayı Tahmini 🔢")
                                st.rerun()
                    else:
                        st.info(f"Gizli sayı: **{gs['sayi']}** (sadece sen görüyorsun)")

                for d_satir in gs.get("denemeler", []):
                    st.write(f"• {d_satir}")

    # --- OYUN 6: KELİME ZİNCİRİ ---
    elif oyun_sec == "Kelime Zinciri":
        st.subheader("🔤 Kelime Zinciri")
        guncel_v = yukle()
        zincir = guncel_v.get("kelime_zinciri", [])
        son_harf = turkce_son_harf(zincir[-1]["kelime"]) if zincir else ""

        if zincir:
            st.markdown(f"Son kelime: **{zincir[-1]['kelime']}** (*{zincir[-1]['kim']}*) → Sıradaki harf: **`{son_harf.upper()}`**")
        else:
            st.info("Zinciri başlatmak için ilk kelimeyi yaz!")

        with st.form("kelime_zinciri_form", clear_on_submit=True):
            yeni_kelime = st.text_input(
                "Kelime yaz",
                placeholder=f"'{son_harf.upper()}' ile başlayan bir kelime..." if son_harf else "İlk kelime...",
            )
            gonder_kelime = st.form_submit_button("Zincire Ekle", use_container_width=True)

        if gonder_kelime and yeni_kelime.strip():
            temiz_k = yeni_kelime.strip()
            ilk_h = temiz_k[0].lower()
            if not son_harf or ilk_h == son_harf:
                v_kz = yukle()
                v_kz["kelime_zinciri"].append({
                    "kim": kim,
                    "kelime": temiz_k,
                    "zaman": datetime.now().strftime("%H:%M"),
                })
                kaydet(v_kz)
                bildir(
                    diger,
                    f"Kelime Zinciri'ne '{temiz_k}' ekledi! Sıra '{turkce_son_harf(temiz_k).upper()}' harfinde 🔤",
                    kim,
                    "Kelime Zinciri 🔤",
                )
                st.rerun()
            else:
                st.error(f"Kelime '{son_harf.upper()}' harfi ile başlamalı!")

        if zincir and st.button("Zinciri Sıfırla", key="kz_sifirla_btn", use_container_width=True):
            v_kz = yukle()
            v_kz["kelime_zinciri"] = []
            kaydet(v_kz)
            st.rerun()

        for item in reversed(zincir[-20:]):
            st.write(f"**{item['kim']}:** {item['kelime']} *({item['zaman']})*")


# ============================================================
# 5. ÖZEL SEKMESİ (Tekrarlı Günler, Çalma Listesi, Kategorili Liste, Ayarlar)
# ============================================================
with sek[4]:
    st.subheader("⏳ Özel günler")
    with st.form("gun_form", clear_on_submit=True):
        c_g1, c_g2 = st.columns([2, 1])
        ad = c_g1.text_input("Ne için? (yıldönümü, doğum günü, tatil...)")
        tr = c_g2.date_input("Tarih")
        yillik = st.checkbox("Her yıl tekrarla (Yıldönümü / Doğum günü)")
        if st.form_submit_button("Ekle", use_container_width=True) and ad.strip():
            veri["gunler"].append({"ad": ad.strip(), "tarih": tr.isoformat(), "yillik": yillik})
            kaydet(veri)
            bildir(diger, f"yeni özel gün ekledi: {ad.strip()} ({tr.strftime('%d.%m.%Y')})", kim, "Yeni Özel Gün ⏳")
            st.rerun()

    bugun = date.today()
    for i, g in enumerate(veri["gunler"]):
        hedef = date.fromisoformat(g["tarih"])
        if g.get("yillik"):
            try:
                hedef = hedef.replace(year=bugun.year)
            except ValueError:
                hedef = hedef.replace(year=bugun.year, day=28)
            if hedef < bugun:
                try:
                    hedef = hedef.replace(year=bugun.year + 1)
                except ValueError:
                    hedef = hedef.replace(year=bugun.year + 1, day=28)
        kalan = (hedef - bugun).days
        c1, c2 = st.columns([5, 1])
        tekrar_etiket = " 🔁" if g.get("yillik") else ""
        durum = "bugün! 🎉" if kalan == 0 else f"{kalan} gün kaldı" if kalan > 0 else "geçti"
        c1.write(f"**{g['ad']}**{tekrar_etiket}: {durum}")
        if c2.button("✖", key=f"gsil_{i}"):
            veri["gunler"].pop(i)
            kaydet(veri)
            st.rerun()

    st.subheader("🎵 Bizim şarkılarımız")
    if os.path.exists(ESKI_SARKI) and not veri["sarkilar"]:
        yeni_yol = os.path.join(SARKI_KLASORU, "bizim_sarkimiz.mp3")
        os.replace(ESKI_SARKI, yeni_yol)
        veri["sarkilar"].append({"dosya": "bizim_sarkimiz.mp3", "ad": "İlk Şarkımız", "kim": ISIMLER[0], "not": ""})
        kaydet(veri)

    with st.form("sarki_form", clear_on_submit=True):
        mp3 = st.file_uploader("Şarkı yükle (mp3)", type=["mp3"])
        sarki_ad = st.text_input("Şarkı adı")
        sarki_not = st.text_input("Bu şarkı sana neyi hatırlatıyor? (isteğe bağlı)")
        if st.form_submit_button("Çalma listesine ekle", use_container_width=True) and mp3 is not None:
            dosya_adi = f"sarki_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
            with open(os.path.join(SARKI_KLASORU, dosya_adi), "wb") as f:
                f.write(mp3.getbuffer())
            gosterim_adi = sarki_ad.strip() or mp3.name
            veri["sarkilar"].append({
                "dosya": dosya_adi,
                "ad": gosterim_adi,
                "kim": kim,
                "not": sarki_not.strip(),
            })
            kaydet(veri)
            bildir(diger, f"çalma listesine yeni şarkı ekledi: {gosterim_adi} 🎵", kim, "Yeni Şarkı 🎵")
            st.rerun()

    for s_idx, s in enumerate(veri["sarkilar"]):
        syol = os.path.join(SARKI_KLASORU, s["dosya"])
        if os.path.exists(syol):
            sc1, sc2 = st.columns([5, 1])
            sc1.markdown(f"**🎶 {s['ad']}** — *{s['kim']}*" + (f" · _{s['not']}_" if s.get("not") else ""))
            st.audio(syol)
            if sc2.button("🗑️", key=f"sarki_sil_{s_idx}"):
                os.remove(syol)
                veri["sarkilar"].pop(s_idx)
                kaydet(veri)
                st.rerun()

    st.subheader("✅ Birlikte yapacaklarımız")
    KATEGORILER = ["Genel", "Gezi / Tatil", "Yeme-İçme", "Evde Aktivite", "Film / Dizi"]
    with st.form("liste_form", clear_on_submit=True):
        lc1, lc2 = st.columns([2, 1])
        yeni = lc1.text_input("Yeni plan")
        kat = lc2.selectbox("Kategori", KATEGORILER)
        if st.form_submit_button("Ekle", use_container_width=True) and yeni.strip():
            veri["liste"].append({"ad": yeni.strip(), "kat": kat, "yapildi": False})
            kaydet(veri)
            bildir(diger, f"yapılacaklar listesine ekledi [{kat}]: {yeni.strip()}", kim, "Yeni Plan ✅")
            st.rerun()

    secili_kat = st.selectbox("Plan Kategorisi", ["Tümü"] + KATEGORILER)
    for i, it in enumerate(veri["liste"]):
        if secili_kat != "Tümü" and it.get("kat", "Genel") != secili_kat:
            continue
        c_l1, c_l2 = st.columns([6, 1])
        etiket_str = f"[{it.get('kat', 'Genel')}] {it['ad']}"
        isaret = c_l1.checkbox(etiket_str, value=it["yapildi"], key=f"l{i}")
        if isaret != it["yapildi"]:
            veri["liste"][i]["yapildi"] = isaret
            kaydet(veri)
            if isaret:
                bildir(diger, f"birlikte yapılacak bir maddeyi tamamladı: {it['ad']} 🎉", kim, "Plan Tamamlandı ✅")
            st.rerun()
        if c_l2.button("✖", key=f"lsil_{i}"):
            veri["liste"].pop(i)
            kaydet(veri)
            st.rerun()

    st.divider()
    st.subheader("⚙️ Yönetim & Yedekleme")
    st.download_button(
        label="📦 Tüm Anıları ve Fotoğrafları Yedekle (.zip)",
        data=yedek_zip_olustur(),
        file_name=f"ani_yedek_{date.today().isoformat()}.zip",
        mime="application/zip",
        use_container_width=True,
    )

    with st.expander("🕰️ Başlangıç Tarih ve Saatini Düzenle"):
        yeni_tarih = st.date_input("Başlangıç Tarihi", value=baslangic_dt.date())
        yeni_saat = st.time_input("Başlangıç Saati", value=baslangic_dt.time().replace(microsecond=0))
        if st.button("Sayacı Güncelle"):
            baslangic_zamani_kaydet(datetime.combine(yeni_tarih, yeni_saat))
            st.success("Başlangıç zamanı güncellendi!")
            st.rerun()
