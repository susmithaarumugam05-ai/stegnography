from flask import Flask, render_template, request, send_file
from PIL import Image
import os
import io

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def text_to_binary(text):
    return ''.join(format(ord(c), '08b') for c in text) + '00000000'

def binary_to_text(binary):
    chars = [binary[i:i+8] for i in range(0, len(binary), 8)]
    return ''.join(chr(int(c, 2)) for c in chars).split('\x00')[0]

def encode_image(image, message):
    binary = text_to_binary(message)
    img = image.convert('RGB')
    pixels = list(img.getdata())
    new_pixels = []
    binary_index = 0

    for pixel in pixels:
        r, g, b = pixel
        if binary_index < len(binary):
            r = (r & ~1) | int(binary[binary_index])
            binary_index += 1
        if binary_index < len(binary):
            g = (g & ~1) | int(binary[binary_index])
            binary_index += 1
        if binary_index < len(binary):
            b = (b & ~1) | int(binary[binary_index])
            binary_index += 1
        new_pixels.append((r, g, b))

    if binary_index < len(binary):
        raise ValueError("Message is too long for this image.")

    new_img = Image.new(img.mode, img.size)
    new_img.putdata(new_pixels)
    return new_img

def decode_image(image):
    img = image.convert('RGB')
    pixels = list(img.getdata())
    binary = ''
    for pixel in pixels:
        for color in pixel[:3]:
            binary += str(color & 1)
    return binary_to_text(binary)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/encode', methods=['POST'])
def encode():
    image_file = request.files['image']
    message = request.form['message']
    image = Image.open(image_file.stream)
    output_image = encode_image(image, message)
    img_io = io.BytesIO()
    output_image.save(img_io, 'PNG')
    img_io.seek(0)
    return send_file(img_io, mimetype='image/png', as_attachment=True, download_name='stego_image.png')

@app.route('/decode', methods=['POST'])
def decode():
    image_file = request.files['image']
    image = Image.open(image_file.stream)
    message = decode_image(image)
    return {'message': message}

if __name__ == '__main__':
    app.run(debug=True)
