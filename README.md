# Borderless Meeting Planner

Aplikasi web interaktif berbasis **Python** dan **Streamlit** yang memudahkan tim lintas negara untuk merencanakan rapat dan menemukan irisan jam kerja (*overlapping working hours*) secara akurat di berbagai zona waktu.

## Fitur Utama
* **Katalog 36 Kota Dunia:** Pilih dan bandingkan zona waktu dari berbagai kota besar dunia secara instan.
* **Kalkulasi Jam Kerja Bersama:** Menghitung otomatis total irisan jam kerja standar (`09:00 - 17:00` waktu lokal) dari seluruh kota yang dipilih.
* **Visualisasi Jadwal 24 Jam:** Tampilan grafik 24-jam untuk membedakan jam kerja lokal, jam irisan yang ideal untuk rapat, dan jam di luar jam kerja.
* **Jam Lokal Real-Time:** Menampilkan informasi waktu lokal terkini dari setiap kota.
* **Peringatan Tanpa Irisan (*Zero-Overlap Warning*):** Memberikan notifikasi otomatis apabila kombinasi kota yang dipilih tidak memiliki jam kerja yang saling bersimpangan.

## Struktur Proyek
* `app.py` — Antarmuka pengguna (UI) utama berbasis Streamlit.
* `logic.py` — Logika inti pemrosesan zona waktu, katalog kota, dan perhitungan irisan jam kerja.
* `test_logic.py` & `test_app.py` — Pengujian otomatis (*unit & app testing*) menggunakan `pytest`.
* `SPEC.md` — Dokumen spesifikasi kebutuhan dan desain sistem.
* `requirements.txt` — Daftar dependensi *library* Python yang dibutuhkan.

## Cara Menjalankan di Komputer Lokal

1. **Clone repository ini:**
   ```bash
   git clone [https://github.com/Surya-MSMP/borderless-meeting-planner.git](https://github.com/Surya-MSMP/borderless-meeting-planner.git)
   cd borderless-meeting-planner