import streamlit as st

# Sayfa ayarları
st.set_page_config(
    page_title="Telegram Userbot Kod İnceleyici",
    page_icon="🔎",
    layout="wide",
)

# Yan menü
st.title("🔎 Telegram Userbot Kod İnceleyici")
st.caption("Gönderdiğin Python kodunun güvenli, eğitim amaçlı Streamlit demosu")

st.warning(
    "Bu uygulama gerçek Telegram hesabına bağlanmaz, API adreslerine istek göndermez "
    "ve gerçek kişilerin bilgilerini sorgulamaz. Yalnızca kodun yapısını ve komutlarını "
    "anlamanı sağlayan bir tanıtım ekranıdır."
)

commands = {
    ".sorgu": {
        "title": "Ad-soyad sorgusu",
        "what": "Kod, girilen ad ve soyadı harici bir servise göndermeye çalışıyor. "
                "İsteğe bağlı olarak il ve ilçe parametreleri de eklenebiliyor.",
        "inputs": "İsim, soyisim; isteğe bağlı il ve ilçe.",
        "risk": "Kişisel kimlik ve aile bilgilerini açığa çıkarabilecek şekilde tasarlanmış."
    },
    ".tc": {
        "title": "Kimlik numarası sorgusu",
        "what": "Girilen kimlik numarasını harici bir servise gönderip kişisel kayıt bilgileri "
                "almaya çalışıyor.",
        "inputs": "Kimlik numarası.",
        "risk": "Çok hassas kişisel verilerle ilgili."
    },
    ".gsmtc": {
        "title": "Telefon numarasından kimlik sorgusu",
        "what": "Telefon numarasını harici bir servise göndererek kimlik bilgisi bulmaya çalışıyor.",
        "inputs": "Telefon numarası.",
        "risk": "Telefon numarası ile kimlik bilgisini ilişkilendirmeye çalışıyor."
    },
    ".tcgsm": {
        "title": "Kimlik numarasından telefon sorgusu",
        "what": "Kimlik numarasını harici bir servise göndererek telefon numarası bulmaya çalışıyor.",
        "inputs": "Kimlik numarası.",
        "risk": "Kimlik bilgisi ile iletişim bilgisini ilişkilendirmeye çalışıyor."
    },
    ".aile": {
        "title": "Aile bilgisi sorgusu",
        "what": "Girilen kimlik numarası üzerinden aile üyeleri ve akrabalık bilgileri "
                "getirmeye çalışıyor.",
        "inputs": "Kimlik numarası.",
        "risk": "Birden fazla kişinin hassas kişisel verilerini açığa çıkarabilir."
    },
    ".alive": {
        "title": "Çalışma durumu mesajı",
        "what": "Telegram sohbetine botun aktif olduğunu belirten sabit bir mesaj gönderiyor.",
        "inputs": "Yok.",
        "risk": "Kodda tanımlı yönetici hesaplarıyla sınırlandırılmış."
    },
    ".komutlar": {
        "title": "Yardım / komut listesi",
        "what": "Telegram sohbetine kullanılabilir komutların açıklamasını gönderiyor.",
        "inputs": "Yok.",
        "risk": "Kodda tanımlı yönetici hesaplarıyla sınırlandırılmış."
    },
}

# st.sidebar context manager yerine doğrudan sidebar kontrolü kullanılıyor.
page = st.sidebar.radio(
    "Bir bölüm seç",
    ["Genel Bakış", "Komutları İncele", "Kod Nasıl Çalışıyor?", "Güvenlik Notları"],
)

if page == "Genel Bakış":
    st.subheader("Bu kod ne yapıyor?")
    st.write(
        "Gönderdiğin dosya, **Telethon** kütüphanesiyle bir Telegram kullanıcı hesabına "
        "bağlanmak üzere yazılmış bir Python userbot'u. Belirli mesaj komutlarını dinliyor "
        "ve bazı komutlarda üçüncü taraf API adreslerine HTTP isteği gönderiyor."
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Tanımlı komut", "7")
    c2.metric("Ana kütüphane", "Telethon")
    c3.metric("Çalışma biçimi", "Telegram userbot")

    st.info(
        "Userbot, normal bir Telegram bot hesabından farklı olarak Telegram kullanıcı "
        "hesabı oturumu üzerinden çalışabilir. Bu dosya API ID, API HASH ve oturum "
        "bilgisi istiyor."
    )

    st.subheader("Genel akış")
    st.code(
        "Başlangıç bilgilerini alır\n"
        "        ↓\n"
