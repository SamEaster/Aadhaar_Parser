from flask import Flask,  request, jsonify
from werkzeug.utils import secure_filename
# from invoice_2 import model_call
import requests
from model import model
import os

app = Flask(__name__)
UPLOAD_FOLDER = './uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf'}

@app.route('/', methods=['GET'])
def welcome():
    return "You are ON Server"

ALLOWED_EXTENSIONS = {'png', 'jpeg', 'jpg'}

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def convert_gdrive_url_to_direct(url):
    if "drive.google.com" in url and "/file/d/" in url:
        file_id = url.split("/file/d/")[1].split("/")[0]
        return f"https://drive.google.com/uc?export=download&id={file_id}"
    return url

            
# @app.route('/ticket', methods=['POST'])
# def extract_ticket_info():
#     if request.is_json:
#         data = request.get_json()
#         if not data or 'file_url' not in data:
#             return jsonify({'error': 'Missing file_url in request'}), 400

#         file_url = convert_gdrive_url_to_direct(data['file_url'])
#         filepath = None
#         try:
#             response = requests.get(file_url)
#             if response.status_code != 200:
#                 return jsonify({'error': f'Failed to download file. Status code: {response.status_code}'}), 400

#             filename = secure_filename(file_url.split('/')[-1])
#             if "drive.google.com" in file_url:
#                 filename += ".pdf"  

#             if not filename.endswith('.pdf'):
#                 return jsonify({'error': 'Only PDF files are supported'}), 400

#             filepath = os.path.join(UPLOAD_FOLDER, filename)
#             with open(filepath, 'wb') as f:
#                 f.write(response.content)

#             # Process the PDF file
#             json_data = ticket_extract(filepath)
#             return jsonify({'filename': filename, 'data': json_data})

#         except Exception as e:
#             return jsonify({'error': str(e)}), 500
#         finally:
#             if filepath is not None and os.path.exists(filepath):
#                 os.remove(filepath)

#     elif 'files' not in request.files:
#         return jsonify({'error': 'No file uploaded in the request'}), 400

#     uploaded_files = request.files.getlist('files')

#     if not uploaded_files and uploaded_files[0].filename == '':
#         return jsonify({'error': 'No selected file'}), 400

#     results = []
#     for file in uploaded_files:
#         if file and file.filename.endswith('.pdf'):
#             filename = secure_filename(file.filename)
#             filepath = os.path.join(UPLOAD_FOLDER, filename)
#             file.save(filepath)
#             try:
#                 json_data = model_call(filepath)
#                 results.append({
#                     'filename': filename,
#                     'data':json_data,
#                 })
            
#             except Exception as e:
#                 results.append({
#                     "filename": filename,
#                     "status": "error",
#                     "message": str(e)
#                 })
#             finally:
#                 if os.path.exists(filepath):
#                     os.remove(filepath)
#         else:
#             results.append({
#                 "filename": file.filename if file.filename else "N/A", # Handle cases where filename might be empty
#                 "status": "skipped",
#                 "message": "Unsupported file type or no file provided"
#             })            

#     return jsonify(results), 200

@app.route('/aadhaar', methods=['POST'])
def process_aadhaar():
    if request.is_json:
        data = request.get_json()
        if not data or 'file_url' not in data:
            return jsonify({'error': 'Missing file_url in request'}), 400

        file_url = convert_gdrive_url_to_direct(data['file_url'])
        filepath = None
        try:
            response = requests.get(file_url)
            if response.status_code != 200:
                return jsonify({'error': f'Failed to download file. Status code: {response.status_code}'}), 400

            filename = secure_filename(file_url.split('/')[-1])
            if "drive.google.com" in file_url:
                print(filename)
                filename += ".png"  

            # if not filename.endswith('.pdf'):
            #     return jsonify({'error': 'Only PDF files are supported'}), 400

            filepath = os.path.join(UPLOAD_FOLDER, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)

            # Process the PDF file
            json_data = model(filepath)
            return jsonify({'filename': filename, 'data': json_data})

        except Exception as e:
            return jsonify({'Error': str(e)}), 500
        finally:
            if filepath is not None and os.path.exists(filepath):
                os.remove(filepath)

    elif 'files' not in request.files:
        return jsonify({'error': 'No file uploaded in the request'}), 400

    uploaded_files = request.files.getlist('files')

    if not uploaded_files and uploaded_files[0].filename == '':
        return jsonify({'error': 'No selected file'}), 400

    results = []
    for file in uploaded_files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            try:
                json_data = model(filepath)
                results.append({
                    'filename': filename,
                    'data':json_data,
                })
            
            except Exception as e:
                results.append({
                    "filename": filename,
                    "status": "error",
                    "message": str(e)
                })
            finally:
                if os.path.exists(filepath):
                    os.remove(filepath)
        else:
            results.append({
                "filename": file.filename if file.filename else "N/A", # Handle cases where filename might be empty
                "status": "skipped",
                "message": "Unsupported file type or no file provided"
            })            

    return jsonify(results), 200

if __name__ == '__main__':
    app.run(debug=True)

