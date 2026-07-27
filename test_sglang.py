import requests
import json

def test_sglang_connection():
    # SGLang API 配置
    url = "http://192.168.3.107:8001/v1/chat/completions"
    
    # 構造請求數據
    data = {
        "model": "default",
        "messages": [
            {"role": "user", "content": "Hello, how are you?"}
        ],
        "temperature": 0.7,
        "max_tokens": 100
    }
    
    # 設置請求頭
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        print("Testing SGLang API connection...")
        print(f"Request URL: {url}")
        print(f"Request data: {json.dumps(data, indent=2, ensure_ascii=False)}")
        
        # 發送請求
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        print(f"\nResponse status code: {response.status_code}")
        print(f"Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nSuccessfully received response:\n{json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"\nError response:\n{response.text}")
            return False
            
    except requests.exceptions.ConnectionError as e:
        print(f"\nConnection error: Cannot connect to SGLang service\nDetails: {str(e)}")
        return False
    except requests.exceptions.Timeout as e:
        print(f"\nTimeout error: Request timed out\nDetails: {str(e)}")
        return False
    except Exception as e:
        print(f"\nOther error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_sglang_connection()
    if success:
        print("\n\nSGLang API connection test successful!")
    else:
        print("\n\nSGLang API connection test failed. Please check the following:")
        print("1. Is SGLang service running?")
        print("2. Is the IP address and port correct?")
        print("3. Are firewall settings allowing connections?")
        print("4. Is network connectivity working properly?")
