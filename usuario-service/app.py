import json
import os
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_FILE = 'data.json'

# Inicializar DB si no existe
if not os.path.exists(DB_FILE):
    with open(DB_FILE, 'w') as f:
        json.dump({}, f)

def leer_db():
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def guardar_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

@app.route('/usuarios', methods=['POST'])
def crear_usuario():
    datos = request.json
    db = leer_db()
    nuevo_id = str(len(db) + 1)
    db[nuevo_id] = {"nombre": datos['nombre'], "email": datos['email']}
    guardar_db(db)
    return jsonify({"id": nuevo_id, "mensaje": "Usuario creado"}), 201

@app.route('/usuarios/<id_usuario>', methods=['GET'])
def obtener_usuario(id_usuario):
    db = leer_db()
    usuario = db.get(id_usuario)
    if usuario:
        return jsonify({"id": id_usuario, "datos": usuario}), 200
    return jsonify({"error": "Usuario no encontrado"}), 404

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)