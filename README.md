# Tilik Retur

Prediksi pengajuan retur sebelum ada permintaan. Proyek Bimbingan Karir Data Science 2026/2027, Ahmad Nadhif.

## Local
Pakai Python versi yang tercatat di python-version.txt. Ekstrak semua isi ZIP ke satu folder. Dari folder tersebut jalankan

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python test_app.py
    .venv\Scripts\python -m streamlit run app.py

Pada Linux atau macOS ganti .venv\Scripts\python dengan .venv/bin/python. Buka http://localhost:8501 dan coba dua contoh pesanan. Gunakan model.joblib dari proyek tepercaya saja.

## Streamlit Community Cloud

1. Unggah seluruh isi folder ini ke root repositori GitHub baru, termasuk model.joblib, retur_features.py, info.json, hasil.csv, pengaruh.csv dan requirements.txt. Tidak perlu mengunggah CSV mentah.
2. Di https://share.streamlit.io/ pilih Create app, lalu Yup, I have an app. Pilih repositori dan branch yang berisi app.py. Main file path adalah app.py.
3. Di Advanced settings pilih versi Python sesuai python-version.txt. Deploy. Pastikan akses publik lalu uji tautan di jendela privat. Coba kedua contoh dan tab Evaluasi model.
4. Jika model dilatih ulang, ganti seluruh isi folder dengan keluaran baru secara bersamaan. Pipeline dan versinya harus cocok.

## Interpretasi

Prediksi 1 menyarankan pemeriksaan. Skor bukan peluang terkalibrasi. Jumlah kontak harus dihitung sebelum retur. Tanggal kontak tidak tersedia sehingga asumsi itu belum dapat diverifikasi. Model tidak menentukan apakah pelanggan berhak mengembalikan barang. Tabel hasil.csv menyajikan sembilan eksperimen. Fitur di pengaruh.csv diurutkan menurut penurunan F1 saat diacak.

Sumber data https://www.kaggle.com/datasets/muhaldo/bk-ds-ecommerce-return
Panduan https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy