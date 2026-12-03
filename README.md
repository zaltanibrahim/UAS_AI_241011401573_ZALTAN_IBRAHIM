# Sistem Pakar Diagnosis Gangguan Laptop dan Koneksi Jaringan

Prototipe aplikasi **Sistem Pakar** berbasis **Python** dan **Streamlit** yang menerapkan metode **Forward Chaining** dan **Certainty Factor (CF)** untuk membantu mendiagnosis gangguan umum pada perangkat keras laptop serta konektivitas jaringan. Proyek ini disusun sebagai Ujian Akhir Semester (UAS) berbasis proyek pada mata kuliah **Kecerdasan Buatan**, Fakultas Ilmu Komputer, Universitas Pamulang.

---

## Identitas Mahasiswa

| Komponen | Keterangan |
| :--- | :--- |
| **Nama Lengkap** | Zaltan Ibrahim |
| **NIM** | 241011401573 |
| **Kelas** | 05TPLP013 |
| **Program Studi** | Teknik Informatika |
| **Mata Kuliah** | Kecerdasan Buatan |
| **Dosen Pengampu** | Hardiansyah, S.Kom., M.M., M.Kom. |

---

## Fitur Utama Aplikasi

1. **Beranda & Petunjuk Penggunaan:** Menampilkan panduan langkah konsultasi serta batasan prototipe akademik secara jelas.
2. **Form Konsultasi Gejala Berbobot:** Pengguna dapat memilih kombinasi dari **12 gejala (`G01`–`G12`)** beserta tingkat keyakinan pengguna (*CF User* skala `0.2` hingga `1.0`).
3. **Validasi Masukan & Reset Skenario:** Mencegah pemrosesan konsultasi apabila belum ada gejala yang dipilih, serta menyediakan tombol **Reset / Skenario Baru** untuk pengujian mandiri.
4. **Mesin Inferensi Forward Chaining + CF:** Mengevaluasi **12 aturan produksi (`R01`–`R12`)**, menghitung bobot premis dan aturan, serta menggabungkan nilai keyakinan pada **6 kesimpulan diagnosis (`K01`–`K06`)**.
5. **Transparansi Penalaran (Trace Log):** Menampilkan peringkat hasil diagnosis, rekomendasi penanganan, daftar aturan aktif, serta langkah perhitungan *Certainty Factor* secara rinci.

---

## Metodologi Kecerdasan Buatan

* **Forward Chaining (Penalaran Maju):** Mesin inferensi menelusuri fakta/gejala yang dipilih pengguna pada *working memory* dan mencocokkannya dengan premis (`IF`) pada basis pengetahuan untuk menurunkan kesimpulan (`THEN`) hingga tidak ada lagi aturan baru yang dapat dipicu.
* **Certainty Factor (CF):** Menangani tingkat ketidakpastian gejala dari pengguna maupun bobot keyakinan pakar ($CF_{pakar}$):
  * **Premis majemuk (`AND`):**
    $$CF_{aturan} = \min(CF_{user\_1}, CF_{user\_2}, \dots, CF_{user\_n}) \times CF_{pakar}$$
  * **Kombinasi dua aturan positif untuk kesimpulan yang sama:**
    $$CF_{gabungan}(CF_1, CF_2) = CF_1 + CF_2 \times (1 - CF_1)$$

---

## Struktur Direktori Proyek

```text
uas-ai-sistem-pakar/
├── app.py                  # Antarmuka web interaktif berbasis Streamlit
├── ai_engine.py            # Modul inti mesin inferensi Forward Chaining + CF
├── requirements.txt        # Daftar pustaka yang dibutuhkan
├── README.md               # Dokumentasi proyek dan panduan penggunaan
├── data/
│   └── knowledge_base.json # Basis pengetahuan (12 gejala, 12 aturan, 6 kesimpulan)
└── tests/
    └── run_scenarios.py    # Skrip pengujian otomatis 6 skenario uji