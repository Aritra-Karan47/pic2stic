from flask import Flask, request, send_file, jsonify, render_template
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from PIL import Image
from rembg import remove
import io

app = Flask(__name__)

# In-memory storage (default) 
limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri="memory://",           
    default_limits=["5 per hour"]
)

#  image processing function 
def process_image(image_file):
    img = Image.open(image_file)
    img = img.resize((512, 512), Image.LANCZOS)
    
    if img.mode != 'RGBA':
        img = img.convert('RGBA')

    # Remove background
    img = remove(img)
    
    output = io.BytesIO()
    img.save(output, format='PNG', optimize=True)
    output.seek(0)
    return output

@app.route('/')
def index():
    return render_template('index.html')

#  rate limit
@app.route('/upload', methods=['POST'])
@limiter.limit("5 per hour")  
def upload():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    image_file = request.files['image']
    if image_file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    try:
        processed_img = process_image(image_file)
        return send_file(
            processed_img,
            mimetype='image/png',
            as_attachment=True,
            download_name='sticker.png'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)