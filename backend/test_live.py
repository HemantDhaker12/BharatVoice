import json
import httpx
import sys
import time

BASE_URL = "http://127.0.0.1:8088"

def test_endpoints():
    print("====================================================")
    print("      BHARATVOICE LIVE API INTEGRATION TESTER       ")
    print("====================================================\n")
    
    # Wait briefly for server to be fully responsive
    time.sleep(1)
    
    try:
        # 1. Health check
        print("[1/3] Testing GET / health check...")
        response = httpx.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        print("-" * 50)
        
        # 2. Test Classification
        print("\n[2/3] Testing POST /classify...")
        classify_payload = {
            "complaint_text": "અમારા ગામમાં છેલ્લા બે દિવસથી પીવાના પાણીનું ટીપું પણ આવ્યું નથી. ગરમીના દિવસોમાં મુશ્કેલી પડે છે."
        }
        print("Payload:")
        print(json.dumps(classify_payload, indent=2, ensure_ascii=False))
        
        response = httpx.post(f"{BASE_URL}/classify", json=classify_payload, timeout=20.0)
        print(f"Status: {response.status_code}")
        print("Response:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        print("-" * 50)
        
        # 3. Test Process Pipeline
        print("\n[3/3] Testing POST /process (Unified Pipeline)...")
        process_payload = {
            "complaint_text": "મારી પાસે રાશન કાર્ડ છે પણ કંટ્રોલવાળો મને અનાજ આપવાની ના પાડે છે. કહે છે કે તમારો અંગૂઠો મેચ થતો નથી.",
            "language": "gu",
            "citizen": {
                "name": "કિશોરભાઈ મકવાણા",
                "phone": "9879876543",
                "address": "૧૨, રામદેવ નગર, તાલુકો બાબરા, અમરેલી, ગુજરાત - ૩૬૫૪૨૧"
            }
        }
        print("Payload:")
        print(json.dumps(process_payload, indent=2, ensure_ascii=False))
        
        response = httpx.post(f"{BASE_URL}/process", json=process_payload, timeout=30.0)
        print(f"Status: {response.status_code}")
        print("Response:")
        
        if response.status_code == 200:
            res_data = response.json()
            # Print metadata
            meta = {k: res_data[k] for k in [
                "category", "priority", "summary", "department", "portal", 
                "documents", "subject", "submission_steps", 
                "estimated_resolution_time", "tracking_available"
            ]}
            print(json.dumps(meta, indent=2, ensure_ascii=False))
            
            print("\nGenerated English Letter:")
            print("=" * 40)
            print(res_data["english_letter"])
            print("=" * 40)
            
            print("\nTranslated Gujarati Letter:")
            print("=" * 40)
            print(res_data["translated_letter"])
            print("=" * 40)
        else:
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        print("-" * 50)
        
        # 4. Test Process Audio (Single-Call Pipeline)
        print("\n[4/4] Testing POST /process-audio (Single-Call Audio Pipeline)...")
        # Generate a valid 1-second standard silent mono PCM WAV file in memory (8000Hz, 8-bit)
        header = b'RIFF\x64\x1f\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88\x58\x01\x00\x02\x00\x10\x00data\x40\x1f\x00\x00'
        wav_header = header + (b'\x80' * 8000)
        
        files = {
            "file": ("test_empty.wav", wav_header, "audio/wav")
        }
        print("Uploading mock WAV recording to /process-audio...")
        response = httpx.post(f"{BASE_URL}/process-audio", files=files, timeout=40.0)
        print(f"Status: {response.status_code}")
        print("Response:")
        
        if response.status_code == 200:
            res_data = response.json()
            meta = {k: res_data[k] for k in [
                "transcript", "language", "category", "priority", "summary", 
                "department", "portal", "documents", "subject", "submission_steps", 
                "estimated_resolution_time", "tracking_available"
            ]}
            print(json.dumps(meta, indent=2, ensure_ascii=False))
            print("\nGenerated English Letter:")
            print("=" * 40)
            print(res_data["english_letter"])
            print("=" * 40)
            print("\nTranslated Regional Letter:")
            print("=" * 40)
            print(res_data["translated_letter"])
            print("=" * 40)
        else:
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))

        print("\n====================================================")
        print("                TEST EXECUTION ENDED                ")
        print("====================================================")
        
    except httpx.ConnectError:
        print(f"\n[ERROR] Could not connect to the FastAPI server at {BASE_URL}. Please ensure uvicorn is running successfully.", file=sys.stderr)
    except Exception as e:
        print(f"\n[ERROR] An unexpected error occurred: {str(e)}", file=sys.stderr)

if __name__ == "__main__":
    # Ensure Windows console encoding supports regional scripts
    if sys.stdout.encoding != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except AttributeError:
            pass
    test_endpoints()

