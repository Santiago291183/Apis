from flask import Flask, send_from_directory, request, Response, jsonify
import requests
import os

FRONTEND_FILE = 'index.html'
API_BACKEND = 'http://127.0.0.1:8000'  # FastAPI backend

app = Flask(__name__, static_folder='.', static_url_path='')

# -------------------------------
# 1. Página principal
# -------------------------------
@app.route('/')
def index():
    return send_from_directory('.', FRONTEND_FILE)

@app.route('/index.html')
def index_html():
    return send_from_directory('.', FRONTEND_FILE)

@app.route('/login.html')
def login_html():
    return send_from_directory('.', 'login.html')
 
@app.route('/register.html')
def register_html():
    return send_from_directory('.', 'register.html')

@app.route('/gestion')
def gestion_html():
    return send_from_directory('.', 'gestion.html')

@app.route('/logout')
def logout():
    return send_from_directory('.', 'index.html')
# -------------------------------
# 2. Archivos estáticos
# -------------------------------
@app.route('/<path:filename>')
def static_files(filename):
    if os.path.exists(filename):
        return send_from_directory('.', filename)
    return ('Not found', 404)

# -------------------------------
# 3. PROXY GENERAL PARA CRUD Y LOGIN/REGISTRO
#    Redirige cualquier llamada a /api/... hacia FastAPI
# -------------------------------
@app.route('/api/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy(path):

    backend_url = f"{API_BACKEND}/{path}"

    headers = {k: v for k, v in request.headers.items() if k.lower() != 'host'}

    # Detectar si es JSON
    body = None
    if request.is_json:
        body = request.get_json()

    resp = requests.request(
        method=request.method,
        url=backend_url,
        headers=headers,
        params=request.args,
        json=body,
        data=None if request.is_json else request.get_data(),
        cookies=request.cookies
    )

    excluded = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
    response_headers = [(k, v) for k, v in resp.headers.items() if k.lower() not in excluded]

    return Response(resp.content, resp.status_code, response_headers)


# -------------------------------
# 4. ENDPOINTS DIRECTOS PARA LOGIN Y REGISTRO
#    (Si NO quieres usar /api/login en html)
# -------------------------------
@app.route('/login', methods=['POST'])
def login_direct():
    data = request.json
    r = requests.post(f"{API_BACKEND}/login", json=data)
    return jsonify(r.json()), r.status_code

@app.route('/register', methods=['POST'])
def register_direct():
    data = request.json
    r = requests.post(f"{API_BACKEND}/register", json=data)
    return jsonify(r.json()), r.status_code


# -------------------------------
# Ejecutar la app
# -------------------------------
if __name__ == '__main__':
    print("Frontend Flask corriendo en http://127.0.0.1:5000/")
    print("Backend FastAPI esperado en http://127.0.0.1:8000/")
    app.run(host='127.0.0.1', port=5000, debug=True)
