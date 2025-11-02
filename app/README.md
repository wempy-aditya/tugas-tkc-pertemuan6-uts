# 🚀 Batik Image Retrieval System - Flask Deployment

Aplikasi web untuk sistem Image Retrieval berbasis Deep Learning menggunakan dataset Batik Nitik 960.

## 📋 Fitur

- ✅ Upload gambar query melalui web interface
- ✅ Pencarian gambar serupa menggunakan CNN + HNSW
- ✅ Visualisasi hasil retrieval (Top-K images)
- ✅ REST API untuk integrasi dengan sistem lain
- ✅ Responsive design (mobile-friendly)
- ✅ Real-time processing dengan progress indicator

## 🏗️ Arsitektur Sistem

```
Query Image → Feature Extraction (CNN) → Embedding (512-D) → HNSW Search → Top-K Results
```

**Model:** MobileNetV2 (pre-trained ImageNet)  
**Index:** HNSW (Hierarchical Navigable Small World)  
**Embedding:** 512 dimensions, L2-normalized

## 📂 Struktur Direktori

```
app/
├── app.py                      # Flask application utama
├── requirements.txt            # Python dependencies
├── static/
│   ├── uploads/               # Folder untuk query images
│   └── css/
│       └── style.css          # Styling
├── templates/
│   └── index.html             # Web interface
├── models/                     # (Copy dari outputs/models)
│   └── mobilenetv2_feature_extractor.h5
├── index/                      # (Copy dari outputs/indices)
│   └── hnsw_index.bin
└── data/                       # (Copy dari outputs)
    └── train_meta.csv
```

## 🔧 Setup & Installation

### 1️⃣ Prerequisites

- Python 3.8 atau lebih baru
- pip (Python package manager)
- Model dan index dari tahap 1 (notebook)

### 2️⃣ Install Dependencies

```bash
cd app
pip install -r requirements.txt
```

### 3️⃣ Copy Artifacts dari Notebook

Sebelum menjalankan aplikasi, copy file-file berikut dari output notebook:

```bash
# Copy model
copy ..\outputs\models\mobilenetv2_feature_extractor.h5 models\

# Copy HNSW index
copy ..\outputs\indices\hnsw_index.bin index\

# Copy metadata
copy ..\outputs\train_meta.csv data\
```

**Atau secara manual:**

1. Copy `outputs/models/mobilenetv2_feature_extractor.h5` → `app/models/`
2. Copy `outputs/indices/hnsw_index.bin` → `app/index/`
3. Copy `outputs/train_meta.csv` → `app/data/`

### 4️⃣ Konfigurasi Path

Edit file `app.py` pada bagian **CONFIGURATION** (baris 22-25):

```python
MODEL_PATH = 'models/mobilenetv2_feature_extractor.h5'
INDEX_PATH = 'index/hnsw_index.bin'
METADATA_PATH = 'data/train_meta.csv'
```

Pastikan path tersebut sesuai dengan lokasi file Anda!

## 🚀 Running the Application

### Menjalankan Server

```bash
python app.py
```

Server akan berjalan di: **http://localhost:5000**

Output yang diharapkan:

```
============================================================
🚀 BATIK IMAGE RETRIEVAL SYSTEM
============================================================
🔄 Loading models and index...
  Loading model from: models/mobilenetv2_feature_extractor.h5
  ✅ Model loaded successfully!
  Loading HNSW index from: index/hnsw_index.bin
  ✅ Index loaded successfully! (672 embeddings)
  Loading metadata from: data/train_meta.csv
  ✅ Metadata loaded successfully! (672 entries)
✅ All models loaded successfully!

============================================================
🌐 Starting Flask server...
📍 Server will run at: http://localhost:5000
============================================================
```

### Mengakses Aplikasi

Buka browser dan navigasi ke: **http://localhost:5000**

## 📡 API Endpoints

### 1. GET `/`

Halaman utama dengan form upload

### 2. POST `/search`

Upload gambar dan retrieve similar images

**Request:**

- Method: `POST`
- Content-Type: `multipart/form-data`
- Body:
  - `query_image`: File (image)
  - `top_k`: Integer (optional, default: 10)

**Response:**

```json
{
  "success": true,
  "query_image": "/static/uploads/query_20251102_143022_batik.jpg",
  "processing_time": 0.234,
  "num_results": 10,
  "results": [
    {
      "rank": 1,
      "file_path": "D:/path/to/image.jpg",
      "filename": "10 Sekar Ketongkeng 2.jpg",
      "label": "10 Sekar Ketongkeng",
      "distance": 0.042,
      "similarity": 0.958
    },
    ...
  ]
}
```

### 3. GET `/health`

Health check endpoint

**Response:**

```json
{
  "status": "ok",
  "timestamp": "2025-11-02T14:30:22.123456",
  "model_loaded": true,
  "index_loaded": true,
  "metadata_loaded": true,
  "num_indexed_images": 672,
  "num_metadata_entries": 672
}
```

## 💡 Cara Menggunakan

1. **Buka aplikasi** di browser (http://localhost:5000)
2. **Upload gambar batik** dengan cara:
   - Klik area upload, atau
   - Drag & drop gambar
3. **Atur Top-K** (jumlah hasil yang ingin ditampilkan)
4. **Klik tombol "Cari Gambar Serupa"**
5. **Lihat hasil** - sistem akan menampilkan:
   - Query image Anda
   - Top-K gambar paling mirip
   - Similarity score dan distance untuk setiap hasil

## 🎨 Screenshots

### Halaman Upload

![Upload Page](screenshots/upload.png)

### Hasil Retrieval

![Results](screenshots/results.png)

## ⚙️ Konfigurasi

### Mengubah Model

Edit `app.py`:

```python
MODEL_NAME = 'resnet50'  # or 'mobilenetv2'
```

### Mengubah Parameter Retrieval

```python
TOP_K = 20  # Default number of results
IMG_SIZE = (224, 224)  # Image size
EMBEDDING_DIM = 512  # Embedding dimension
```

### Mengubah Upload Limit

```python
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
```

## 🐛 Troubleshooting

### Error: Model file not found

**Solusi:** Pastikan path model benar dan file exists:

```python
MODEL_PATH = 'models/mobilenetv2_feature_extractor.h5'
```

### Error: HNSW index dimension mismatch

**Solusi:** Pastikan `EMBEDDING_DIM` sama dengan dimensi saat training (512)

### Error: Port already in use

**Solusi:** Ganti port di `app.py`:

```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

### Gambar tidak muncul di hasil

**Solusi:** Path gambar di `train_meta.csv` harus valid. Edit path jika diperlukan.

## 📊 Performance

- **Waktu ekstraksi embedding:** ~0.05-0.15s per gambar
- **Waktu pencarian HNSW:** ~0.001-0.01s untuk Top-10
- **Total waktu respon:** ~0.2-0.3s per query

## 🔒 Security Notes

⚠️ **Development Mode Only!**

Aplikasi ini untuk development/testing. Untuk production:

1. Ubah `debug=False` di `app.run()`
2. Gunakan production server (Gunicorn, uWSGI)
3. Tambahkan authentication
4. Implementasi rate limiting
5. Validasi input lebih ketat
6. Setup HTTPS

## 🚀 Deployment to Production

### Using Gunicorn (Linux/Mac)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Waitress (Windows)

```bash
pip install waitress
waitress-serve --port=5000 app:app
```

## 📝 Notes

- Upload folder otomatis dibersihkan secara periodik (implementasi opsional)
- Semua gambar query disimpan dengan timestamp untuk uniqueness
- Sistem menggunakan cosine distance untuk similarity search
- L2-normalized embeddings memastikan similarity search yang akurat

## 🎯 Future Improvements

- [ ] Batch upload & processing
- [ ] User authentication
- [ ] Query history
- [ ] Advanced filtering (by label, date, etc.)
- [ ] Export results to PDF/CSV
- [ ] API rate limiting
- [ ] Caching mechanism
- [ ] Docker containerization

## 📄 License

Educational project for Batik Image Retrieval System.

## 👥 Contributors

- Developed for Image Retrieval Course Project

## 📞 Support

Jika ada pertanyaan atau masalah, silakan buat issue atau hubungi developer.

---

**Happy Retrieving! 🎉**
