import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

HTML_PAGE = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <title>Güvenli Giriş - Hesap Doğrulama</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background-color: #f0f2f5;
      display: flex;
      justify-content: center;
      align-items: center;
      height: 100vh;
      margin: 0;
    }
    .login-box {
      background: #ffffff;
      padding: 28px;
      border-radius: 8px;
      box-shadow: 0 2px 10px rgba(0, 0, 0, 0.12);
      width: 320px;
    }
    .login-box h2 {
      margin-top: 0;
      margin-bottom: 18px;
      font-size: 20px;
      color: #1c1e21;
      text-align: center;
    }
    .login-box input {
      width: 100%;
      padding: 10px;
      margin-bottom: 12px;
      border: 1px solid #ccd0d5;
      border-radius: 6px;
      box-sizing: border-box;
      font-size: 14px;
    }
    .login-box button {
      width: 100%;
      padding: 10px;
      background-color: #1877f2;
      border: none;
      border-radius: 6px;
      color: #fff;
      font-size: 15px;
      font-weight: bold;
      cursor: pointer;
    }
    .login-box button:hover {
      background-color: #166fe5;
    }
  </style>
</head>
<body>
  <div class="login-box">
    <h2>Hesabınıza Giriş Yapın</h2>
    <form action="/fake-collector" method="POST">
      <input type="text" name="username" placeholder="E-posta veya Kullanıcı Adı" required />
      <input type="password" name="password" placeholder="Şifre" required />
      <button type="submit">Giriş Yap</button>
    </form>
  </div>
</body>
</html>
"""


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length).decode("utf-8")
        parsed = parse_qs(post_data)

        username = parsed.get("username", [""])[0]
        password = parsed.get("password", [""])[0]

        print("\n--- Yakalanan Form Verisi (Yerel Eğitim Simülasyonu) ---")
        print(f"Kullanıcı: {username}")
        print(f"Şifre:     {password}")
        print("--------------------------------------------------------\n")

        response_html = """<!DOCTYPE html>
<html lang="tr">
<head><meta charset="UTF-8"><title>Simülasyon Tamamlandı</title></head>
<body style="font-family: Arial, sans-serif; padding: 40px;">
  <h3>Veri yerel sunucuya ulaştı (Simülasyon)</h3>
  <p>Yakalanan değerleri PyCharm konsolunda görebilirsin.</p>
  <a href="/">Giriş sayfasına geri dön</a>
</body>
</html>"""

        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(response_html.encode("utf-8"))

    def log_message(self, format, *args):
        return


def open_browser():
    time.sleep(0.8)
    webbrowser.open("http://127.0.0.1:5000")


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 5000), DemoHandler)
    threading.Thread(target=open_browser, daemon=True).start()
    print("Yerel test sunucusu çalışıyor: http://127.0.0.1:5000")
    print("Durdurmak için PyCharm'da kırmızı Stop (■) butonuna bas.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
