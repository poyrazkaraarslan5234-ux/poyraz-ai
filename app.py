import streamlit as st

st.set_page_config(page_title="Giriş Ekranı", layout="centered")

html_code = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <style>
    body {
      min-height: 100vh;
      margin: 0;
      background: #0f172a;
      color: #f8fafc;
    }
  </style>
</head>
<body>
  <h3>Giriş Ekranı</h3>
</body>
</html>
"""

st.markdown(html_code, unsafe_allow_html=True)
