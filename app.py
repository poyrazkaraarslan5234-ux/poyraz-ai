import os
import json
import random
import urllib.request
from datetime import datetime, date, timedelta
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

# ================= AYARLAR (BURAYI DÜZENLE) =================
ISIMLER = ["Ben", "Sevgilim"]   # ikinizin ismi
NTFY = ""                       # telefon bildirimi için gizli bir kelime yaz (örn: "bizim-3gun-x7k2q9"), boşsa kapalı
# ============================================================

st.set_page_config(page_title="3 Gün", page_icon="🌈", layout="centered")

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

# Klasör ve zaman dosyası ESKİSİYLE AYNI: sayaç kaldığı yerden devam eder
KLASOR_ADI = "ani_fotograflari"
ZAMAN_DOSYASI = os.path.join(KLASOR_ADI, "baslangic_zamani.txt")
VERI = os.path.join(KLASOR_ADI, "veri.json")
SARKI = os.path.join(KLASOR_ADI, "sarki.mp3")
os.makedirs(KLASOR_ADI, exist_ok=True)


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


def yukle():
    try:
        with open(VERI, "r", encoding="utf-8") as f:
            v = json.load(f)
    except Exception:
        v = {}
    for k, d in {"mesaj": [], "gunluk": [], "kapsul": [], "liste": [], "gunler": [], "foto": {}}.items():
        v.setdefault(k, d)
    return v


def kaydet(v):
    with open(VERI, "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, indent=1)


def bildir(alici, metin, gonderen):
    # ntfy.sh ile telefona anlık bildirim (NTFY boşsa çalışmaz)
    if not NTFY:
        return
    try:
        urllib.request.urlopen(
            urllib.request.Request(
                f"https://ntfy.sh/{NTFY}-{ISIMLER.index(alici)}",
                data=f"{gonderen}: {metin}".encode("utf-8"),
                headers={"Title": "Yeni mesaj"},
            ),
            timeout=4,
        )
    except Exception:
        pass


def foto_tarihi(ad):
    try:
        return datetime.strptime(ad[:8], "%Y%m%d").date()
    except Exception:
        return date.today()


baslangic_dt = baslangic_zamani_al()
baslangic_ms = int(baslangic_dt.timestamp() * 1000)

# --- EN ÜSTTE RENGARENK KOCAMAN GÜN SAYACI (DEĞİŞMEDİ) ---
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

# --- ROZETLER + RASTGELE ANI ---
gun = (datetime.now() - baslangic_dt).days
ROZET = [(7, "1 Hafta"), (30, "1 Ay"), (50, "50 Gün"), (100, "100 Gün"), (182, "6 Ay"),
         (365, "1 Yıl"), (500, "500 Gün"), (730, "2 Yıl"), (1000, "1000 Gün")]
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
resimler = [f for f in sorted(os.listdir(KLASOR_ADI), reverse=True)
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]

adaylar = [("foto", f) for f in resimler] + [("not", g) for g in veri["gunluk"]]
if adaylar:
    tur, x = random.Random(date.today().isoformat()).choice(adaylar)
    with st.expander("✨ Bugünün anısı"):
        if tur == "foto":
            st.image(os.path.join(KLASOR_ADI, x), use_container_width=True)
            st.caption(f"{(date.today() - foto_tarihi(x)).days} gün önce")
        else:
            st.write(x["metin"])
            st.caption(f"{x['kim']} · {x['tarih']}")

# Giriş yok; mesajlarda kimin yazdığı bilinsin diye küçük bir seçici var
# İpucu: adresin sonuna ?kim=Sevgilim ekleyip yer imine kaydedersen otomatik seçilir
_ilk = st.query_params.get("kim", ISIMLER[0])
kim = st.radio("Sen kimsin?", ISIMLER, index=ISIMLER.index(_ilk) if _ilk in ISIMLER else 0,
               horizontal=True, key="kim")
diger = [i for i in ISIMLER if i != kim][0]

# --- KALPLİ TEMALAR (arka plan + yukarı süzülen kalpler) ---
TEMALAR = {
    "pembe": ("💗 Pembe Kalpler", "linear-gradient(135deg, #ffdde1 0%, #ee9ca7 55%, #ffc3d0 100%)", ["💗", "💖", "💕", "🩷"]),
    "mor": ("💜 Mor Rüya", "linear-gradient(135deg, #e0c3fc 0%, #b8a7f5 50%, #8ec5fc 100%)", ["💜", "💙", "🤍", "💞"]),
    "kirmizi": ("❤️ Kırmızı Aşk", "linear-gradient(135deg, #ff9a9e 0%, #fad0c4 50%, #fbc2eb 100%)", ["❤️", "💘", "💝", "🌹"]),
    "gokkusagi": ("🌈 Gökkuşağı (eski)", None, []),
}
_t = st.query_params.get("tema", "pembe")
tema = st.selectbox("Tema", list(TEMALAR), index=list(TEMALAR).index(_t) if _t in TEMALAR else 0,
                    format_func=lambda k: TEMALAR[k][0], key="tema")
st.query_params["tema"] = tema  # sayfa yenilenince seçim kaybolmasın
_, bg, kalpler = TEMALAR[tema]
if bg:
    rnd = random.Random(7)
    spans = "".join(
        f'<span style="left:{rnd.randint(0, 95)}%;font-size:{rnd.randint(18, 42)}px;'
        f'animation-duration:{rnd.randint(12, 26)}s;animation-delay:-{rnd.randint(0, 25)}s">'
        f'{rnd.choice(kalpler)}</span>'
        for _ in range(22)
    )
    st.markdown(
        f"""
        <style>
            .stApp {{ background: {bg}; background-attachment: fixed; }}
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

sek = st.tabs(["💌 Mesajlar", "📸 Fotoğraflar", "📖 Günlük", "⏳ Özel"])


# --- MESAJLAR (5 saniyede bir kendini yeniler, yeni mesajda bildirim) ---
@st.fragment(run_every=5)
def mesajlar():
    v = yukle()
    m = v["mesaj"]
    son = st.session_state.setdefault("son", len(m))
    for x in m[son:]:
        if x["kim"] != kim:
            st.toast(f"💌 {x['kim']}: {x['metin']}")
    st.session_state.son = len(m)
    for x in m[-50:]:
        benim = x["kim"] == kim
        with st.chat_message("user" if benim else "assistant", avatar="🧡" if benim else "💙"):
            st.caption(f"{x['kim']} · {x['zaman']}")
            st.write(x["metin"])
    with st.form("msj", clear_on_submit=True):
        t = st.text_input("Mesaj yaz", label_visibility="collapsed", placeholder="Mesaj yaz...")
        if st.form_submit_button("Gönder", use_container_width=True) and t.strip():
            v = yukle()
            v["mesaj"].append({"kim": kim, "metin": t.strip(), "zaman": datetime.now().strftime("%d.%m %H:%M")})
            kaydet(v)
            bildir(diger, t.strip(), kim)
            st.session_state.son = len(v["mesaj"])
            st.rerun(scope="fragment")


with sek[0]:
    mesajlar()

# --- FOTOĞRAFLAR ---
with sek[1]:
    with st.form("foto_yukleme", clear_on_submit=True):
        dosya = st.file_uploader("Fotoğraf yükle", type=["jpg", "jpeg", "png", "webp"])
        baslik = st.text_input("Başlık (isteğe bağlı)")
        ekle = st.form_submit_button("Yükle", use_container_width=True)
        if ekle and dosya is not None:
            img = Image.open(dosya).convert("RGB")
            dosya_adi = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
            img.save(os.path.join(KLASOR_ADI, dosya_adi), format="JPEG", quality=90)
            veri["foto"][dosya_adi] = {"baslik": baslik.strip(), "fav": False}
            kaydet(veri)
            st.rerun()

    sadece_fav = st.toggle("❤️ Sadece favoriler")
    gosterilecek = [f for f in resimler if not sadece_fav or veri["foto"].get(f, {}).get("fav")]
    sutunlar = st.columns(2)
    for idx, dosya_adi in enumerate(gosterilecek):
        yol = os.path.join(KLASOR_ADI, dosya_adi)
        meta = veri["foto"].get(dosya_adi, {"baslik": "", "fav": False})
        with sutunlar[idx % 2]:
            st.image(yol, use_container_width=True)
            st.caption(f"{meta['baslik']} · {foto_tarihi(dosya_adi).strftime('%d.%m.%Y')}".strip(" ·"))
            b1, b2 = st.columns(2)
            if b1.button("❤️" if meta["fav"] else "🤍", key=f"fav_{dosya_adi}"):
                veri["foto"][dosya_adi] = {**meta, "fav": not meta["fav"]}
                kaydet(veri)
                st.rerun()
            if b2.button("Sil", key=f"sil_{dosya_adi}"):
                os.remove(yol)
                veri["foto"].pop(dosya_adi, None)
                kaydet(veri)
                st.rerun()

# --- GÜNLÜK + ZAMAN KAPSÜLÜ ---
with sek[2]:
    with st.form("gunluk_form", clear_on_submit=True):
        metin = st.text_area("Bugün ne oldu? Anı defterine yaz")
        if st.form_submit_button("Kaydet", use_container_width=True) and metin.strip():
            veri["gunluk"].append({"kim": kim, "metin": metin.strip(), "tarih": date.today().strftime("%d.%m.%Y")})
            kaydet(veri)
            st.rerun()
    for g in reversed(veri["gunluk"]):
        st.markdown(f"**{g['kim']}** · {g['tarih']}\n\n{g['metin']}")
        st.divider()

    st.subheader("🔒 Zaman kapsülü")
    with st.form("kapsul_form", clear_on_submit=True):
        kt = st.text_area("Gelecekteki bize not")
        ac = st.date_input("Şu tarihte açılsın", min_value=date.today() + timedelta(days=1))
        if st.form_submit_button("Kapsülü kilitle", use_container_width=True) and kt.strip():
            veri["kapsul"].append({"kim": kim, "metin": kt.strip(), "ac": ac.isoformat()})
            kaydet(veri)
            st.rerun()
    for k in veri["kapsul"]:
        kalan = (date.fromisoformat(k["ac"]) - date.today()).days
        if kalan > 0:
            st.info(f"🔒 {k['kim']} bir kapsül bıraktı, {kalan} gün sonra açılır")
        else:
            st.success(f"💌 {k['kim']} ({k['ac']}): {k['metin']}")

# --- ÖZEL: GERİ SAYIM, ŞARKI, ORTAK LİSTE ---
with sek[3]:
    st.subheader("⏳ Özel günler")
    with st.form("gun_form", clear_on_submit=True):
        ad = st.text_input("Ne için? (yıldönümü, tatil...)")
        tr = st.date_input("Tarih", min_value=date.today())
        if st.form_submit_button("Ekle", use_container_width=True) and ad.strip():
            veri["gunler"].append({"ad": ad.strip(), "tarih": tr.isoformat()})
            kaydet(veri)
            st.rerun()
    for i, g in enumerate(veri["gunler"]):
        kalan = (date.fromisoformat(g["tarih"]) - date.today()).days
        c1, c2 = st.columns([5, 1])
        c1.write(f"**{g['ad']}**: " + ("bugün! 🎉" if kalan == 0 else f"{kalan} gün kaldı" if kalan > 0 else "geçti"))
        if c2.button("✖", key=f"gsil_{i}"):
            veri["gunler"].pop(i)
            kaydet(veri)
            st.rerun()

    st.subheader("🎵 Bizim şarkımız")
    if os.path.exists(SARKI):
        st.audio(SARKI)
    mp3 = st.file_uploader("Şarkı yükle / değiştir (mp3)", type=["mp3"])
    if mp3 is not None and st.button("Şarkıyı kaydet"):
        with open(SARKI, "wb") as f:
            f.write(mp3.getbuffer())
        st.rerun()

    st.subheader("✅ Birlikte yapacaklarımız")
    with st.form("liste_form", clear_on_submit=True):
        yeni = st.text_input("Yeni plan")
        if st.form_submit_button("Ekle", use_container_width=True) and yeni.strip():
            veri["liste"].append({"ad": yeni.strip(), "yapildi": False})
            kaydet(veri)
            st.rerun()
    for i, it in enumerate(veri["liste"]):
        isaret = st.checkbox(it["ad"], value=it["yapildi"], key=f"l{i}")
        if isaret != it["yapildi"]:
            veri["liste"][i]["yapildi"] = isaret
            kaydet(veri)
            st.rerun()
