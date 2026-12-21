# Tasks: Desglose de Tareas de Implementación

**Proyecto**: Agente Conversacional de Inventario  
**Fecha**: 2026-12-21  
**Versión**: 1.0  
**Referencias**: [spec.md](spec.md) | [plan.md](../plan.md)

---

## ⚠️ INSTRUCCIONES DE USO

- Marca [ ] → [x] cuando completes una tarea
- **NO hagas tareas fuera de orden** — respeta las dependencias
- Cada tarea es **independiente y verificable**
- Cuando termines una tarea, verifica la sección "✓ Criterios de Verificación"

---

## FASE 1: PREPARACIÓN (Dependencias e Inicialización)

Tiempo estimado: 1-2 horas

### Tarea 1.1: Crear archivo `.env` con clave API de Groq

- [ ] Crear archivo `.env` en raíz del proyecto
- [ ] Agregar línea: `GROQ_API_KEY=tu_clave_aqui_sin_espacios`
- [ ] Reemplazar `tu_clave_aqui_sin_espacios` con la clave real
- [ ] Verificar que `.env` NO está versionado en Git

**✓ Criterios de Verificación**:
- [ ] Archivo `.env` existe en `/workspaces/aabarca-python-hello/.env`
- [ ] Contiene exactamente: `GROQ_API_KEY=<clave_válida>`
- [ ] `git status` NO muestra `.env` (está en `.gitignore`)
- [ ] `python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GROQ_API_KEY'))"` devuelve la clave sin errores

---

### Tarea 1.2: Crear archivo `.env.example` como template

- [ ] Crear archivo `.env.example` en raíz del proyecto
- [ ] Agregar contenido:
  ```
  GROQ_API_KEY=your_groq_api_key_here
  ```
- [ ] Verificar que `.env.example` SÍ está versionado en Git

**✓ Criterios de Verificación**:
- [ ] Archivo `.env.example` existe
- [ ] Contiene `GROQ_API_KEY=your_groq_api_key_here`
- [ ] `git status` SÍ muestra `.env.example`

---

### Tarea 1.3: Actualizar `pyproject.toml` con dependencias

- [ ] Abrir `pyproject.toml`
- [ ] Reemplazar sección `dependencies = []` con:
  ```python
  dependencies = [
      "fastapi>=0.104.0",
      "uvicorn>=0.24.0",
      "groq>=0.4.0",
      "requests>=2.31.0",
      "python-dotenv>=1.0.0",
  ]
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] `pyproject.toml` contiene las 5 dependencias
- [ ] No hay errores de sintaxis TOML
- [ ] `cat pyproject.toml | grep -A 5 dependencies` muestra las 5 librerías

---

### Tarea 1.4: Instalar dependencias con `uv sync`

- [ ] Ejecutar en terminal: `uv sync`
- [ ] Esperar a que se complete sin errores
- [ ] Verificar que se crean archivos `uv.lock` y se instalan packages

**✓ Criterios de Verificación**:
- [ ] Comando `uv sync` completa sin errores
- [ ] Archivo `uv.lock` existe y fue actualizado
- [ ] `python -c "import fastapi; import groq; import requests; print('OK')"` devuelve "OK"

---

### Tarea 1.5: Crear carpeta `api/` con estructura básica

- [ ] Crear carpeta `/workspaces/aabarca-python-hello/api/`
- [ ] Crear archivo `api/__init__.py` (vacío)
- [ ] Crear archivo `api/app.py` (vacío, se rellenará después)

**✓ Criterios de Verificación**:
- [ ] Directorio `api/` existe
- [ ] Archivo `api/__init__.py` existe (puede estar vacío)
- [ ] Archivo `api/app.py` existe (puede estar vacío)
- [ ] `ls -la api/` muestra ambos archivos

---

### Tarea 1.6: Verificar estructura de proyecto

- [ ] Ejecutar: `tree /workspaces/aabarca-python-hello -L 1 -I '.git|.venv|__pycache__'`
- [ ] Verificar que existen:
  - `.env` (no versionado)
  - `.env.example` (sí versionado)
  - `pyproject.toml` (actualizado)
  - `api/` (carpeta)
  - `uv.lock` (actualizado)

**✓ Criterios de Verificación**:
- [ ] Todos los archivos esperados existen en sus ubicaciones
- [ ] Fase 1 completada sin errores

---

## FASE 2: API REST (Implementación de Endpoints)

Tiempo estimado: 2-3 horas  
**Prerequisito**: Fase 1 completa

### Tarea 2.1: Crear estructura base de FastAPI en `api/app.py`

- [ ] Abrir `api/app.py`
- [ ] Escribir código básico:
  ```python
  from fastapi import FastAPI, HTTPException
  from pydantic import BaseModel
  from typing import List
  import csv
  import os

  app = FastAPI(title="API Inventario Carla")

  @app.get("/")
  def read_root():
      return {"mensaje": "API de Inventario funcionando"}
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] `api/app.py` contiene al menos el código base
- [ ] No hay errores de sintaxis Python
- [ ] `python -c "from api.app import app; print('OK')"` devuelve "OK"

---

### Tarea 2.2: Definir modelo Pydantic para Producto

- [ ] En `api/app.py`, agregar después de imports:
  ```python
  class Producto(BaseModel):
      id: int
      name: str
      quantity: float
      unit: str
      min_threshold: float

  class ProductoRequest(BaseModel):
      name: str
      quantity: float
      unit: str
      min_threshold: float = 10.0
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Clases Pydantic definidas correctamente
- [ ] No hay errores de importación
- [ ] `python -c "from api.app import Producto, ProductoRequest; print('OK')"` devuelve "OK"

---

### Tarea 2.3: Crear función auxiliar para leer/escribir CSV

- [ ] En `api/app.py`, agregar funciones:
  ```python
  CSV_PATH = "products.csv"

  def read_products() -> List[dict]:
      """Lee todos los productos del CSV"""
      if not os.path.exists(CSV_PATH):
          return []
      products = []
      with open(CSV_PATH, 'r', encoding='utf-8') as f:
          reader = csv.DictReader(f)
          for row in reader:
              products.append({
                  'id': int(row['id']),
                  'name': row['name'],
                  'quantity': float(row['quantity']),
                  'unit': row['unit'],
                  'min_threshold': float(row['min_threshold'])
              })
      return products

  def write_products(products: List[dict]) -> None:
      """Escribe productos al CSV"""
      with open(CSV_PATH, 'w', newline='', encoding='utf-8') as f:
          writer = csv.DictWriter(f, fieldnames=['id', 'name', 'quantity', 'unit', 'min_threshold'])
          writer.writeheader()
          for product in products:
              writer.writerow(product)

  def find_product_by_id(product_id: int) -> dict | None:
      """Busca producto por ID"""
      for product in read_products():
          if product['id'] == product_id:
              return product
      return None

  def find_product_by_name(name: str) -> dict | None:
      """Busca producto por nombre (case-insensitive)"""
      name_lower = name.lower()
      for product in read_products():
          if product['name'].lower() == name_lower:
              return product
      return None

  def get_next_id() -> int:
      """Genera el siguiente ID"""
      products = read_products()
      return max([p['id'] for p in products], default=0) + 1
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] 5 funciones definidas correctamente
- [ ] No hay errores de sintaxis
- [ ] `python -c "from api.app import read_products; print(type(read_products()))"` devuelve "<class 'list'>"

---

### Tarea 2.4: Crear archivo `products.csv` con datos iniciales

- [ ] Crear archivo `/workspaces/aabarca-python-hello/products.csv`
- [ ] Escribir contenido:
  ```csv
  id,name,quantity,unit,min_threshold
  1,Café Arábica,50,kg,10
  2,Leche de Avena,30,l,10
  3,Té Negro,25,kg,8
  4,Azúcar Morena,100,kg,20
  5,Chocolate en Polvo,2,kg,5
  6,Cacao Premium,15,kg,8
  7,Miel de Abeja,12,l,5
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Archivo `products.csv` existe en raíz
- [ ] Contiene exactamente 7 productos con estructura correcta
- [ ] `python -c "from api.app import read_products; print(len(read_products()))"` devuelve "7"

---

### Tarea 2.5: Implementar endpoint `GET /inventory`

- [ ] En `api/app.py`, agregar:
  ```python
  @app.get("/inventory", response_model=List[Producto])
  def get_inventory():
      """Devuelve lista completa de productos"""
      products = read_products()
      return products
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Endpoint definido
- [ ] `uv run uvicorn api.app:app --reload` inicia sin errores
- [ ] `curl http://localhost:8000/inventory` devuelve JSON con 7 productos
- [ ] Estructura JSON: `[{"id": 1, "name": "...", "quantity": 50, "unit": "kg", "min_threshold": 10}]`

---

### Tarea 2.6: Implementar endpoint `POST /inventory`

- [ ] En `api/app.py`, agregar:
  ```python
  @app.post("/inventory", response_model=Producto, status_code=201)
  def create_product(product: ProductoRequest):
      """Crea nuevo producto"""
      # Verificar duplicado
      if find_product_by_name(product.name):
          raise HTTPException(status_code=409, detail="Producto ya existe")
      
      # Crear producto
      products = read_products()
      new_id = get_next_id()
      new_product = {
          'id': new_id,
          'name': product.name,
          'quantity': product.quantity,
          'unit': product.unit,
          'min_threshold': product.min_threshold
      }
      products.append(new_product)
      write_products(products)
      
      return new_product
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Endpoint definido
- [ ] API sigue ejecutándose sin errores
- [ ] `curl -X POST http://localhost:8000/inventory -H "Content-Type: application/json" -d '{"name":"Test","quantity":10,"unit":"kg"}'` devuelve 201 y producto creado
- [ ] `curl http://localhost:8000/inventory` ahora devuelve 8 productos
- [ ] Intentar crear duplicado devuelve 409 Conflict

---

### Tarea 2.7: Implementar endpoint `PATCH /inventory/{product_id}`

- [ ] En `api/app.py`, agregar:
  ```python
  class UpdateStockRequest(BaseModel):
      delta: float

  @app.patch("/inventory/{product_id}", response_model=Producto)
  def update_stock(product_id: int, update: UpdateStockRequest):
      """Actualiza stock de un producto"""
      product = find_product_by_id(product_id)
      if not product:
          raise HTTPException(status_code=404, detail="Producto no encontrado")
      
      # Validar que no quede negativo
      new_quantity = product['quantity'] + update.delta
      if new_quantity < 0:
          raise HTTPException(status_code=400, detail="Cantidad no puede ser negativa")
      
      # Actualizar
      products = read_products()
      for p in products:
          if p['id'] == product_id:
              p['quantity'] = new_quantity
              break
      write_products(products)
      
      return find_product_by_id(product_id)
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Endpoint definido
- [ ] API sigue ejecutándose
- [ ] `curl -X PATCH http://localhost:8000/inventory/1 -H "Content-Type: application/json" -d '{"delta":10}'` devuelve 200 con cantidad aumentada
- [ ] `curl http://localhost:8000/inventory/1 | grep quantity` muestra cantidad actualizada
- [ ] Intentar hacer cantidad negativa devuelve 400 Bad Request
- [ ] ID inexistente devuelve 404 Not Found

---

### Tarea 2.8: Implementar endpoint `GET /inventory/alerts`

- [ ] En `api/app.py`, agregar:
  ```python
  @app.get("/inventory/alerts", response_model=List[Producto])
  def get_alerts(threshold: float = None):
      """Devuelve productos con bajo stock"""
      products = read_products()
      alerts = []
      for product in products:
          check_threshold = threshold if threshold is not None else product['min_threshold']
          if product['quantity'] < check_threshold:
              alerts.append(product)
      return alerts
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Endpoint definido
- [ ] API sigue ejecutándose
- [ ] `curl http://localhost:8000/inventory/alerts` devuelve producto 5 (Chocolate en Polvo) que está en 2 kg (< 5)
- [ ] Respuesta es array: `[{"id": 5, "name": "Chocolate en Polvo", ...}]`
- [ ] Si NO hay alertas, devuelve `[]` (array vacío)

---

### Tarea 2.9: Verificar manejo de errores en API

- [ ] Probar todos los endpoints con inputs inválidos:
  - [ ] POST sin parámetros requeridos → debe devolver 422
  - [ ] PATCH con delta inválido → debe devolver 400
  - [ ] GET con ID inexistente → debe devolver 404
- [ ] Verificar que todos los errores incluyen mensajes descriptivos

**✓ Criterios de Verificación**:
- [ ] Todos los endpoints devuelven códigos HTTP correctos
- [ ] Mensajes de error son descriptivos
- [ ] API no crashea con inputs inválidos

---

### Tarea 2.10: Integración de Fase 2 - Verificación completa

- [ ] API está en `/workspaces/aabarca-python-hello/api/app.py`
- [ ] `api/__init__.py` existe
- [ ] `products.csv` contiene 7 productos
- [ ] Los 4 endpoints funcionan correctamente:
  - [ ] `GET /inventory` ✓
  - [ ] `POST /inventory` ✓
  - [ ] `PATCH /inventory/{id}` ✓
  - [ ] `GET /inventory/alerts` ✓
- [ ] Manejo de errores implementado
- [ ] Fase 2 completada sin bloqueos

**✓ Criterios de Verificación**:
- [ ] `uv run uvicorn api.app:app --reload` arranca sin errores
- [ ] Los 4 endpoints responden correctamente según spec
- [ ] Fase 2 lista para Fase 3

---

## FASE 3: AGENTE DE IA (Implementación del Bucle del Agente)

Tiempo estimado: 3-4 horas  
**Prerequisito**: Fase 2 completa y API ejecutándose en `http://localhost:8000`

### Tarea 3.1: Crear archivo `agent.py` con estructura base

- [ ] Crear archivo `/workspaces/aabarca-python-hello/agent.py`
- [ ] Escribir código base:
  ```python
  import os
  import json
  from dotenv import load_dotenv
  from groq import Groq

  # Cargar variables de entorno
  load_dotenv()
  API_KEY = os.getenv("GROQ_API_KEY")
  if not API_KEY:
      raise ValueError("GROQ_API_KEY no está configurada en .env")

  # Configuración
  GROQ_MODEL = "mixtral-8x7b-32768"
  API_BASE_URL = "http://localhost:8000"

  # Cliente Groq
  client = Groq(api_key=API_KEY)

  # Historial de conversación (en memoria)
  conversation_history = []

  print("✅ Agent.py cargado exitosamente")
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Archivo `agent.py` existe
- [ ] `python agent.py` ejecuta sin errores y imprime "✅ Agent.py cargado exitosamente"
- [ ] No hay errores de importación

---

### Tarea 3.2: Definir las 4 herramientas (tools) en formato Groq

- [ ] En `agent.py`, agregar después de comentario "# Cliente Groq":
  ```python
  # Definición de herramientas para Groq
  TOOLS = [
      {
          "type": "function",
          "function": {
              "name": "obtener_inventario",
              "description": "Obtiene la lista completa de productos en inventario",
              "parameters": {
                  "type": "object",
                  "properties": {},
                  "required": []
              }
          }
      },
      {
          "type": "function",
          "function": {
              "name": "agregar_producto",
              "description": "Agrega un nuevo producto al inventario",
              "parameters": {
                  "type": "object",
                  "properties": {
                      "nombre": {"type": "string", "description": "Nombre del producto"},
                      "cantidad": {"type": "number", "description": "Cantidad inicial"},
                      "unidad": {"type": "string", "description": "Unidad de medida (kg, l, unidades, etc)"}
                  },
                  "required": ["nombre", "cantidad", "unidad"]
              }
          }
      },
      {
          "type": "function",
          "function": {
              "name": "actualizar_stock",
              "description": "Actualiza la cantidad de un producto (positivo = entrada, negativo = salida)",
              "parameters": {
                  "type": "object",
                  "properties": {
                      "id_producto": {"type": "integer", "description": "ID del producto"},
                      "delta": {"type": "number", "description": "Cambio en cantidad"}
                  },
                  "required": ["id_producto", "delta"]
              }
          }
      },
      {
          "type": "function",
          "function": {
              "name": "obtener_alertas",
              "description": "Obtiene productos con stock por debajo del umbral",
              "parameters": {
                  "type": "object",
                  "properties": {},
                  "required": []
              }
          }
      }
  ]
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] `TOOLS` es una lista con 4 diccionarios
- [ ] Cada herramienta tiene: type, function, name, description, parameters
- [ ] No hay errores de sintaxis JSON
- [ ] `python -c "from agent import TOOLS; print(len(TOOLS))"` devuelve "4"

---

### Tarea 3.3: Implementar funciones auxiliares para logging

- [ ] En `agent.py`, agregar:
  ```python
  import csv
  from datetime import datetime

  LOG_FILE = "conversation_log.csv"

  def initialize_log():
      """Inicializa el archivo de log si no existe"""
      if not os.path.exists(LOG_FILE):
          with open(LOG_FILE, 'w', newline='', encoding='utf-8') as f:
              writer = csv.DictWriter(f, fieldnames=['actor', 'message', 'tool_call', 'timestamp'])
              writer.writeheader()

  def log_event(actor: str, message: str, tool_call: str = ""):
      """Registra un evento en el log (append-only)"""
      initialize_log()
      timestamp = datetime.now().isoformat()
      with open(LOG_FILE, 'a', newline='', encoding='utf-8') as f:
          writer = csv.DictWriter(f, fieldnames=['actor', 'message', 'tool_call', 'timestamp'])
          writer.writerow({
              'actor': actor,
              'message': message,
              'tool_call': tool_call,
              'timestamp': timestamp
          })
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Funciones `initialize_log()` y `log_event()` definidas
- [ ] `python -c "from agent import initialize_log, log_event; initialize_log(); log_event('test', 'mensaje'); print('OK')"` devuelve "OK"
- [ ] Archivo `conversation_log.csv` se crea en raíz

---

### Tarea 3.4: Implementar funciones para llamar a endpoints de API

- [ ] En `agent.py`, agregar:
  ```python
  import requests

  def call_api_get_inventory():
      """Llama a GET /inventory"""
      try:
          response = requests.get(f"{API_BASE_URL}/inventory", timeout=5)
          response.raise_for_status()
          return response.json()
      except Exception as e:
          return {"error": str(e)}

  def call_api_add_product(nombre: str, cantidad: float, unidad: str):
      """Llama a POST /inventory"""
      try:
          data = {
              "name": nombre,
              "quantity": cantidad,
              "unit": unidad,
              "min_threshold": 10
          }
          response = requests.post(f"{API_BASE_URL}/inventory", json=data, timeout=5)
          response.raise_for_status()
          return response.json()
      except Exception as e:
          return {"error": str(e)}

  def call_api_update_stock(id_producto: int, delta: float):
      """Llama a PATCH /inventory/{id}"""
      try:
          data = {"delta": delta}
          response = requests.patch(f"{API_BASE_URL}/inventory/{id_producto}", json=data, timeout=5)
          response.raise_for_status()
          return response.json()
      except Exception as e:
          return {"error": str(e)}

  def call_api_get_alerts():
      """Llama a GET /inventory/alerts"""
      try:
          response = requests.get(f"{API_BASE_URL}/inventory/alerts", timeout=5)
          response.raise_for_status()
          return response.json()
      except Exception as e:
          return {"error": str(e)}
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] 4 funciones definidas
- [ ] Cada función llama al endpoint correcto
- [ ] Manejo de errores con try/except
- [ ] `python -c "from agent import call_api_get_inventory; print(type(call_api_get_inventory()))"` devuelve "<class 'list'>" (con API ejecutándose)

---

### Tarea 3.5: Implementar función para ejecutar tool calls

- [ ] En `agent.py`, agregar:
  ```python
  def execute_tool_call(tool_name: str, arguments: dict):
      """Ejecuta una herramienta y devuelve resultado"""
      print(f"🔧 Ejecutando herramienta: {tool_name}")
      
      if tool_name == "obtener_inventario":
          result = call_api_get_inventory()
      elif tool_name == "agregar_producto":
          result = call_api_add_product(
              arguments.get("nombre"),
              arguments.get("cantidad"),
              arguments.get("unidad")
          )
      elif tool_name == "actualizar_stock":
          result = call_api_update_stock(
              arguments.get("id_producto"),
              arguments.get("delta")
          )
      elif tool_name == "obtener_alertas":
          result = call_api_get_alerts()
      else:
          result = {"error": f"Herramienta desconocida: {tool_name}"}
      
      # Registrar en log
      log_event("tool", json.dumps(result, ensure_ascii=False), tool_name)
      
      return result
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Función `execute_tool_call()` definida
- [ ] Maneja las 4 herramientas
- [ ] Registra en log cada ejecución
- [ ] No hay errores de sintaxis

---

### Tarea 3.6: Implementar el bucle del agente (Observe → Think → Act → Update)

- [ ] En `agent.py`, agregar:
  ```python
  def agent_loop(user_message: str):
      """Bucle principal del agente: Observe → Think → Act → Update"""
      
      # 1. OBSERVE: Registrar mensaje del usuario
      print(f"Tú: {user_message}")
      log_event("user", user_message)
      
      # Agregar a historial
      conversation_history.append({"role": "user", "content": user_message})
      
      # 2. THINK: Enviar a Groq
      print("🤔 Pensando...")
      
      system_prompt = """Eres un asistente de inventario amable y útil para una pequeña tienda de suministros de café. 
  Tu trabajo es ayudar a Carla a gestionar el inventario mediante conversación natural.
  Siempre responde en español.
  Cuando el usuario pida una acción, usa las herramientas disponibles para ejecutarla."""
      
      messages_for_groq = [{"role": "system", "content": system_prompt}] + conversation_history
      
      response = client.chat.completions.create(
          model=GROQ_MODEL,
          messages=messages_for_groq,
          tools=TOOLS,
          tool_choice="auto",
          temperature=0.7,
          max_tokens=500,
          top_p=0.9
      )
      
      assistant_message = response.choices[0].message
      
      # 3. ACT: Ejecutar tool calls si existen
      if assistant_message.tool_calls:
          for tool_call in assistant_message.tool_calls:
              tool_name = tool_call.function.name
              arguments = json.loads(tool_call.function.arguments)
              
              # Ejecutar herramienta
              tool_result = execute_tool_call(tool_name, arguments)
              
              # Agregar al historial (mensaje del asistente + resultado de tool)
              conversation_history.append({
                  "role": "assistant",
                  "content": "",
                  "tool_calls": [tool_call]
              })
              conversation_history.append({
                  "role": "user",
                  "content": json.dumps(tool_result, ensure_ascii=False)
              })
              
              # 5. UPDATE: Volver a pensar con resultado
              print("🔄 Actualizando contexto...")
              response = client.chat.completions.create(
                  model=GROQ_MODEL,
                  messages=[{"role": "system", "content": system_prompt}] + conversation_history,
                  tools=TOOLS,
                  tool_choice="auto",
                  temperature=0.7,
                  max_tokens=500,
                  top_p=0.9
              )
              assistant_message = response.choices[0].message
      
      # 6. RESPUESTA FINAL: Devolver al usuario
      final_response = assistant_message.content or "No tengo respuesta en este momento."
      print(f"\nAgente: {final_response}\n")
      
      # Registrar respuesta final
      log_event("agent", final_response)
      
      # Agregar al historial
      conversation_history.append({"role": "assistant", "content": final_response})
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Función `agent_loop()` definida
- [ ] Implementa ciclo completo: Observe → Think → Act → Update → Repeat
- [ ] Llama a Groq con format correcto
- [ ] Ejecuta tool calls si existen
- [ ] Registra en log cada evento
- [ ] No hay errores de sintaxis

---

### Tarea 3.7: Implementar interfaz CLI (bucle principal)

- [ ] En `agent.py`, agregar al final:
  ```python
  def main():
      """Función principal - interfaz CLI"""
      initialize_log()
      
      print("=" * 60)
      print("🤖 BIENVENIDO AL ASISTENTE DE INVENTARIO")
      print("=" * 60)
      print("Hola Carla, soy tu asistente de inventario.")
      print("Puedo ayudarte a:")
      print("  • Consultar qué hay en inventario")
      print("  • Registrar entradas y salidas de stock")
      print("  • Ver qué productos están por agotarse")
      print("  • Crear nuevos productos")
      print("\nEscribe 'salir' para terminar la sesión.")
      print("=" * 60 + "\n")
      
      while True:
          try:
              user_input = input("Tú: ").strip()
              
              if user_input.lower() == "salir":
                  print("\nAgente: Gracias por usar el sistema. ¡Hasta luego, Carla!")
                  log_event("agent", "Sesión terminada")
                  break
              
              if not user_input:
                  continue
              
              agent_loop(user_input)
          
          except KeyboardInterrupt:
              print("\n\nAgente: Sesión interrumpida. ¡Hasta luego!")
              log_event("agent", "Sesión interrumpida por usuario")
              break
          except Exception as e:
              print(f"\n❌ Error: {str(e)}\n")
              log_event("agent", f"Error: {str(e)}")

  if __name__ == "__main__":
      main()
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Función `main()` definida
- [ ] Muestra mensaje de bienvenida en español
- [ ] Loop de lectura con prompt "Tú: "
- [ ] Captura comando "salir" para terminar
- [ ] Captura Ctrl+C sin errores
- [ ] Registra inicio y fin de sesión en log

---

### Tarea 3.8: Verificar que agent.py ejecuta sin errores

- [ ] Asegurarse que API está ejecutándose en otra terminal: `uv run uvicorn api.app:app --reload`
- [ ] En nueva terminal, ejecutar: `uv run python agent.py`
- [ ] Esperar a que cargue y muestre el prompt
- [ ] Escribir: "salir"
- [ ] Verificar que el agente termina sin errores

**✓ Criterios de Verificación**:
- [ ] `uv run python agent.py` arranca sin errores (mostrando bienvenida)
- [ ] Espera input del usuario
- [ ] Comando "salir" cierra la sesión limpiamente
- [ ] No hay stack traces o excepciones
- [ ] Archivo `conversation_log.csv` se crea con eventos

---

### Tarea 3.9: Prueba de integración simple

- [ ] Mantener API ejecutándose
- [ ] Ejecutar agente
- [ ] Escribir: "¿Qué hay en inventario?"
- [ ] Esperar respuesta (debería llamar a obtener_inventario y responder)
- [ ] Verificar que:
  - Agente recibe respuesta
  - Responde en español
  - Menciona algunos productos
- [ ] Escribir: "salir"

**✓ Criterios de Verificación**:
- [ ] Agente responde a pregunta de inventario
- [ ] Respuesta es en español
- [ ] Menciona productos reales del CSV
- [ ] `conversation_log.csv` contiene eventos de user, agent, tool
- [ ] No hay errores

---

### Tarea 3.10: Integración de Fase 3 - Verificación completa

- [ ] `agent.py` existe en raíz
- [ ] Contiene:
  - [ ] Inicialización de Groq client ✓
  - [ ] Definición de 4 tools ✓
  - [ ] Funciones de logging ✓
  - [ ] Funciones de llamada a API ✓
  - [ ] Función de ejecución de tools ✓
  - [ ] Bucle del agente completo ✓
  - [ ] Interfaz CLI ✓
- [ ] Fase 3 completada sin bloqueos

**✓ Criterios de Verificación**:
- [ ] `uv run python agent.py` arranca correctamente (con API ejecutándose)
- [ ] Bucle completo Observe → Think → Act → Update → Repeat funciona
- [ ] Logging en `conversation_log.csv` está operativo
- [ ] Fase 3 lista para Fase 4

---

## FASE 4: LOGGING DE CONVERSACIÓN (Validación del CSV Append-Only)

Tiempo estimado: 1 hora  
**Prerequisito**: Fase 3 completa

### Tarea 4.1: Verificar estructura de `conversation_log.csv`

- [ ] Ejecutar agente con una pregunta simple y terminar
- [ ] Verificar contenido de `conversation_log.csv`:
  ```bash
  head conversation_log.csv
  ```
- [ ] Debe mostrar:
  ```
  actor,message,tool_call,timestamp
  user,¿Qué hay en inventario?,,2026-12-21T...
  agent,obtener_inventario,obtener_inventario,2026-12-21T...
  tool,"[{...}]",obtener_inventario,2026-12-21T...
  agent,He aquí tu inventario...,,,2026-12-21T...
  ```

**✓ Criterios de Verificación**:
- [ ] `conversation_log.csv` existe en raíz
- [ ] Tiene encabezado: `actor,message,tool_call,timestamp`
- [ ] Contiene eventos de user, agent, tool
- [ ] Timestamps están en formato ISO 8601
- [ ] Cada fila es un evento diferente

---

### Tarea 4.2: Verificar append-only (no sobrescribe)

- [ ] Contar líneas iniciales: `wc -l conversation_log.csv`
- [ ] Ejecutar agente nuevamente, hacer una pregunta, terminar
- [ ] Contar líneas nuevamente: `wc -l conversation_log.csv`
- [ ] Debe tener MÁS líneas (no reescrito)

**✓ Criterios de Verificación**:
- [ ] Primera ejecución: 10 líneas (ej)
- [ ] Segunda ejecución: 15+ líneas (ej)
- [ ] Los eventos anteriores siguen presentes
- [ ] CSV es append-only ✓

---

### Tarea 4.3: Verificar timestamps correctos

- [ ] Abrir `conversation_log.csv` con editor
- [ ] Verificar que cada timestamp:
  - [ ] Está en formato ISO 8601: `YYYY-MM-DDTHH:MM:SS.ffffff`
  - [ ] Es cronológicamente creciente (cada evento es más reciente)
  - [ ] Corresponde a zona horaria local

**✓ Criterios de Verificación**:
- [ ] Todos los timestamps tienen formato ISO 8601
- [ ] Son secuenciales (crecientes)
- [ ] No hay timestamps duplicados
- [ ] Formato es consistente

---

### Tarea 4.4: Prueba de múltiples eventos

- [ ] Ejecutar agente
- [ ] Hacer estas acciones en orden:
  1. "¿Qué hay en inventario?"
  2. "Acaban de llegar 20 kg de café"
  3. "¿Qué está por agotarse?"
  4. "Agrega té matcha"
  5. "salir"
- [ ] Verificar que `conversation_log.csv` tiene todos los eventos

**✓ Criterios de Verificación**:
- [ ] Log contiene eventos de las 5 acciones
- [ ] Cada tool_call está registrado correctamente
- [ ] No hay pérdida de eventos
- [ ] Orden cronológico es correcto

---

### Tarea 4.5: Integración de Fase 4 - Verificación completa

- [ ] `conversation_log.csv` funciona como append-only ✓
- [ ] Estructura de 4 campos correcta ✓
- [ ] Timestamps en ISO 8601 ✓
- [ ] Múltiples sesiones acumulan eventos ✓
- [ ] Fase 4 completada sin bloqueos

**✓ Criterios de Verificación**:
- [ ] Logging append-only verificado
- [ ] Estructura de CSV correcta
- [ ] Fase 4 lista para Fase 5

---

## FASE 5: INTEGRACIÓN Y TESTING (Validación End-to-End)

Tiempo estimado: 2 horas  
**Prerequisito**: Fases 1-4 completas

### Tarea 5.1: Escenario 1 - Consultar Inventario

**Setup**:
- [ ] API ejecutándose en terminal 1
- [ ] Agente ejecutándose en terminal 2

**Pasos**:
- [ ] Usuario (Tú): "¿Qué hay en stock?"
- [ ] Agente debe:
  - [ ] Llamar a `obtener_inventario`
  - [ ] Recibir lista de 7 productos
  - [ ] Responder en español con la información

**Verificación**:
- [ ] Respuesta menciona productos reales (Café, Leche, Té, etc.)
- [ ] No hay errores en terminal del agente
- [ ] Log contiene: user, agent, tool, agent (secuencia completa)

---

### Tarea 5.2: Escenario 2 - Registrar Entrada de Stock

**Setup**: Agente ejecutándose

**Pasos**:
- [ ] Usuario: "Acaban de llegar 15 kg de café"
- [ ] Agente debe:
  - [ ] Llamar a `obtener_inventario` (para identificar ID)
  - [ ] Llamar a `actualizar_stock` con delta +15
  - [ ] Recibir confirmación de API
  - [ ] Responder en español confirmando acción

**Verificación**:
- [ ] Agente responde algo como "He registrado 15 kg..."
- [ ] Verificar en CSV con API: `curl http://localhost:8000/inventory | grep "Café"` debe mostrar cantidad mayor
- [ ] Log contiene eventos de ambas tool calls

---

### Tarea 5.3: Escenario 3 - Registrar Salida de Stock

**Setup**: Agente ejecutándose

**Pasos**:
- [ ] Usuario: "Vendimos 5 litros de leche"
- [ ] Agente debe:
  - [ ] Identificar producto (Leche de Avena)
  - [ ] Llamar a `actualizar_stock` con delta -5
  - [ ] Responder confirmando venta

**Verificación**:
- [ ] Respuesta confirma venta
- [ ] Cantidad de Leche disminuyó en 5
- [ ] No hay errores por cantidad negativa

---

### Tarea 5.4: Escenario 4 - Consultar Alertas

**Setup**: Agente ejecutándose

**Pasos**:
- [ ] Usuario: "¿Qué productos están por agotarse?"
- [ ] Agente debe:
  - [ ] Llamar a `obtener_alertas`
  - [ ] Recibir lista (Chocolate debería estar incluido)
  - [ ] Responder con recomendación

**Verificación**:
- [ ] Respuesta menciona "Chocolate en Polvo" (2 kg < 5 kg threshold)
- [ ] Recomienda reabastecer
- [ ] Log muestra tool call

---

### Tarea 5.5: Escenario 5 - Crear Nuevo Producto

**Setup**: Agente ejecutándose

**Pasos**:
- [ ] Usuario: "Agrega té matcha al inventario con 10 kg"
- [ ] Agente debe:
  - [ ] Llamar a `agregar_producto`
  - [ ] Recibir nuevo producto con ID 8
  - [ ] Responder confirmando

**Verificación**:
- [ ] Respuesta confirma creación
- [ ] `curl http://localhost:8000/inventory | wc -l` debe mostrar 8 productos
- [ ] Producto nuevo tiene ID, nombre, cantidad correctos

---

### Tarea 5.6: Escenario 6 - Conversación Multi-Turno

**Setup**: Agente ejecutándose

**Pasos**:
1. Usuario: "¿Cuánto café hay?"
2. Agente responde (ej: "50 kg")
3. Usuario: "¿Y comparado con el té?"
4. Agente debe:
   - [ ] Recordar que hay 50 kg de café
   - [ ] Buscar cantidad de té
   - [ ] Comparar ambos
   - [ ] Responder contextualizadamente

**Verificación**:
- [ ] Agente responde comparando los dos productos
- [ ] Demuestra memoria de conversación anterior
- [ ] No pide clarificación sobre qué es "café"

---

### Tarea 5.7: Escenario 7 - Terminar Sesión Limpiamente

**Setup**: Agente ejecutándose

**Pasos**:
- [ ] Usuario: "salir"
- [ ] Agente debe:
  - [ ] Mostrar despedida
  - [ ] Registrar fin de sesión en log
  - [ ] Terminar sin errores

**Verificación**:
- [ ] Agente imprime "Gracias por usar el sistema"
- [ ] Terminal del agente retorna a prompt sin errores
- [ ] Log contiene evento final de agente con despedida

---

### Tarea 5.8: Verificar Integridad de Datos en CSV

**Setup**: Después de Escenarios 1-7

**Pasos**:
- [ ] Abrir `products.csv`
- [ ] Verificar que:
  - [ ] Café: 50 + 15 = 65 kg ✓
  - [ ] Leche: 30 - 5 = 25 l ✓
  - [ ] Té Matcha: Existe con 10 kg ✓
- [ ] Abrir `conversation_log.csv`
- [ ] Contar eventos: debe haber ~40+ líneas

**Verificación**:
- [ ] Datos en products.csv reflejan todas las acciones ✓
- [ ] Log contiene secuencia completa de eventos ✓
- [ ] No hay pérdida de datos ✓

---

### Tarea 5.9: Validación de Códigos HTTP en API

**Setup**: API ejecutándose

**Pasos**:
- [ ] Probar endpoint incorrecto: `curl http://localhost:8000/inventory/999 -X PATCH -d '{"delta":10}'` → Debe devolver 404
- [ ] Probar cantidad negativa: `curl http://localhost:8000/inventory/1 -X PATCH -d '{"delta":-1000}'` → Debe devolver 400
- [ ] Probar producto duplicado: `curl http://localhost:8000/inventory -X POST -d '{"name":"Café Arábica","quantity":10,"unit":"kg"}'` → Debe devolver 409

**Verificación**:
- [ ] Todos devuelven códigos HTTP correctos
- [ ] Mensajes de error son descriptivos
- [ ] API no crashea

---

### Tarea 5.10: Integración de Fase 5 - Verificación completa

- [ ] Los 7 escenarios se ejecutan sin errores ✓
- [ ] API y Agente se comunican correctamente ✓
- [ ] Datos persisten en products.csv ✓
- [ ] Log completo en conversation_log.csv ✓
- [ ] Fase 5 completada sin bloqueos

**✓ Criterios de Verificación**:
- [ ] Todos los escenarios funciona como se describe
- [ ] No hay errores en terminal del agente o API
- [ ] Datos son correctos y consistentes
- [ ] Fase 5 lista para Fase 6

---

## FASE 6: DOCUMENTACIÓN (README y Configuración)

Tiempo estimado: 1 hora  
**Prerequisito**: Fases 1-5 completas

### Tarea 6.1: Actualizar `README.md` - Sección de Instalación

- [ ] Abrir `README.md`
- [ ] Reemplazar o agregar sección "## Instalación" con:
  ```markdown
  ## Instalación

  ### Requisitos
  - Python 3.15 o superior
  - uv (gestor de paquetes)
  - Clave API válida de Groq

  ### Pasos

  1. **Clonar el repositorio**
     ```bash
     git clone <url-repo>
     cd aabarca-python-hello
     ```

  2. **Configurar variables de entorno**
     ```bash
     cp .env.example .env
     # Editar .env e insertar tu GROQ_API_KEY
     ```

  3. **Instalar dependencias**
     ```bash
     uv sync
     ```
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Sección "Instalación" clara y paso a paso
- [ ] Menciona requisitos
- [ ] Instruye sobre .env

---

### Tarea 6.2: Actualizar `README.md` - Sección de Uso

- [ ] En `README.md`, agregar sección "## Uso":
  ```markdown
  ## Uso

  El sistema tiene dos componentes que deben ejecutarse en paralelo:

  ### Terminal 1: Iniciar la API REST

  ```bash
  uv run uvicorn api.app:app --reload
  ```

  La API estará disponible en `http://localhost:8000`

  ### Terminal 2: Iniciar el Agente de IA

  ```bash
  uv run python agent.py
  ```

  Espera el mensaje de bienvenida y comienza a conversar.

  ### Ejemplos de Conversación

  ```
  Tú: ¿Qué hay en inventario?
  Agente: Tienes 7 productos en stock:
  - Café Arábica: 50 kg
  - Leche de Avena: 30 l
  ...

  Tú: Acaban de llegar 20 kg de café
  Agente: He registrado 20 kg de café. Ahora tienes 70 kg en stock.

  Tú: ¿Qué está por agotarse?
  Agente: Tienes 1 producto bajo stock:
  - Chocolate en Polvo: 2 kg (umbral: 5 kg)

  Tú: Agrega té matcha
  Agente: He creado un nuevo producto: Té Matcha (ID: 8)

  Tú: salir
  Agente: Gracias por usar el sistema. ¡Hasta luego!
  ```

  ## Terminar la Sesión

  Escribe `salir` para cerrar la sesión y el agente terminará limpiamente.
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Sección "Uso" incluye instrucciones de ambos componentes
- [ ] Ejemplos son claros y realistas
- [ ] Menciona cómo terminar

---

### Tarea 6.3: Actualizar `README.md` - Sección de Arquitectura

- [ ] En `README.md`, agregar sección "## Arquitectura":
  ```markdown
  ## Arquitectura

  El sistema está compuesto por 3 capas:

  ### 1. API REST (FastAPI)
  - Ubicación: `api/app.py`
  - Endpoints: GET /inventory, POST /inventory, PATCH /inventory/{id}, GET /inventory/alerts
  - Almacenamiento: `products.csv`

  ### 2. Agente de IA (Python + Groq)
  - Ubicación: `agent.py`
  - Implementa bucle manual: Observe → Think → Act → Update
  - Conecta a Groq LLM (modelo: mixtral-8x7b-32768)
  - Define 4 herramientas disponibles

  ### 3. Logging
  - Archivo: `conversation_log.csv` (append-only)
  - Registra cada evento: user, agent, tool, timestamp

  ### Estructura de Datos
  ```

  products.csv:
  ```
  id,name,quantity,unit,min_threshold
  1,Café Arábica,50,kg,10
  ...
  ```

  conversation_log.csv:
  ```
  actor,message,tool_call,timestamp
  user,¿Qué hay en inventario?,,2026-12-21T10:30:00
  ...
  ```
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Sección describe las 3 capas
- [ ] Incluye ubicación de archivos clave
- [ ] Muestra ejemplos de CSV

---

### Tarea 6.4: Actualizar `README.md` - Troubleshooting

- [ ] En `README.md`, agregar sección "## Troubleshooting":
  ```markdown
  ## Troubleshooting

  ### Error: "GROQ_API_KEY not found"
  - Verificar que `.env` existe en raíz
  - Verificar que contiene `GROQ_API_KEY=<tu_clave>`
  - Reiniciar agente

  ### Error: "Connection refused" (API)
  - Asegurate que API está ejecutándose: `uv run uvicorn api.app:app --reload`
  - Verificar que está en `http://localhost:8000`

  ### Error: "Product not found" cuando intentas actualizar stock
  - Verificar que el ID del producto es correcto
  - Usar "¿Qué hay en inventario?" para listar IDs

  ### CSV aparece vacío
  - Verificar que `products.csv` existe en raíz
  - Verificar estructura: debe tener encabezados

  ### Agente no responde
  - Verificar conexión a internet (necesaria para Groq)
  - Reiniciar agente
  - Verificar que API está ejecutándose
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Sección Troubleshooting cubre problemas comunes
- [ ] Soluciones son prácticas y verificables

---

### Tarea 6.5: Crear documento `.env.example`

- [ ] Verificar que `.env.example` existe y contiene:
  ```
  GROQ_API_KEY=your_groq_api_key_here
  ```

**✓ Criterios de Verificación**:
- [ ] Archivo `.env.example` existe
- [ ] Es el template para configuración
- [ ] No contiene valores reales

---

### Tarea 6.6: Actualizar `README.md` - Requisitos y Dependencias

- [ ] En `README.md`, agregar sección "## Requisitos":
  ```markdown
  ## Requisitos

  - Python 3.15+
  - uv (gestor de paquetes)
  - Clave API de Groq (obtén una en https://console.groq.com/keys)

  ## Dependencias

  El proyecto usa las siguientes librerías Python:
  - FastAPI >= 0.104.0 (framework web)
  - Uvicorn >= 0.24.0 (servidor ASGI)
  - Groq >= 0.4.0 (cliente LLM)
  - Requests >= 2.31.0 (HTTP client)
  - Python-dotenv >= 1.0.0 (gestión de env vars)

  Todas se instalan automáticamente con `uv sync`.
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Sección Requisitos menciona Python 3.15, uv, y Groq
- [ ] Sección Dependencias lista todas las librerías
- [ ] Incluye versiones mínimas

---

### Tarea 6.7: Agregar sección "Características" al README

- [ ] En `README.md`, agregar sección "## Características":
  ```markdown
  ## Características

  ✨ **Conversación Natural**: Habla con el agente en español
  
  📦 **Gestión de Inventario**: 
  - Consultar stock actual
  - Registrar entradas y salidas
  - Crear nuevos productos
  
  🚨 **Alertas Automáticas**: Recibe notificaciones de bajo stock
  
  💾 **Auditoría Completa**: Todos los eventos se registran en un log
  
  🔄 **Conversación Multi-Turno**: El agente recuerda el contexto
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Sección Características es clara y atractiva
- [ ] Destaca los puntos principales

---

### Tarea 6.8: Verificar que README.md está completo

- [ ] Leer `README.md` completo
- [ ] Verificar que contiene:
  - [ ] Título y descripción ✓
  - [ ] Requisitos ✓
  - [ ] Instalación paso a paso ✓
  - [ ] Uso (cómo ejecutar ambos componentes) ✓
  - [ ] Ejemplos de conversación ✓
  - [ ] Arquitectura ✓
  - [ ] Troubleshooting ✓
  - [ ] Dependencias ✓
  - [ ] Características ✓

**✓ Criterios de Verificación**:
- [ ] README.md es completo y profesional
- [ ] Instrucciones son claras
- [ ] No hay errores ortográficos

---

### Tarea 6.9: Crear archivo `DESARROLLO.md` (opcional, para futuros desarrolladores)

- [ ] Crear archivo `/workspaces/aabarca-python-hello/DESARROLLO.md`
- [ ] Escribir guía para desarrolladores:
  ```markdown
  # Guía de Desarrollo

  ## Estructura del Proyecto

  - `api/app.py`: Aplicación FastAPI con 4 endpoints
  - `agent.py`: Agente de IA con bucle manual
  - `products.csv`: Base de datos de inventario
  - `conversation_log.csv`: Log de eventos

  ## Cómo Extender

  ### Agregar nuevo endpoint a la API
  1. Crear función en `api/app.py`
  2. Usar decorador `@app.get/post/patch/delete`
  3. Implementar lógica
  4. Actualizar CSV si es necesario

  ### Agregar nueva herramienta al agente
  1. Definir tool en array `TOOLS` en `agent.py`
  2. Crear función `call_api_<nombre>`
  3. Agregar caso en `execute_tool_call()`
  4. Probar con `uv run python agent.py`

  ## Testing Manual

  Ver FASE 5 en `specs/agent/tasks.md` para escenarios de testing.
  ```
- [ ] Guardar archivo

**✓ Criterios de Verificación**:
- [ ] Archivo `DESARROLLO.md` existe
- [ ] Contiene guía básica para extender

---

### Tarea 6.10: Integración de Fase 6 - Verificación completa

- [ ] `README.md` actualizado con todas las secciones ✓
- [ ] `.env.example` existe ✓
- [ ] `DESARROLLO.md` creado (opcional) ✓
- [ ] Documentación es clara y profesional ✓
- [ ] Fase 6 completada ✓

**✓ Criterios de Verificación**:
- [ ] README.md es completo y profesional
- [ ] Instrucciones son suficientes para cualquier usuario
- [ ] Proyecto está listo para usar

---

## VERIFICACIÓN FINAL (Después de todas las Fases)

### Checklist Completo del Proyecto

- [ ] **Fase 1 - Preparación**: ✅ Completada
  - [ ] `.env` configurado
  - [ ] `pyproject.toml` actualizado
  - [ ] Dependencias instaladas
  - [ ] `api/` creada

- [ ] **Fase 2 - API REST**: ✅ Completada
  - [ ] 4 endpoints funcionan
  - [ ] `products.csv` prellenado
  - [ ] Validaciones implementadas
  - [ ] Manejo de errores HTTP correcto

- [ ] **Fase 3 - Agente IA**: ✅ Completada
  - [ ] 4 tools definidas
  - [ ] Bucle Observe → Think → Act → Update implementado
  - [ ] Integración con Groq funciona
  - [ ] CLI en español

- [ ] **Fase 4 - Logging**: ✅ Completada
  - [ ] `conversation_log.csv` append-only
  - [ ] 4 campos registrados: actor, message, tool_call, timestamp
  - [ ] Timestamps en ISO 8601

- [ ] **Fase 5 - Integración**: ✅ Completada
  - [ ] 7 escenarios de testing pasados
  - [ ] API + Agente se comunican correctamente
  - [ ] Datos persisten

- [ ] **Fase 6 - Documentación**: ✅ Completada
  - [ ] README.md profesional
  - [ ] Instrucciones claras
  - [ ] Ejemplos incluidos

### Criterios de Éxito Final

✅ **Usuario (Carla) puede**:
1. Iniciar API: `uv run uvicorn api.app:app --reload`
2. Iniciar Agente: `uv run python agent.py`
3. Preguntar: "¿Tenemos suficiente café?"
4. Recibir respuesta basada en datos reales
5. Decir: "Acaban de llegar 20 kg"
6. Ver que se actualiza automáticamente
7. Terminar con "salir" sin errores

✅ **Sistema**:
- Responde en español
- Registra todos los eventos
- Persiste datos en CSV
- No requiere interfaz gráfica
- Funciona como conversación natural

---

**Estado**: Listo para ejecución  
**Tiempo total estimado**: 10-12 horas  
**Dependencias**: Respetar orden de fases (1 → 2 → 3 → 4 → 5 → 6)
