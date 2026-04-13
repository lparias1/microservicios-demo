import requests
import time

# URLs de los servicios (expuestos en localhost por Docker)
BASE_USUARIOS = "http://localhost:5000"
BASE_PEDIDOS = "http://localhost:5001"

def imprimir_bonito(titulo, datos):
    print(f"\n{'='*40}")
    print(f"  {titulo}")
    print(f"{'='*40}")
    print(datos)

print("\n" + "="*20 + " INICIANDO PRUEBAS " + "="*20 + "\n")

# ----------------------------------------------------------------------
# PRUEBA 1: CREAR USUARIO
# ----------------------------------------------------------------------
print("1. Creando un nuevo usuario...")
nuevo_usuario = {
    "nombre": "Estudiante prueba", 
    "email": "estudianteprueba@demo.com"
}

try:
    r = requests.post(f"{BASE_USUARIOS}/usuarios", json=nuevo_usuario)
    
    if r.status_code == 201:
        user_data = r.json()
        user_id = user_data['id']
        print(f"   ✅ Usuario creado exitosamente.")
        print(f"   📝 ID asignado: {user_id}")
    else:
        print(f"   ❌ Error al crear usuario. Código: {r.status_code}")
        print(f"   Detalle: {r.text}")
        exit(1) # Detener el script si falla lo básico
except Exception as e:
    print(f"   💥 Error de conexión: {e}")
    exit(1)

# ----------------------------------------------------------------------
# PRUEBA 2: CREAR PEDIDO VÁLIDO (Comunicación entre Servicios)
# ----------------------------------------------------------------------
print("\n2. Creando un pedido VÁLIDO (para el usuario recién creado)...")
pedido_valido = {
    "id_usuario": user_id,  # Usamos el ID que obtuvimos en el paso 1
    "producto": "Teclado Inalambrico"
}

try:
    # Aquí ocurre la magia: El servicio de pedidos llama al de usuarios
    r = requests.post(f"{BASE_PEDIDOS}/pedidos", json=pedido_valido)
    
    if r.status_code == 201:
        data = r.json()
        print(f"   ✅ Pedido creado exitosamente.")
        print(f"   🛒 Producto: {data['pedido']['producto']}")
        print(f"   👤 Cliente validado: {data['pedido']['cliente']}")
    else:
        print(f"   ❌ Error al crear pedido. Código: {r.status_code}")
        print(f"   Detalle: {r.text}")
        
except requests.exceptions.ConnectionError:
    print(f"   💥 CRÍTICO: El servicio de Pedidos no pudo conectar con Usuarios.")
    print(f"   💡 Verifica que en docker-compose.yml la variable USUARIO_SERVICE_URL sea 'http://usuarios:5000'")
except Exception as e:
    print(f"   💥 Error inesperado: {e}")

# ----------------------------------------------------------------------
# PRUEBA 3: CREAR PEDIDO INVÁLIDO (Manejo de Errores)
# ----------------------------------------------------------------------
print("\n3. Creando un pedido INVÁLIDO (Usuario ID 999 no existe)...")
pedido_invalido = {
    "id_usuario": "999", 
    "producto": "Mouse Inalámbrico"
}

try:
    r = requests.post(f"{BASE_PEDIDOS}/pedidos", json=pedido_invalido)
    
    # Esperamos un error 404 (Not Found) o 400 (Bad Request)
    if r.status_code == 404:
        print(f"   ✅ El sistema rechazó el pedido correctamente (Comportamiento esperado).")
        print(f"   🚫 Mensaje del servidor: {r.json()['error']}")
    elif r.status_code == 503:
        print(f"   ⚠️  Error de Servicio (503). El servicio de usuarios puede estar caído.")
        print(f"   Detalle: {r.text}")
    else:
        print(f"   ⚠️  Respuesta inesperada: {r.status_code}")
        print(f"   Detalle: {r.text}")

except Exception as e:
    print(f"   💥 Error: {e}")

print("\n" + "="*20 + " FIN DE LAS PRUEBAS " + "="*20 + "\n")