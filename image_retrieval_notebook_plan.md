# 🧠 Mini Project (Tahap 1): Deep Learning-based Image Retrieval Notebook

## 🎯 Tujuan Tahap Ini
Fokus tahap pertama adalah membangun **notebook `.ipynb`** yang berisi seluruh proses utama sistem *Image Retrieval berbasis Deep Learning*, mulai dari **pemrosesan data hingga evaluasi performa retrieval**.

Tahap deployment (Flask/web app) akan dikerjakan secara terpisah di tahap selanjutnya.

---

## 📂 Dataset
**Dataset:** Batik Nitik 960 (semua file gambar dalam satu folder).  
Contoh nama file:
```
10 Sekar Ketongkeng 1.jpg
10 Sekar Ketongkeng 1_rotate_90.jpg
11 Brendhi 1.jpg
11 Brendhi 1_rotate_270.jpg
```

**Instruksi notebook:**
- Load semua gambar dari satu folder.
- Ekstrak label kelas dari nama file (contoh label: `10 Sekar Ketongkeng`).
- Split dataset menjadi train / validation / test secara **stratified** per kelas.
- Simpan metadata (file path, label) ke CSV untuk memudahkan proses berikutnya.

---

## 🧠 Model Deep Learning
Gunakan **CNN pre-trained ImageNet** sebagai feature extractor.

**Rekomendasi model:**
- MobileNetV2 (baseline ringan)
- ResNet50 (model pembanding yang lebih dalam)

**Kriteria arsitektur:**
- Gunakan output dari layer GlobalAveragePooling.
- Tambahkan Dense layer untuk menghasilkan embedding berdimensi 512.
- Gunakan **L2 normalization** pada embedding.
- Model tidak perlu fine-tuning penuh di tahap awal (hanya frozen atau fine-tune top block saja).

---

## 🔧 Pipeline dalam Notebook

### 1️⃣ Data Preparation
- Load semua gambar.
- Preprocessing (resize 224x224, normalisasi sesuai ImageNet).
- Split dataset (train/val/test) dan buat generator/dataset TensorFlow.

### 2️⃣ Feature Extraction
- Load model CNN pretrained (MobileNetV2 atau ResNet50).
- Hapus classifier head → ambil feature vector dari GlobalAveragePooling.
- Tambahkan Dense projection layer (512 units) + L2 normalization.
- Ekstraksi embedding dari seluruh gambar dataset (train/test).
- Simpan hasil embedding (`.npy`) dan metadata (`.csv`).

### 3️⃣ Build Retrieval Index
- Gunakan **hnswlib** untuk membuat index embedding.
- Parameter awal: `M=32`, `ef_construction=200`, `ef_search=50`.
- Simpan index ke file (`hnsw_index.bin`).

### 4️⃣ Query & Search
- Pilih satu atau beberapa gambar sebagai *query*.
- Hitung embedding query menggunakan model yang sama.
- Cari top-k citra paling mirip menggunakan index.
- Tampilkan hasil (top-10 gambar mirip) menggunakan `matplotlib`.

### 5️⃣ Evaluation
- Evaluasi sistem retrieval menggunakan metrik:
  - Precision@k (k = 1, 5, 10)
  - Recall@k
  - F1-score
  - mAP (Mean Average Precision)
- Plot **Precision-Recall Curve (APR)** sebagai visualisasi performa.

### 6️⃣ Save Artifacts
- Simpan model feature extractor (`.h5` / `.pth`).
- Simpan index file dan embeddings.
- Simpan hasil evaluasi (JSON/CSV) untuk keperluan laporan.

---

## ⚙️ Struktur File Notebook
```
notebooks/
├─ 01_data_preparation.ipynb
├─ 02_feature_extraction.ipynb
├─ 03_build_index.ipynb
├─ 04_evaluation.ipynb
```
Atau bisa digabung jadi satu notebook **`image_retrieval_baseline.ipynb`** untuk pipeline lengkap end-to-end.

---

## 🧱 File Output yang Diharapkan
- `train_embeddings.npy`, `test_embeddings.npy`
- `train_meta.csv`, `test_meta.csv`
- `hnsw_index.bin`
- `mobilenetv2_feature_extractor.h5`
- `evaluation_results.json`
- Visualisasi hasil retrieval (Top-10 mirip)

---

## 💡 Ruang Eksperimen untuk AI Agent
Agent bebas untuk berkreasi dalam hal berikut:
- Menentukan augmentasi data yang relevan.
- Memilih model CNN pre-trained yang paling efisien.
- Menambahkan fine-tuning ringan (learning rate kecil).
- Membuat evaluasi tambahan (mis. waktu pencarian rata-rata).
- Mendesain visualisasi hasil retrieval yang menarik.

**Namun dibatasi oleh:**
- Dataset tetap: *Batik Nitik 960*
- Model berbasis CNN (bukan Transformer atau GAN)
- Embedding 256–512 dimensi dengan L2 normalization
- Harus menggunakan metrik retrieval (Precision, mAP)

---

## ✅ Deliverables Tahap Ini
1. Notebook `.ipynb` lengkap (data → model → retrieval → evaluasi)
2. File hasil (embeddings, index, model, evaluasi)
3. Visualisasi hasil retrieval (Top-k citra mirip)

Tahap berikutnya (deployment via Flask / API) akan menggunakan hasil dari tahap ini.

