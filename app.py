<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Oturum Aç</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: "Segoe UI", Roboto, system-ui, -apple-system, sans-serif;
    }

    body {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: #f0f4f9;
      color: #1f1f1f;
      padding: 20px;
    }

    .auth-card {
      width: 100%;
      max-width: 440px;
      background: #ffffff;
      border-radius: 24px;
      padding: 36px 40px;
      box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
    }

    .brand-mark {
      font-size: 1.15rem;
      font-weight: 600;
      color: #1a73e8;
      margin-bottom: 14px;
      letter-spacing: -0.2px;
    }

    h1 {
      font-size: 1.65rem;
      font-weight: 400;
      margin-bottom: 8px;
      color: #1f1f1f;
    }

    .subtitle {
      font-size: 0.92rem;
      color: #444746;
      margin-bottom: 24px;
      line-height: 1.4;
    }

    .account-chip {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 12px;
      border: 1px solid #c4c7c5;
      border-radius: 999px;
      font-size: 0.85rem;
      color: #1f1f1f;
      background: #f8fafd;
      margin-bottom: 20px;
    }

    .field-group {
      margin-bottom: 16px;
    }

    .input-box {
      position: relative;
      display: flex;
      align-items: center;
    }

    input[type="text"],
    input[type="password"] {
      width: 100%;
      height: 52px;
      padding: 12px 16px;
      border: 1px solid #747775;
      border-radius: 8px;
      font-size: 1rem;
      color: #1f1f1f;
      background: #ffffff;
      outline: none;
      transition: border-color 0.15s, box-shadow 0.15s;
    }

    input:focus {
      border-color: #1a73e8;
      box-shadow: inset 0 0 0 1px #1a73e8;
    }

    .show-pass-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 10px;
      font-size: 0.875rem;
      color: #444746;
      cursor: pointer;
    }

    .error-text {
      margin-top: 8px;
      font-size: 0.82rem;
      color: #b3261e;
      min-height: 18px;
    }

    .actions {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-top: 28px;
    }

    .btn-secondary {
      background: transparent;
      border: none;
      color: #1a73e8;
      font-size: 0.9rem;
      font-weight: 500;
      padding: 10px 14px;
      border-radius: 999px;
      cursor: pointer;
    }

    .btn-secondary:hover {
      background: #f1f5fe;
    }

    .btn-primary {
      background: #1a73e8;
      border: none;
      color: #ffffff;
      font-size: 0.9rem;
      font-weight: 500;
      padding: 10px 24px;
      border-radius: 999px;
      cursor: pointer;
    }

    .btn-primary:hover {
      background: #1558b0;
    }

    .step {
      display: none;
    }

    .step.active {
      display: block;
    }
  </style>
</head>
<body>
  <div class="auth-card">
    <div class="brand-mark">Hesap Portalı</div>

    <!-- Adım 1: E-posta / Kullanıcı Adı -->
    <div class="step active" id="stepEmail">
      <h1>Oturum aç</h1>
      <p class="subtitle">Hesabınıza devam etmek için e-posta adresinizi girin</p>

      <div class="field-group">
        <div class="input-box">
          <input type="text" id="emailInput" placeholder="E-posta veya telefon" autocomplete="username" />
        </div>
        <div class="error-text" id="emailError"></div>
      </div>

      <div class="actions">
        <button type="button" class="btn-secondary" id="clearEmailBtn">Temizle</button>
        <button type="button" class="btn-primary" id="nextBtn">İleri</button>
      </div>
    </div>

    <!-- Adım 2: Şifre -->
    <div class="step" id="stepPassword">
      <h1>Hoş geldiniz</h1>
      <div class="account-chip" id="selectedAccount">kullanici@ornek.com</div>

      <div class="field-group">
        <div class="input-box">
          <input type="password" id="passwordInput" placeholder="Şifrenizi girin" autocomplete="current-password" />
        </div>
        <label class="show-pass-row">
          <input type="checkbox" id="togglePass" />
          <span>Şifreyi göster</span>
        </label>
        <div class="error-text" id="passwordError"></div>
      </div>

      <div class="actions">
        <button type="button" class="btn-secondary" id="backBtn">Geri</button>
        <button type="button" class="btn-primary" id="submitBtn">Oturum aç</button>
      </div>
    </div>
  </div>

  <script>
    const stepEmail = document.getElementById("stepEmail");
    const stepPassword = document.getElementById("stepPassword");
    const emailInput = document.getElementById("emailInput");
    const passwordInput = document.getElementById("passwordInput");
    const emailError = document.getElementById("emailError");
    const passwordError = document.getElementById("passwordError");
    const selectedAccount = document.getElementById("selectedAccount");
    const togglePass = document.getElementById("togglePass");

    document.getElementById("clearEmailBtn").addEventListener("click", () => {
      emailInput.value = "";
      emailError.textContent = "";
      emailInput.focus();
    });

    document.getElementById("nextBtn").addEventListener("click", () => {
      const val = emailInput.value.trim();
      if (!val || !val.includes("@")) {
        emailError.textContent = "Geçerli bir e-posta adresi girin.";
        return;
      }
      emailError.textContent = "";
      selectedAccount.textContent = val;
      stepEmail.classList.remove("active");
      stepPassword.classList.add("active");
      passwordInput.focus();
    });

    document.getElementById("backBtn").addEventListener("click", () => {
      passwordError.textContent = "";
      stepPassword.classList.remove("active");
      stepEmail.classList.add("active");
      emailInput.focus();
    });

    togglePass.addEventListener("change", () => {
      passwordInput.type = togglePass.checked ? "text" : "password";
    });

    document.getElementById("submitBtn").addEventListener("click", () => {
      if (passwordInput.value.length < 6) {
        passwordError.textContent = "Şifre en az 6 karakter olmalı.";
        return;
      }
      passwordError.style.color = "#137333";
      passwordError.textContent = "Örnek form kontrolü tamamlandı.";
    });
  </script>
</body>
</html>
