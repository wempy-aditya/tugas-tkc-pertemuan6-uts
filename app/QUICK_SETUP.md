# 🚀 Quick Setup Guide - Flask Deployment

## ⚡ Setup dalam 5 Langkah

### 1️⃣ Copy Artifacts (PENTING!)

Jalankan script untuk copy model, index, dan metadata:

```bash
copy_artifacts.bat
```

Atau manual:

```bash
copy ..\outputs\models\mobilenetv2_feature_extractor.h5 models\
copy ..\outputs\indices\hnsw_index.bin index\
copy ..\outputs\train_meta.csv data\
```

### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ (Opsional) Edit Path di app.py

Jika artifacts ada di lokasi berbeda, edit `app.py` baris 22-25:

```python
MODEL_PATH = 'models/mobilenetv2_feature_extractor.h5'
INDEX_PATH = 'index/hnsw_index.bin'
METADATA_PATH = 'data/train_meta.csv'
```

### 4️⃣ Run Application

**Opsi A - Using run.bat (Recommended):**

```bash
run.bat
```

**Opsi B - Manual:**

```bash
python app.py
```

### 5️⃣ Buka Browser

Navigasi ke: **http://localhost:5000**

---

## ✅ Checklist Before Running

- [ ] Python 3.8+ terinstall
- [ ] Notebook tahap 1 sudah dijalankan dan menghasilkan artifacts
- [ ] Model file (.h5) ada di folder `models/`
- [ ] Index file (.bin) ada di folder `index/`
- [ ] Metadata file (.csv) ada di folder `data/`
- [ ] Dependencies terinstall (`pip install -r requirements.txt`)

---

## 🧪 Test Application

### Test dengan Web Interface

1. Buka http://localhost:5000
2. Upload gambar batik
3. Klik "Cari Gambar Serupa"
4. Lihat hasil retrieval

### Test dengan API Script

```bash
# Edit test_api.py untuk set path test image
python test_api.py
```

### Test Manual dengan curl

**Health Check:**

```bash
curl http://localhost:5000/health
```

**Search (PowerShell):**

```powershell
$uri = "http://localhost:5000/search"
$filePath = "path\to\your\test_image.jpg"
$formData = @{
    query_image = Get-Item -Path $filePath
    top_k = 10
}
Invoke-RestMethod -Uri $uri -Method Post -Form $formData
```

---

## 🐛 Common Issues

### Issue: "Model file not found"

**Solution:** Run `copy_artifacts.bat` atau copy manual dari `outputs/`

### Issue: "Port 5000 already in use"

**Solution:** Edit `app.py` dan ganti port:

```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

### Issue: "No module named 'tensorflow'"

**Solution:** Install dependencies:

```bash
pip install -r requirements.txt
```

### Issue: "Gambar tidak muncul di hasil"

**Solution:** Path di `train_meta.csv` harus valid. Cek dan edit jika perlu.

---

## 📁 Expected Directory Structure

```
app/
├── app.py                      ✅ Created
├── requirements.txt            ✅ Created
├── run.bat                     ✅ Created
├── copy_artifacts.bat          ✅ Created
├── test_api.py                 ✅ Created
├── README.md                   ✅ Created
├── static/
│   ├── uploads/               ✅ Created (empty)
│   └── css/
│       └── style.css          ✅ Created
├── templates/
│   └── index.html             ✅ Created
├── models/
│   └── mobilenetv2_feature_extractor.h5  ⚠️ NEED TO COPY
├── index/
│   └── hnsw_index.bin         ⚠️ NEED TO COPY
└── data/
    └── train_meta.csv         ⚠️ NEED TO COPY
```

---

## 📊 Performance Tips

- Pastikan model di-load **sekali** saat startup (sudah diimplementasi)
- Gunakan production server (Gunicorn/Waitress) untuk deployment
- Implementasi caching untuk query yang sering
- Batasi ukuran upload file (default: 16MB)

---

## 🎯 Next Steps

1. ✅ Setup aplikasi Flask
2. ✅ Test dengan sample images
3. 📸 Screenshot hasil untuk dokumentasi
4. 📊 Ukur performance (waktu respon)
5. 📝 Dokumentasi hasil di laporan

---

**Ready to Go! 🚀**
