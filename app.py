import os
import io
from flask import Flask, render_template, request, send_file
from PIL import Image

app = Flask(__name__)

# Allowed extensions for security
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        # 1. Check if the post request has the file part
        if 'file' not in request.files:
            return 'No file part', 400
        
        file = request.files['file']

        # 2. If user does not select file, browser submits an empty part without filename
        if file.filename == '':
            return 'No selected file', 400

        if file and allowed_file(file.filename):
            try:
                # 3. Open the image directly from the incoming stream
                image = Image.open(file)
                
                # 4. Convert to RGB (essential for PDF)
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                
                # 5. Save PDF to a memory buffer (RAM) instead of disk
                pdf_buffer = io.BytesIO()
                image.save(pdf_buffer, "PDF", resolution=100.0)
                pdf_buffer.seek(0)  # Rewind buffer to the beginning
                
                # 6. Create a download name
                download_name = os.path.splitext(file.filename)[0] + ".pdf"

                # 7. Send the file back to the user
                return send_file(
                    pdf_buffer,
                    as_attachment=True,
                    download_name=download_name,
                    mimetype='application/pdf'
                )

            except Exception as e:
                return f"An error occurred: {e}", 500

    return render_template('upload.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)