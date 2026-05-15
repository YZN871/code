from flask import Flask, render_template, request, jsonify, send_file
import os
port = int(os.environ.get("PORT", 5000))
import os
import uuid
import threading
from downloader import download_video
from config import DOWNLOAD_FOLDER

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
progress_store = {}

def progress_hook(d, task_id):
    if not isinstance(d, dict):
        return
    if d.get('status') == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
        downloaded = d.get('downloaded_bytes', 0)
        percent = (downloaded / total * 100) if total > 0 else 0
        speed = d.get('speed', 0)
        progress_store[task_id] = {'percent': percent, 'speed': speed, 'status': 'downloading'}
    elif d.get('status') == 'finished':
        progress_store[task_id]['status'] = 'complete'
    elif d.get('status') == 'error':
        progress_store[task_id]['status'] = 'error'
        progress_store[task_id]['error'] = d.get('error', 'Unknown error')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/social')
def social():
    return render_template('social.html')

@app.route('/download-page')
def download_page():
    return render_template('download.html')

@app.route('/api/download', methods=['POST'])
def api_download():
    data = request.json
    url = data.get('url')
    quality = data.get('quality', 'medium')
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    task_id = str(uuid.uuid4())
    progress_store[task_id] = {'percent': 0, 'status': 'queued'}
    def run():
        try:
            filepath, title = download_video(url, quality, lambda d: progress_hook(d, task_id))
            progress_store[task_id]['filepath'] = filepath
            progress_store[task_id]['title'] = title
            progress_store[task_id]['status'] = 'complete'
            progress_store[task_id]['percent'] = 100
        except Exception as e:
            progress_store[task_id]['status'] = 'error'
            progress_store[task_id]['error'] = str(e)
    threading.Thread(target=run).start()
    return jsonify({'task_id': task_id})

@app.route('/api/progress/<task_id>')
def get_progress(task_id):
    data = progress_store.get(task_id, {'status': 'not_found'})
    safe_data = {k: v for k, v in data.items() if k not in ['filepath']}
    return jsonify(safe_data)

@app.route('/api/download/file/<task_id>')
def get_file(task_id):
    task = progress_store.get(task_id)
    if not task or task.get('status') != 'complete':
        return jsonify({'error': 'File not ready'}), 404
    filepath = task.get('filepath')
    if not filepath or not os.path.exists(filepath):
        return jsonify({'error': 'File missing'}), 404
    return send_file(filepath, as_attachment=True)

if __name__ == '__main__':
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
    app.run(host="0.0.0.0", port=port, debug=False)
