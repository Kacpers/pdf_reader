import requests
import os
import json
from pathlib import Path

def test_ocr_service():
    base_url = "http://localhost:8080"
    data_dir = Path("data")
    
    test_files = [
        "test_obraz.pdf"
    ]
    
    print("Testing OCR Service")
    print("=" * 50)
    
    for filename in test_files:
        file_path = data_dir / filename
        
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            continue
            
        print(f"\n📄 Testing: {filename}")
        print("-" * 30)
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': (filename, f, 'application/pdf')}
                response = requests.post(f"{base_url}/ocr", files=files, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"✅ Status: {response.status_code}")
                print(f"📊 Pages: {result['pages']}")
                print(f"🔍 OCR Used: {result['ocr_used']}")
                print(f"📝 Text Length: {len(result['text'])} characters")
                
                if result['text']:
                    preview = result['text'][:200].replace('\n', ' ')
                    print(f"📖 Text Preview: {preview}...")
                else:
                    print("⚠️  No text extracted")
                    
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error: Make sure the OCR service is running on localhost:8080")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Testing health endpoint...")
    
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check: OK")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")

if __name__ == "__main__":
    test_ocr_service()
