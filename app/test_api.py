"""
Test script untuk Flask API
Test endpoints: /health dan /search
"""

import requests
import json
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:5000"
TEST_IMAGE_PATH = "test_image.jpg"  # Ganti dengan path gambar test Anda

def test_health():
    """Test health check endpoint"""
    print("=" * 60)
    print("Testing /health endpoint...")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        
        if response.status_code == 200:
            print("\n✅ Health check PASSED!")
        else:
            print("\n❌ Health check FAILED!")
        
        return response.status_code == 200
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False

def test_search(image_path, top_k=10):
    """Test search endpoint"""
    print("\n" + "=" * 60)
    print("Testing /search endpoint...")
    print("=" * 60)
    
    if not Path(image_path).exists():
        print(f"❌ Image file not found: {image_path}")
        print("Please provide a valid test image path!")
        return False
    
    try:
        # Prepare request
        files = {
            'query_image': open(image_path, 'rb')
        }
        data = {
            'top_k': top_k
        }
        
        print(f"Uploading image: {image_path}")
        print(f"Top-K: {top_k}")
        print("\nSending request...")
        
        response = requests.post(f"{BASE_URL}/search", files=files, data=data)
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                print(f"\n✅ Search PASSED!")
                print(f"\nResults:")
                print(f"  Processing time: {result['processing_time']}s")
                print(f"  Number of results: {result['num_results']}")
                print(f"  Query image: {result['query_image']}")
                
                print(f"\n  Top-{min(5, len(result['results']))} similar images:")
                for i, res in enumerate(result['results'][:5], 1):
                    print(f"    {i}. {res['label']}")
                    print(f"       Similarity: {res['similarity']:.3f}")
                    print(f"       Distance: {res['distance']:.3f}")
                
                return True
            else:
                print(f"\n❌ Search FAILED!")
                print(f"Error: {result.get('error', 'Unknown error')}")
                return False
        else:
            print(f"\n❌ Search FAILED!")
            print(f"Response: {response.text}")
            return False
            
    except FileNotFoundError:
        print(f"\n❌ Image file not found: {image_path}")
        return False
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False

def main():
    print("\n" + "=" * 60)
    print("     BATIK IMAGE RETRIEVAL SYSTEM - API TEST")
    print("=" * 60)
    print(f"\nBase URL: {BASE_URL}")
    print(f"Test Image: {TEST_IMAGE_PATH}")
    
    # Test 1: Health check
    health_ok = test_health()
    
    if not health_ok:
        print("\n⚠️  Server not ready or not running!")
        print("Please make sure the Flask app is running at", BASE_URL)
        return
    
    # Test 2: Search
    input("\nPress Enter to test /search endpoint...")
    search_ok = test_search(TEST_IMAGE_PATH, top_k=10)
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Health Check: {'✅ PASSED' if health_ok else '❌ FAILED'}")
    print(f"Search Test:  {'✅ PASSED' if search_ok else '❌ FAILED'}")
    print("=" * 60)

if __name__ == "__main__":
    main()
