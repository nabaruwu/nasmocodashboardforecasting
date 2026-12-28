NASMOCO RETAIL SALES FORECASTING — MODULAR VERSION

STRUKTUR PROJECT
- app.py                    : navigasi dan penyusunan halaman dashboard
- core/data_processing.py   : validasi, pembacaan Excel, dan preprocessing
- core/analytics.py         : agregasi analisis bisnis dan ekspor Excel
- core/forecasting.py       : feature engineering temporal-spatial, GridSearchCV, XGBoost
- ui/theme.py               : warna, font, layout, dan styling global
- ui/tables.py              : format tabel minimalis tanpa blok warna pada sel
- ui/components.py          : komponen visual dan grafik yang digunakan lintas halaman
- dataset/                  : dataset sumber
- .streamlit/config.toml    : konfigurasi Streamlit
- requirements.txt          : dependensi Python

DESAIN TABEL
Tabel menggunakan latar putih, header putih, garis pemisah tipis, dan teks netral.
Kolom perubahan hanya memakai warna teks hijau/merah yang lembut; tidak ada blok warna
pada sel sehingga angka dan isi tabel lebih mudah dibaca.

MENJALANKAN PROJECT
1. Ekstrak seluruh ZIP ke satu folder.
2. Buka terminal pada folder project.
3. Install dependensi: python -m pip install -r requirements.txt
4. Jalankan: python -m streamlit run app.py

CATATAN DATA
File Excel harus memiliki sheet bernama RETAIL 2026 dan kolom wajib: Cabang, Nomor SPK,
Tanggal SPK, Periode RS Nis, Latitude, Longitude.

CATATAN EVALUASI MODEL
- Evaluasi MAE, MAPE, dan validasi GridSearchCV/TimeSeriesSplit tetap dijalankan
  dalam proses pengujian model.
- Hasil evaluasi disimpan sebagai bagian dari hasil proses forecasting untuk kebutuhan
  pengujian internal, tetapi tidak ditampilkan sebagai menu atau halaman dashboard.
