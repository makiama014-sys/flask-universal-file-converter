from flask import Flask, render_template, request, send_file
import os
import img2pdf
import easyocr
import ssl  # 1. Naya line add ki
from PIL import Image
from docx import Document 
import pandas as pd 

# 2. SSL Error ko bypass karne ke liye ye 2 lines lazmi hain
ssl._create_default_https_context = ssl._create_unverified_context

app = Flask(__name__)

# Folders setup
UPLOAD_FOLDER = 'uploads'
CONVERTED_FOLDER = 'converted'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CONVERTED_FOLDER, exist_ok=True)

# 3. EasyOCR Reader (Ye pehli baar models download karega)
print("AI Models load ho rahay hain, please wait...")
reader = easyocr.Reader(['en']) 

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def convert():
    if 'file' not in request.files:
        return "No file uploaded"
    
    file = request.files['file']
    target_format = request.form.get('format')
    
    if file.filename == '':
        return "No selected file"

    # File save karein
    img_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(img_path)

    # Output file settings
    ext = 'docx' if target_format == 'word' else 'xlsx' if target_format == 'excel' else 'pdf'
    output_filename = f"converted_file.{ext}"
    output_path = os.path.join(CONVERTED_FOLDER, output_filename)

    try:
        # 1. Image to PDF
        if target_format == 'pdf':
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(img_path))

        # 2. Image to Word
        elif target_format == 'word':
            result = reader.readtext(img_path, detail=0)
            text_content = " ".join(result)
            doc = Document()
            doc.add_paragraph(text_content)
            doc.save(output_path)

        # 3. Image to Excel
        elif target_format == 'excel':
            result = reader.readtext(img_path, detail=0)
            df = pd.DataFrame([result]) 
            df.to_excel(output_path, index=False, header=False)

        return send_file(output_path, as_attachment=True)
    
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == '__main__':
    app.run(debug=True)