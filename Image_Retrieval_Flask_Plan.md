# 🚀 Mini Project (Tahap 2): Deployment of Deep Learning-based Image Retrieval System

## 🎯 Tujuan Tahap Ini

Tahap kedua berfokus pada **deployment** dari sistem _Image Retrieval berbasis Deep Learning_ yang telah dibuat pada tahap sebelumnya.

Tujuan utama adalah mengubah model dan index retrieval yang sudah dilatih menjadi **layanan berbasis web/API** menggunakan **Flask**.
Sistem ini harus dapat menerima gambar sebagai input (query), memprosesnya melalui model, mencari kemiripan di index, dan menampilkan hasil retrieval kepada pengguna.

---

## ⚙️ Input dari Tahap Sebelumnya

Gunakan artefak yang sudah dihasilkan dari notebook tahap 1:

- `mobilenetv2_feature_extractor.h5` (atau model CNN lain)
- `hnsw_index.bin` (index retrieval)
- `train_meta.csv` / `test_meta.csv` (metadata file path dan label)
- `embeddings.npy` (jika dibutuhkan untuk cache atau evaluasi ulang)
- Struktur dataset (folder gambar tetap sama)

---

## 🧩 Tujuan Deployment

1. Membuat **Flask API** untuk image retrieval:

   - Endpoint `/search` → menerima _query image_ dan mengembalikan Top-k gambar mirip.
   - Endpoint `/health` → untuk memastikan API aktif.

2. Menyediakan **antarmuka web sederhana** (HTML/CSS minimal):

   - Form upload gambar.
   - Menampilkan hasil pencarian berupa grid Top-k gambar mirip.

3. Memastikan server dapat berjalan secara lokal (`localhost:5000`)
   (belum perlu dipasang di server publik atau container).

---

## 🏗️ Arsitektur Sistem

```
[Client Upload Image]
        ↓
     Flask API
        ↓
 [Feature Extractor Model (.h5)]
        ↓
 [Embedding Vector (512-D)]
        ↓
 [HNSW Index Search (hnswlib)]
        ↓
 [Top-k Retrieved Images + Scores]
        ↓
   JSON / HTML Response
```

---

## 🧱 Struktur Direktori (disarankan)

```
app/
├─ app.py                 # Flask API utama
├─ static/
│  ├─ uploads/            # Folder sementara untuk query upload
│  ├─ results/            # Opsional: hasil sementara
├─ templates/
│  ├─ index.html          # Halaman utama (upload + hasil)
├─ models/
│  ├─ mobilenetv2_feature_extractor.h5
├─ index/
│  ├─ hnsw_index.bin
├─ data/
│  ├─ meta.csv
│  ├─ images/
└─ requirements.txt
```

---

## 💻 Implementasi yang Harus Dibuat

### 1️⃣ Load Model & Index

- Load CNN feature extractor (`.h5`) menggunakan TensorFlow/Keras.
- Load index HNSW (`hnswlib`) dan metadata CSV.
- Pastikan model dan index hanya dimuat **sekali di awal server**, bukan setiap request.

---

### 2️⃣ Flask API Endpoints

**`/` (GET)**
Tampilkan halaman utama (form upload query image).

**`/search` (POST)**

- Terima file gambar (`multipart/form-data`).
- Simpan sementara di `static/uploads/`.
- Proses:

  1. Load & preprocess gambar (resize, normalisasi ImageNet).
  2. Ekstraksi fitur menggunakan model CNN.
  3. Lakukan pencarian Top-k pada index (`index.knn_query()`).
  4. Ambil path file hasil dari metadata CSV.

- Kembalikan hasil:

  - **JSON response** → daftar filename & similarity score.
  - atau **HTML page** → menampilkan hasil gambar.

**`/health` (GET)**
Kembalikan status server (mis. `{"status": "ok"}`).

---

### 3️⃣ Logika Pencarian

```python
def search_similar_images(query_embedding, index, meta_df, top_k=10):
    labels, distances = index.knn_query(query_embedding, k=top_k)
    results = []
    for i, idx in enumerate(labels[0]):
        file_path = meta_df.iloc[idx]['filepath']
        results.append({
            'rank': i+1,
            'file': file_path,
            'distance': float(distances[0][i])
        })
    return results
```

---

### 4️⃣ Template Frontend (HTML)

Gunakan template sederhana `templates/index.html`:

- Form upload gambar.
- Setelah upload, tampilkan hasil (query image + Top-k results dalam grid).
- Boleh menggunakan `Bootstrap` atau CSS sederhana.

Contoh tampilan:

```
[ Upload Query Image ]
→ [ Hasil Top 10 Gambar Mirip ] (grid 5x2)
```

---

### 5️⃣ Output & Response Format

**Contoh JSON Response**

```json
{
  "query": "uploads/query_001.jpg",
  "results": [
    {
      "rank": 1,
      "file": "data/images/10 Sekar Ketongkeng 2.jpg",
      "distance": 0.042
    },
    {
      "rank": 2,
      "file": "data/images/10 Sekar Ketongkeng 4_rotate_90.jpg",
      "distance": 0.056
    }
  ]
}
```

**Contoh HTML Result View**

```
Query Image:
[ 10 Sekar Ketongkeng 1.jpg ]

Top 10 Similar Images:
[ IMG1 ] [ IMG2 ] [ IMG3 ] ...
```

---

## ⚖️ Evaluasi Deployment

Lakukan uji coba dan dokumentasikan:

- Waktu rata-rata respon untuk satu query.
- Akurasi visual (apakah hasil mirip secara semantik).
- Ketahanan server (uji beberapa request berturut-turut).

---

## 💡 Ruang Kreativitas untuk AI Agent

Agent bebas berkreasi dalam hal:

- Desain antarmuka web (minimalis atau elegan).
- Format response (JSON, HTML, atau kombinasi).
- Penambahan caching query agar lebih cepat.
- Menambahkan progress/loading bar (opsional).
- Mengoptimalkan ukuran model (quantization, pruning opsional).

Namun dibatasi oleh:

- Framework backend: **Flask (Python)**
- Model tetap: CNN feature extractor hasil tahap 1
- Pencarian tetap: **hnswlib**
- Tidak boleh memanggil API eksternal (harus offline)

---

## ✅ Deliverables Tahap Ini

1. File `app.py` berfungsi penuh (bisa dijalankan `python app.py`)
2. Folder `templates/` & `static/` dengan layout sederhana
3. File pendukung (`requirements.txt`)
4. Screenshot hasil retrieval di browser
5. Dokumentasi ringkas di `README.md`

---

## 📌 Catatan Akhir

> Tujuan tahap ini adalah menjadikan sistem _image retrieval_ siap digunakan pengguna umum — sederhana, cepat, dan dapat diakses melalui web browser.
> Fokuskan pada **stabilitas server**, **kecepatan respon**, dan **kemudahan penggunaan**.
