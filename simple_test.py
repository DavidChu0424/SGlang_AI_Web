import requests
import json

def test_connection():
    url = "http://192.168.3.107:8001/v1/chat/completions"
    
    data = {
        "model": "default",
        "messages": [
            {"role": "user", "content": "Hello"}
        ]
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        print("Testing connection to SGLang API...")
        response = requests.post(url, headers=headers, json=data, timeout=10)
        print(f"Status code: {response.status_code}")
        
        if response.status_code == 200:
            print("SUCCESS: Connected to SGLang API")
            print("Response:", response.json())
        else:
            print("ERROR: Received status code", response.status_code)
            print("Response text:", response.text)
            
    except Exception as e:
        print("ERROR:", str(e))

if __name__ == "__main__":
    test_connection()