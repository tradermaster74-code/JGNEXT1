from flask import send_from_directory
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os

upload_bp = Blueprint('upload', __name__, url_prefix='/api')

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'csv', 'xlsx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@upload_bp.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        return jsonify({'message': 'File uploaded', 'filename': filename}), 200
    return jsonify({'error': 'File type not allowed'}), 400

@upload_bp.route('/uploads', methods=['GET'])
def list_uploads():
    arquivos = []
    pasta = 'uploads'
    if os.path.exists(pasta):
        for nome in os.listdir(pasta):
            arquivos.append(nome)
    return jsonify({'files': arquivos})

@upload_bp.route('/uploads/<filename>', methods=['GET'])
def download_file(filename):
    pasta = 'uploads'
    return send_from_directory(pasta, filename, as_attachment=True)
