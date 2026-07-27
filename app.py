from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
from datetime import datetime
import uuid
import requests

app = Flask(__name__)

# 配置文件上傳路徑
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 確保上傳目錄存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'images'), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'documents'), exist_ok=True)

# SGLang API 配置 (請根據實際部署情況修改)
SGLANG_API_URL = "http://192.168.3.107:8001/v1/chat/completions"

# 調用 SGLang API 函數 (chat completions 格式)
def call_sglang_api(question):
    try:
        # 構造請求頭
        headers = {
            'Content-Type': 'application/json'
        }
        
        # 構造請求數據 (chat completions 格式)
        data = {
            "model": "default",
            "messages": [
                {"role": "user", "content": question}
            ],
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        # 發送請求到 SGLang API
        response = requests.post(SGLANG_API_URL, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            # 根據 chat completions API 的實際響應格式調整
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content']
            else:
                return "API 返回了意外的格式"
        else:
            return f"API 調用失敗: {response.status_code} - {response.text}"
    except requests.exceptions.ConnectionError:
        return "錯誤: 無法連接到 SGLang 服務，請確保服務正在運行且地址正確。"
    except requests.exceptions.Timeout:
        return "錯誤: 請求超時，SGLang 服務響應過慢。"
    except Exception as e:
        return f"調用 SGLang API 時發生錯誤: {str(e)}"

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def analyze_file_with_sglang(file_path, file_type, original_name):
    try:
        # 根據文件類型構造不同的提示
        if file_type == 'image':
            prompt = f"這是一個名為 '{original_name}' 的圖片文件。請描述可能的圖片內容和分析其潛在含義:"
        else:
            # 對於文本文檔，讀取部分內容進行分析
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                # 只取前1000個字符以避免過長
                content_preview = content[:1000] + ("..." if len(content) > 1000 else "")
                prompt = f"請分析以下文檔 '{original_name}' 的內容:\n\n{content_preview}\n\n請提供詳細的分析結果:"
            except Exception as e:
                prompt = f"無法讀取文檔 '{original_name}' 的內容進行分析。請提供一般性的文檔分析建議:"
        
        # 調用 SGLang API 進行分析
        analysis_result = call_sglang_api(prompt)
        
        return analysis_result
    except Exception as e:
        return f"文件分析時發生錯誤: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/ask', methods=['POST'])
def ask_question():
    try:
        data = request.get_json()
        question = data.get('question', '')
        
        if not question:
            return jsonify({'error': '問題不能為空'}), 400
        
        # 調用 SGLANG API
        answer = call_sglang_api(question)
        
        # 保存問題和答案到文件（簡化的數據存儲）
        qa_data = {
            'id': str(uuid.uuid4()),
            'question': question,
            'answer': answer,
            'timestamp': datetime.now().isoformat()
        }
        
        # 將問題和答案保存到文件
        with open('qa_history.json', 'a', encoding='utf-8') as f:
            f.write(json.dumps(qa_data, ensure_ascii=False) + '\n')
        
        return jsonify({
            'success': True,
            'answer': answer,
            'question': question
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': '沒有選擇文件'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': '沒有選擇文件'}), 400
        
        if file and allowed_file(file.filename):
            # 根據文件類型決定保存路徑
            file_extension = file.filename.rsplit('.', 1)[1].lower()
            if file_extension in ['png', 'jpg', 'jpeg', 'gif']:
                subfolder = 'images'
                file_type = 'image'
            else:
                subfolder = 'documents'
                file_type = 'document'
            
            # 生成唯一文件名
            filename = str(uuid.uuid4()) + '.' + file_extension
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], subfolder, filename)
            file.save(file_path)
            
            # 使用 SGLang 分析文件
            analysis_result = analyze_file_with_sglang(file_path, file_type, file.filename)
            
            # 保存文件信息
            file_info = {
                'id': str(uuid.uuid4()),
                'original_name': file.filename,
                'saved_name': filename,
                'path': file_path,
                'type': subfolder,
                'analysis': analysis_result,
                'timestamp': datetime.now().isoformat()
            }
            
            with open('upload_history.json', 'a', encoding='utf-8') as f:
                f.write(json.dumps(file_info, ensure_ascii=False) + '\n')
            
            return jsonify({
                'success': True,
                'message': '文件上傳成功',
                'filename': filename,
                'analysis': analysis_result
            })
        else:
            return jsonify({'error': '不支持的文件類型'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/qa-history')
def get_qa_history():
    try:
        history = []
        if os.path.exists('qa_history.json'):
            with open('qa_history.json', 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        history.append(json.loads(line))
        
        # 按時間倒序排列
        history.sort(key=lambda x: x['timestamp'], reverse=True)
        return jsonify(history)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/upload-history')
def get_upload_history():
    try:
        history = []
        if os.path.exists('upload_history.json'):
            with open('upload_history.json', 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        history.append(json.loads(line))
        
        # 按時間倒序排列
        history.sort(key=lambda x: x['timestamp'], reverse=True)
        return jsonify(history)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5100)
