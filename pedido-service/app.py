import json
import os
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_FILE = 'orders.json'

USUARIO_SERVICE_URL = os.getenv('USUARIO_SERVICE_URL', 'http://localhost:5000')

# --- FUNCIONES DE BASE DE DATOS ---
def leer_pedidos():
    print(f"   [DEBUG] Leyendo archivo {DB_FILE}...")
    if not os.path.exists(DB_FILE):
        print(f"   [DEBUG] El archivo no existe, devolviendo lista vacía.")
        return []
    
    with open(DB_FILE, 'r') as f:
        data = json.load(f)
    print(f"   [DEBUG] Leídos {len(data)} pedidos existentes.")
    return data

def guardar_pedido(pedidos):
    print(f"   [DEBUG] Intentando guardar {len(pedidos)} pedidos en disco...")
    try:
        with open(DB_FILE, 'w') as f:
            json.dump(pedidos, f, indent=4)
        print(f"   [DEBUG] Guardado exitoso en {DB_FILE}")
    except Exception as e:
        print(f"   [DEBUG] ERROR CRÍTICO AL GUARDAR: {e}")
        raise e

# --- RUTAS DE LA API ---

@app.route('/pedidos', methods=['POST'])
def crear_pedido():
    print("\n--- NUEVA PETICIÓN DE PEDIDO ---")
    data = request.json
    id_usuario = data.get('id_usuario')
    print(f"   [DEBUG] Usuario solicitado: {id_usuario}")
    print(f"   [DEBUG] Conectando a Usuarios en: {USUARIO_SERVICE_URL}")

    # 1. Validar usuario
    try:
        respuesta = requests.get(f"{USUARIO_SERVICE_URL}/usuarios/{id_usuario}", timeout=5)
        if respuesta.status_code != 200:
            print(f"   [DEBUG] Usuario no encontrado (Status {respuesta.status_code})")
            return jsonify({"error": "Validación fallida: Usuario no existe"}), 404
        
        data_usuario = respuesta.json()
        nombre_cliente = data_usuario['datos']['nombre']
        print(f"   [DEBUG] Usuario validado: {nombre_cliente}")

        # 2. Leer y Actualizar
        print(f"   [DEBUG] Preparando nuevo pedido...")
        pedidos = leer_pedidos()
        
        nuevo_pedido = {
            "id": len(pedidos) + 1,
            "usuario_id": id_usuario,
            "cliente": nombre_cliente,
            "producto": data.get('producto'),
            "estado": "PENDIENTE"
        }
        
        pedidos.append(nuevo_pedido)
        
        # 3. Guardar
        guardar_pedido(pedidos)

        return jsonify({"mensaje": "Pedido creado con éxito", "pedido": nuevo_pedido}), 201

    except requests.exceptions.RequestException as e:
        print(f"   [DEBUG] Error de red: {e}")
        return jsonify({"error": f"Error conectando al servicio de usuarios: {str(e)}"}), 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)