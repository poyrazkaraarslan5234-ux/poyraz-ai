
with st.sidebar:
    st.header("Menü")
    page = st.radio(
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
        "Telegram oturumu oluşturur\n"
        "        ↓\n"
        "Yeni mesajları dinler\n"
        "        ↓\n"
        "Mesaj komutla eşleşirse ilgili fonksiyonu çalıştırır\n"
        "        ↓\n"
        "Bazı komutlarda harici API'ye istek gönderir\n"
        "        ↓\n"
        "Yanıtı Telegram sohbetine yollar",
        language="text",
    )

elif page == "Komutları İncele":
    st.subheader("Komut açıklamaları")
    selected = st.selectbox("İncelemek istediğin komut", list(commands.keys()))
    item = commands[selected]

    st.markdown(f"### `{selected}` — {item['title']}")
    st.write(item["what"])
    st.write(f"**Beklediği bilgi:** {item['inputs']}")
    st.error(f"**Gizlilik / güvenlik:** {item['risk']}")

    st.divider()
    st.subheader("Bu komutun güvenli demo gösterimi")
    st.write(
        "Burada gerçek sorgu yapılmaz. Amaç, komutun ne tür bir işlem için yazıldığını "
        "göstermektir."
    )
    st.code(
        f"Komut: {selected}\n"
        f"Durum: Eğitim amaçlı önizleme\n"
        "Harici bağlantı: Kapalı\n"
        "Gerçek kişi verisi: Kullanılmıyor",
        language="text",
    )

elif page == "Kod Nasıl Çalışıyor?":
    st.subheader("Kodun önemli parçaları")
    st.markdown("**1. Kütüphaneler**")
    st.code(
        "from telethon.sync import TelegramClient, events\n"
        "from telethon.sessions import StringSession\n"
        "import requests\n"
        "import json",
        language="python",
    )
    st.write(
        "`Telethon` Telegram bağlantısı ve mesaj olayları için; `requests` web "
        "istekleri için; `json` ise API yanıtlarını okumak için kullanılmış."
    )

    st.markdown("**2. Yönetici kontrolü**")
    st.write(
        "Kod, `sudo_users` listesine eklenen Telegram kullanıcı kimliklerini kontrol ediyor. "
        "Bazı komutları yalnızca listedeki kullanıcıların kullanmasına izin veriyor."
    )

    st.markdown("**3. Mesaj dinleme**")
    st.write(
        "`@client.on(events.NewMessage(...))` yapısı, belirli biçimdeki yeni mesajları "
        "yakalamak için kullanılıyor."
    )

    st.markdown("**4. Harici servis isteği**")
    st.write(
        "`requests.get(...)` satırları, veriyi kendi içinde tutmak yerine internetteki "
        "başka sunuculardan almaya çalıştığını gösteriyor. Bu demo bu adreslere bağlanmaz."
    )

    st.markdown("**5. Sürekli çalışma**")
    st.write(
        "`client.run_until_disconnected()` Telegram bağlantısı kesilene kadar programın "
        "çalışmasını sağlar."
    )

elif page == "Güvenlik Notları":
    st.subheader("Çalıştırmadan önce bilmen gerekenler")
    st.error(
        "Dosyada Telegram API bilgileri ve StringSession isteniyor. StringSession, "
        "hesabına erişim sağlayabilecek hassas bir oturum bilgisidir. Bunu kimseyle paylaşma."
    )
    st.write(
        "Kodda ayrıca üçüncü taraf sunuculara giden adresler var. Bu sunucuların "
        "güvenilirliği veya verileri hangi kaynaktan aldığı bu dosyadan doğrulanamıyor."
    )
    st.write(
        "Dosyada görünen işlevler, kimlik numarası, telefon ve aile ilişkileri gibi "
        "hassas kişisel bilgileri sorgulamaya yönelik. Bu nedenle gerçek sorgu bağlantıları "
        "bu eğitim demosuna eklenmedi."
    )
    st.success(
        "Bu Streamlit sürümü çevrimdışı tanıtım amaçlıdır: Telegram'a bağlanmaz ve "
        "kişisel veri araması yapmaz."
    )

st.divider()
st.caption("Güvenli eğitim demosu • Gerçek Telegram/API işlemi yapılmaz")
