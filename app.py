<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Giriş Yap</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }

    body {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: #0f172a;
      color: #f8fafc;
      padding: 20px;
    }

    .login-card {
      width: 100%;
      max-width: 390px;
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 14px;
      padding: 28px;
      box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
    }

    .login-header {
      margin-bottom: 22px;
    }

    .login-header h1 {
      font-size: 1.5rem;
      margin-bottom: 6px;
    }

    .login-header p {
      font-size: 0.9rem;
      color: #94a3b8;
    }

    .form-group {
      margin-bottom: 16px;
    }

    label {
      display: block;
      font-size: 0.875rem;
      margin-bottom: 6px;
      color: #e2e8f0;
    }

    .input-wrapper {
      position: relative;
      display: flex;
      align-items: center;
    }

    input[type="email"],
    input[type="password"],
    input[type="text"] {
      width: 100%;
      padding: 11px 14px;
      border-radius: 8px;
      border: 1px solid #475569;
      background: #0f172a;
      color: #f8fafc;
      font-size: 0.95rem;
      outline: none;
      transition: border-color 0.2s;
    }

    input:focus {
      border-color: #38bdf8;
    }

    .toggle-btn {
      position: absolute;
      right: 10px;
      background: none;
      border: none;
      color: #94a3b8;
      font-size: 0.8rem;
      cursor: pointer;
      padding: 4px 6px;
    }

    .toggle-btn:hover {
      color: #f8fafc;
    }

    .form-options {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 0.85rem;
      color: #cbd5e1;
      margin-bottom: 20px;
    }

    .remember {
      display: flex;
      align-items: center;
      gap: 6px;
      cursor: pointer;
    }

    .submit-btn {
      width: 100%;
      padding: 12px;
      border: none;
      border-radius: 8px;
      background: #0284c7;
      color: #ffffff;
      font-size: 0.95rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s;
    }

    .submit-btn:hover {
      background: #0369a1;
    }

    .status-msg {
      margin-top: 14px;
      font-size: 0.85rem;
      min-height: 20px;
      color: #38bdf8;
    }
  </style>
</head>
<body>
  <main class="login-card">
    <div class="login-header">
      <h1>Giriş Yap</h1>
      <p>Devam etmek için bilgilerini gir.</p>
    </div>

    <form id="loginForm" novalidate>
      <div class="form-group">
        <label for="email">E-posta</label>
        <input id="email" name="email" type="email" placeholder="ornek@alanadi.com" required />
      </div>

      <div class="form-group">
        <label for="password">Şifre</label>
        <div class="input-wrapper">
          <input id="password" name="password" type="password" placeholder="••••••••" required />
          <button type="button" class="toggle-btn" id="togglePassword">Göster</button>
        </div>
      </div>

      <div class="form-options">
        <label class="remember">
          <input type="checkbox" id="rememberMe" />
          <span>Beni hatırla</span>
        </label>
      </div>

      <button type="submit" class="submit-btn">Giriş Yap</button>
      <div class="status-msg" id="statusMsg" aria-live="polite"></div>
    </form>
  </main>

  <script>
    const form = document.getElementById("loginForm");
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const toggleBtn = document.getElementById("togglePassword");
    const statusMsg = document.getElementById("statusMsg");

    toggleBtn.addEventListener("click", () => {
      const isHidden = passwordInput.type === "password";
      passwordInput.type = isHidden ? "text" : "password";
      toggleBtn.textContent = isHidden ? "Gizle" : "Göster";
    });

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const email = emailInput.value.trim();
      const password = passwordInput.value;

      if (!email || !email.includes("@")) {
        statusMsg.style.color = "#f87171";
        statusMsg.textContent = "Lütfen geçerli bir e-posta adresi gir.";
        return;
      }

      if (password.length < 6) {
        statusMsg.style.color = "#f87171";
        statusMsg.textContent = "Şifre en az 6 karakter olmalı.";
        return;
      }

      statusMsg.style.color = "#34d399";
      statusMsg.textContent = "Form doğrulaması başarılı (örnek arayüz).";
    });
  </script>
</body>
</html>
