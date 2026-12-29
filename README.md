# Smart Meeting Analyzer

Aplikasi berbasis web untuk menganalisis rekaman rapat menggunakan teknologi Speech-to-Text, Text Preprocessing, Topic Modeling, dan Text Summarization.

## Fitur
- Menampilkan hasil transkripsi rapat.
- Menampilkan ringkasan rapat.
- Analisis topik pembahasan menggunakan LDA.
- Pencarian arsip rapat berdasarkan kata kunci.
- Dashboard visualisasi topik rapat.
- Penyimpanan hasil analisis menggunakan MongoDB.

## Teknologi
- Python
- OpenAI Whisper
- Flask
- MongoDB Atlas
- Scikit-learn
- HTML, CSS, JavaScript
- Chart.js

## Instalasi

1. Clone repository.
2. Install library:

   pip install -r requirements.txt

3. Buat file .env berdasarkan .env.example.
4. Masukkan MongoDB connection string ke file .env.
5. Jalankan aplikasi:

   python app.py

6. Buka browser pada:

   http://localhost:5001

## Struktur Proyek

- app.py: aplikasi Flask dan dashboard.
- Smart_Meeting_Analyzer.ipynb: proses pengolahan data dan machine learning.
- requirements.txt: daftar library.
- .env.example: contoh konfigurasi MongoDB.
