import os
import json
import time
from datetime import datetime
from werkzeug.utils import secure_filename
import numpy as np
import pandas as pd
from flask import Flask, request, render_template, jsonify, url_for, send_from_directory
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.utils import register_keras_serializable
from tensorflow.keras.applications import MobileNetV2, ResNet50
from tensorflow.keras.preprocessing.image import load_img, img_to_array
import hnswlib

# ==================== CONFIGURATION ====================
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg'}

# Path configurations - UPDATED to use SavedModel format
MODEL_PATH = './models/resnet50_feature_extractor.keras' 
INDEX_PATH = './index/hnsw_index.bin'
METADATA_PATH = './data/train_meta.csv'
DATASET_BASE_PATH = './data/datasets'

# Model parameters
IMG_SIZE = (224, 224)
EMBEDDING_DIM = 512
TOP_K = 10
MODEL_NAME = 'resnet50'

# ==================== GLOBAL VARIABLES ====================
feature_extractor = None
hnsw_index = None
metadata_df = None

# ========== REGISTER CUSTOM LAYER ==========
@register_keras_serializable(package='Custom')
class L2Normalization(layers.Layer):
    """Custom layer untuk L2 normalization"""
    
    def __init__(self, **kwargs):
        super(L2Normalization, self).__init__(**kwargs)
    
    def call(self, inputs):
        return tf.nn.l2_normalize(inputs, axis=1)
    
    def get_config(self):
        return super(L2Normalization, self).get_config()

# ==================== MODEL BUILDING ====================

# def build_feature_extractor_from_scratch(model_name='resnet50', embedding_dim=512):
#     """
#     Rebuild feature extractor as fallback
#     """
#     print(f"  🔨 Building {model_name.upper()} from scratch...")
    
#     if model_name == 'mobilenetv2':
#         base_model = MobileNetV2(
#             input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3),
#             include_top=False,
#             weights='imagenet'
#         )
#     elif model_name == 'resnet50':
#         base_model = ResNet50(
#             input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3),
#             include_top=False,
#             weights='imagenet'
#         )
    
#     base_model.trainable = False
    
#     inputs = tf.keras.Input(shape=(IMG_SIZE[0], IMG_SIZE[1], 3))
#     x = base_model(inputs, training=False)
#     x = layers.GlobalAveragePooling2D()(x)
#     x = layers.Dense(embedding_dim, activation=None, name='projection')(x)
#     outputs = layers.Lambda(lambda t: tf.nn.l2_normalize(t, axis=1), name='l2_normalize')(x)
    
#     model = tf.keras.Model(inputs=inputs, outputs=outputs, name=f'{model_name}_feature_extractor')
#     return model

# ==================== HELPER FUNCTIONS ====================

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def preprocess_image(image_path):
    try:
        img = load_img(image_path, target_size=IMG_SIZE)
        img_array = img_to_array(img)
        
        if MODEL_NAME == 'mobilenetv2':
            img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
        elif MODEL_NAME == 'resnet50':
            img_array = tf.keras.applications.resnet50.preprocess_input(img_array)
        
        img_array = np.expand_dims(img_array, axis=0)
        return img_array
    except Exception as e:
        print(f"Error preprocessing image: {str(e)}")
        return None

def extract_embedding(image_path):
    try:
        img_array = preprocess_image(image_path)
        if img_array is None:
            return None
        
        embedding = feature_extractor.predict(img_array, verbose=0)
        return embedding[0]
    except Exception as e:
        print(f"Error extracting embedding: {str(e)}")
        return None

def search_similar_images(query_embedding, k=TOP_K):
    try:
        labels, distances = hnsw_index.knn_query(query_embedding.reshape(1, -1), k=k)
        
        results = []
        for i, (idx, dist) in enumerate(zip(labels[0], distances[0])):
            if idx < len(metadata_df):
                img_info = metadata_df.iloc[idx]
                filename = img_info['filename']
                image_url = url_for('serve_dataset_image', filename=filename)
                
                results.append({
                    'rank': i + 1,
                    'file_path': image_url,
                    'filename': filename,
                    'label': img_info['label'],
                    'distance': float(dist),
                    'similarity': float(1 - dist)
                })
        
        return results
    except Exception as e:
        print(f"Error searching similar images: {str(e)}")
        return []

def fix_image_paths(metadata_df, base_path):
    def get_correct_path(row):
        filename = os.path.basename(row['file_path'])
        return os.path.join(base_path, filename)
    
    metadata_df['file_path'] = metadata_df.apply(get_correct_path, axis=1)
    return metadata_df

def load_models():
    global feature_extractor, hnsw_index, metadata_df
    
    try:
        print("🔄 Loading models and index...")
        
        # ========== LOAD MODEL ==========
        if not os.path.exists(MODEL_PATH):
            print(f"  ❌ Model not found: {MODEL_PATH}")
            return False
        
        print(f"  Loading model from: {MODEL_PATH}")
        
        # ✅ Load dengan custom_objects WAJIB
        feature_extractor = tf.keras.models.load_model(
            MODEL_PATH, 
            compile=False,
            custom_objects={'L2Normalization': L2Normalization}
        )
        
        print(f"  ✅ Model loaded successfully!")
        print(f"     Output shape: {feature_extractor.output_shape}")
        
        # ========== LOAD HNSW INDEX ==========
        if not os.path.exists(INDEX_PATH):
            print(f"  ❌ Index not found: {INDEX_PATH}")
            return False
            
        print(f"  Loading HNSW index from: {INDEX_PATH}")
        hnsw_index = hnswlib.Index(space='cosine', dim=EMBEDDING_DIM)
        hnsw_index.load_index(INDEX_PATH)
        print(f"  ✅ Index loaded! ({hnsw_index.get_current_count()} embeddings)")
        
        # ========== LOAD METADATA ==========
        if not os.path.exists(METADATA_PATH):
            print(f"  ❌ Metadata not found: {METADATA_PATH}")
            return False
            
        print(f"  Loading metadata from: {METADATA_PATH}")
        metadata_df = pd.read_csv(METADATA_PATH)
        
        # Add filename column
        metadata_df['filename'] = metadata_df['file_path'].apply(lambda x: os.path.basename(x))
        metadata_df = fix_image_paths(metadata_df, DATASET_BASE_PATH)
        
        # Verify paths
        test_file = metadata_df.iloc[0]['file_path']
        if os.path.exists(test_file):
            print(f"  ✅ Image paths verified!")
        else:
            print(f"  ⚠️  Warning: Sample file not found: {test_file}")
            print(f"     Expected at: {test_file}")
        
        print(f"  ✅ Metadata loaded! ({len(metadata_df)} entries)")
        
        print("✅ All models loaded successfully!\n")
        return True
        
    except Exception as e:
        print(f"❌ Error loading models: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

# ==================== ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dataset/<path:filename>')
def serve_dataset_image(filename):
    try:
        return send_from_directory(DATASET_BASE_PATH, filename)
    except Exception as e:
        print(f"❌ Error serving image {filename}: {str(e)}")
        return jsonify({'error': 'Image not found'}), 404

@app.route('/search', methods=['POST'])
def search():
    start_time = time.time()
    
    try:
        if 'query_image' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['query_image']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': 'Invalid file type'}), 400
        
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"query_{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        query_embedding = extract_embedding(filepath)
        if query_embedding is None:
            return jsonify({'success': False, 'error': 'Failed to process image'}), 500
        
        k = request.form.get('top_k', TOP_K, type=int)
        k = min(k, 50)
        results = search_similar_images(query_embedding, k=k)
        
        if not results:
            return jsonify({'success': False, 'error': 'No results found'}), 500
        
        processing_time = time.time() - start_time
        
        return jsonify({
            'success': True,
            'query_image': url_for('static', filename=f'uploads/{unique_filename}'),
            'processing_time': round(processing_time, 3),
            'num_results': len(results),
            'results': results
        })
    
    except Exception as e:
        print(f"Error in search endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    status = {
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': feature_extractor is not None,
        'index_loaded': hnsw_index is not None,
        'metadata_loaded': metadata_df is not None
    }
    
    if hnsw_index is not None:
        status['num_indexed_images'] = hnsw_index.get_current_count()
    if metadata_df is not None:
        status['num_metadata_entries'] = len(metadata_df)
    
    return jsonify(status)

# ==================== MAIN ====================

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    print("=" * 60)
    print("🚀 BATIK IMAGE RETRIEVAL SYSTEM - v3.0 (SavedModel)")
    print("=" * 60)
    
    if not load_models():
        print("❌ Failed to load models. Exiting...")
        exit(1)
    
    print("=" * 60)
    print("🌐 Starting Flask server...")
    print("📍 Server: http://localhost:5000")
    print("=" * 60)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=True)