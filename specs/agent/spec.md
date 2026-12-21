# Especificación del Sistema: Agente Conversacional de Inventario

**Fecha**: 2026-12-21  
**Versión**: 1.0  
**Autora del Proyecto**: Carla (tienda de suministros para cafeterías)  
**Responsable de Desarrollo**: [Tu nombre]

---

## 1. VISIÓN GENERAL

Un sistema conversacional basado en IA que permite gestionar el inventario de una pequeña tienda de suministros para cafeterías mediante lenguaje natural. El usuario (Carla) puede:

- **Registrar entradas**: "Acaban de llegar 30 unidades de leche de avena"
- **Registrar salidas**: "Vendimos 12 bolsas de arábica hoy"
- **Consultar estado**: "¿Qué productos están por agotarse?"
- **Gestionar productos**: "Agrega café descafeinado al inventario"

El sistema funciona como una conversación natural (multi-turno) donde el LLM decide qué herramientas (endpoints de API) utilizar para responder cada consulta.

---

## 2. REQUISITOS FUNCIONALES

### 2.1 API REST (FastAPI)

#### 2.1.1 Endpoint: GET /inventory
- **Descripción**: Devuelve la lista completa de productos en inventario
- **Respuesta**: Array de objetos con `id, name, quantity, unit, min_threshold`
- **Código HTTP**: 200 (éxito), 500 (error interno)
- **Ejemplo de respuesta**:
  ```json
  [
    {"id": 1, "name": "Café Arábica", "quantity": 50, "unit": "kg", "min_threshold": 10},
    {"id": 2, "name": "Leche de Avena", "quantity": 30, "unit": "l", "min_threshold": 10}
  ]
  ```

#### 2.1.2 Endpoint: POST /inventory
- **Descripción**: Crea un nuevo producto en el inventario
- **Parámetros**: `name` (str), `quantity` (float), `unit` (str), `min_threshold` (float, opcional, por defecto 10)
- **Respuesta**: Objeto del producto creado con `id` asignado
- **Códigos HTTP**: 201 (creado), 400 (datos inválidos), 409 (producto duplicado), 500 (error)
- **Ejemplo de solicitud**:
  ```json
  {"name": "Té Negro", "quantity": 25, "unit": "kg", "min_threshold": 8}
  ```

#### 2.1.3 Endpoint: PATCH /inventory/{product_id}
- **Descripción**: Actualiza la cantidad de un producto existente usando un delta (positivo = entrada, negativo = salida)
- **Parámetros**: `delta` (float) — puede ser positivo o negativo
- **Respuesta**: Objeto del producto actualizado con nueva cantidad
- **Códigos HTTP**: 200 (actualizado), 400 (delta inválido), 404 (producto no encontrado), 500 (error)
- **Restricción**: La cantidad resultante nunca debe ser negativa
- **Ejemplo de solicitud**:
  ```json
  {"delta": 30}  // Suma 30 unidades (entrada)
  {"delta": -12}  // Resta 12 unidades (salida)
  ```

#### 2.1.4 Endpoint: GET /inventory/alerts
- **Descripción**: Devuelve todos los productos cuya cantidad está por debajo del umbral mínimo configurado
- **Parámetros de consulta**: `threshold` (opcional, float, por defecto usa min_threshold del producto)
- **Respuesta**: Array de productos en alerta
- **Códigos HTTP**: 200 (éxito), 500 (error)
- **Ejemplo de respuesta**:
  ```json
  [
    {"id": 5, "name": "Chocolate en Polvo", "quantity": 2, "unit": "kg", "min_threshold": 5}
  ]
  ```

#### 2.1.5 Almacenamiento de Datos
- **Archivo**: `products.csv` en raíz del proyecto
- **Estructura CSV**:
  ```
  id,name,quantity,unit,min_threshold
  1,Café Arábica,50,kg,10
  2,Leche de Avena,30,l,10
  ```
- **Generación de ID**: Auto-increment simple (máximo actual + 1)
- **Persistencia**: Cambios se guardan inmediatamente en CSV

### 2.2 Agente de IA (Python)

#### 2.2.1 Herramientas (Tools)
El agente define 4 herramientas que el LLM puede invocar:

| Nombre | Descripción | Parámetros | Retorna |
|--------|-------------|-----------|---------|
| `obtener_inventario` | Lista todos los productos | Ninguno | Array de productos |
| `agregar_producto` | Crea nuevo producto | `nombre` (str), `cantidad` (float), `unidad` (str) | Producto creado |
| `actualizar_stock` | Actualiza cantidad de producto | `id_producto` (int), `delta` (float) | Producto actualizado |
| `obtener_alertas` | Productos con bajo stock | Ninguno | Array de productos en alerta |

**Nota**: Los nombres de las herramientas están en español, como lo requiere Carla.

#### 2.2.2 Bucle del Agente
Implementar manualmente el ciclo Observe → Think → Act → Update:

```
1. OBSERVAR
   └─ Leer mensaje del usuario desde terminal

2. PENSAR
   └─ Enviar al LLM (Groq) con:
      - Historial completo de conversación (en memoria)
      - Definiciones de 4 herramientas disponibles
      - Mensaje del usuario actual

3. LLM RESPONDE CON UNO DE DOS ESCENARIOS:
   
   A) Necesita invocar herramienta(s):
      └─ Estructura JSON con tool_calls: 
         [{"nombre": "actualizar_stock", "argumentos": {"id_producto": 1, "delta": 30}}]
   
   B) Respuesta final completada:
      └─ Mensaje de texto para el usuario

4. ACTUAR
   └─ Si hay herramientas pendientes:
      ├─ Iterar sobre cada tool_call
      ├─ Realizar llamada HTTP a endpoint de la API
      ├─ Registrar en conversation_log.csv
      └─ Capturar resultado o error

5. ACTUALIZAR
   └─ Inyectar resultado de herramienta en contexto del LLM
   └─ Volver al paso 2 (el LLM puede decidir si necesita otra herramienta)

6. REPETIR
   └─ Cuando LLM responde sin nuevas herramientas → respuesta final
   └─ Mostrar respuesta al usuario
   └─ Registrar en conversation_log.csv
   └─ Leer siguiente mensaje del usuario (volver a paso 1)
```

#### 2.2.3 Historial de Conversación
- **Ubicación**: En memoria durante la sesión actual
- **Contenido**: Lista de mensajes con estructura: `{"role": "user|assistant", "content": "..."}`
- **Duración**: Persiste mientras la sesión esté activa
- **Terminación**: Usuario escribe `"salir"` para terminar sesión

#### 2.2.4 Interfaz CLI
- **Inicio**: Mensaje de bienvenida en español
- **Loop**: Mostrar prompt `"Tú: "` y leer input del usuario
- **Respuesta**: Mostrar respuesta del agente con prefijo `"Agente: "`
- **Terminación**: Captura comando especial `"salir"` para cerrar sesión
- **Lenguaje**: Todo en español (instrucciones, prompts, respuestas)

#### 2.2.5 Configuración del LLM
- **Proveedor**: Groq
- **Modelo**: `mixtral-8x7b-32768`
- **Autenticación**: Variable de entorno `GROQ_API_KEY`
- **Parámetros**: 
  - `temperature`: 0.7 (coherencia + creatividad)
  - `max_tokens`: 500 (respuestas concisas)
  - `top_p`: 0.9

### 2.3 Logging de Conversación

#### 2.3.1 Archivo: conversation_log.csv
- **Ubicación**: Raíz del proyecto
- **Tipo**: Append-only (solo se agregan filas, nunca se sobreescriben)
- **Encabezados**: `actor,message,tool_call,timestamp`

#### 2.3.2 Estructura de Eventos
Cada evento registra:

| Evento | Actor | Message | Tool_call | Ejemplo |
|--------|-------|---------|-----------|---------|
| Usuario envía mensaje | `user` | Mensaje de Carla | (vacío) | "¿Qué productos están por agotarse?" |
| Agente invoca herramienta | `agent` | Descripción de acción | Nombre de tool | "obtener_alertas" |
| Resultado de herramienta | `tool` | JSON con resultado o error | Nombre de tool | `[{"id": 5, ...}]` |
| Agente responde | `agent` | Respuesta final al usuario | (vacío) | "Tienes 1 producto bajo stock..." |

#### 2.3.3 Formato de Timestamp
- **Formato**: ISO 8601 con zona horaria local
- **Ejemplo**: `2026-12-21T10:30:45.123456+01:00`
- **Librería**: `datetime.datetime.now(datetime.timezone.utc).isoformat()`

---

## 3. RESTRICCIONES

### 3.1 Restricciones Técnicas
- **Sin frameworks de agentes**: NO se permite LangChain, LlamaIndex, AutoGen, etc. El bucle debe ser Python puro.
- **Comunicación API**: Usar librería `requests` estándar de Python
- **LLM API**: Usar cliente oficial de Groq (`groq` package)
- **CSV**: Lectura/escritura con `csv` module estándar, sin pandas

### 3.2 Restricciones de Datos
- **Cantidad nunca negativa**: Si una salida (`delta` negativo) haría cantidad < 0, rechazar con error 400
- **Producto duplicado**: No permitir dos productos con el mismo nombre (case-insensitive)
- **IDs únicos**: Cada producto tiene ID único auto-incrementado

### 3.3 Restricciones de Conversación
- **Lenguaje**: Interfaz, respuestas y herramientas enteramente en español
- **Sesión**: Historial en memoria, se pierde al cerrar (no persistente entre ejecuciones)
- **Multi-turno**: El agente recuerda contexto dentro de una misma sesión

### 3.4 Restricciones de Implementación
- **API debe ejecutarse primero**: El agente requiere que la API esté levantada en `http://localhost:8000`
- **Variables de entorno**: `GROQ_API_KEY` debe estar definida en `.env`

---

## 4. CATÁLOGO INICIAL DE PRODUCTOS

El archivo `products.csv` se prellenará con 7 productos de ejemplo para permitir pruebas inmediatas:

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

**Nota**: El producto 5 (Chocolate en Polvo) ya está por debajo del umbral para pruebas de alertas.

---

## 5. CRITERIOS DE ACEPTACIÓN

### 5.1 API REST
- [ ] ✅ FastAPI se inicia sin errores en `http://localhost:8000`
- [ ] ✅ `GET /inventory` devuelve la lista completa de 7 productos con estructura correcta
- [ ] ✅ `POST /inventory` crea nuevo producto, asigna ID único, persiste en CSV
- [ ] ✅ `PATCH /inventory/{id}` actualiza cantidad, rechaza si quedaría negativa
- [ ] ✅ `GET /inventory/alerts` devuelve solo productos con `quantity < min_threshold`
- [ ] ✅ Todos los endpoints devuelven códigos HTTP apropiados (200, 201, 400, 404, 409, 500)
- [ ] ✅ Mensajes de error descriptivos en caso de fallo

### 5.2 Agente de IA
- [ ] ✅ Agente se inicia correctamente y muestra prompt en español
- [ ] ✅ Lee input del usuario desde terminal sin errores
- [ ] ✅ Conecta a Groq API usando clave de `.env`
- [ ] ✅ Define 4 herramientas correctamente (obtener_inventario, agregar_producto, actualizar_stock, obtener_alertas)
- [ ] ✅ Implementa ciclo Observe → Think → Act → Update manualmente

### 5.3 Bucle de Herramientas
- [ ] ✅ Cuando usuario dice "acaban de llegar 30 de leche", el agente:
  1. Parsea el mensaje
  2. Llama a `obtener_inventario` para identificar el producto
  3. Llama a `actualizar_stock` con delta +30
  4. Responde confirmando la acción
- [ ] ✅ Cuando usuario pregunta "¿qué está por agotarse?", el agente:
  1. Llama a `obtener_alertas`
  2. Responde con lista de productos en alerta
- [ ] ✅ Cuando usuario dice "agrega té matcha", el agente:
  1. Llama a `agregar_producto`
  2. Responde confirmando creación

### 5.4 Logging de Conversación
- [ ] ✅ `conversation_log.csv` se crea en raíz del proyecto
- [ ] ✅ Cada evento (usuario, agent, tool) genera una fila con 4 campos
- [ ] ✅ Timestamps en formato ISO 8601
- [ ] ✅ CSV es append-only (nuevas sesiones agregan filas, no sobrescriben)

### 5.5 Integración End-to-End
- [ ] ✅ Usuario puede tener conversación multi-turno completa sin errores
- [ ] ✅ Las respuestas del agente son contextuales (recuerda mensajes anteriores)
- [ ] ✅ Comando `"salir"` termina la sesión limpiamente
- [ ] ✅ Ambos procesos (API + Agente) pueden ejecutarse simultáneamente

### 5.6 Documentación
- [ ] ✅ README.md incluye instrucciones de instalación paso a paso
- [ ] ✅ README.md documenta cómo iniciar API y Agente
- [ ] ✅ README.md incluye ejemplos de conversaciones esperadas
- [ ] ✅ Archivo `.env.example` incluye template para GROQ_API_KEY

---

## 6. ARQUITECTURA DE CARPETAS

```
aabarca-python-hello/
├── api/
│   ├── __init__.py
│   └── app.py                      # Aplicación FastAPI
├── agent.py                         # Agente de IA con bucle manual
├── products.csv                     # Inventario (prellenado con 7 productos)
├── conversation_log.csv             # Log append-only de eventos
├── .env                             # Variables de entorno (GROQ_API_KEY)
├── .env.example                     # Template para .env
├── pyproject.toml                   # Dependencias (actualizado)
├── main.py                          # Archivo original (no modificar)
├── README.md                        # Documentación (actualizada)
├── learn.json                       # Metadatos (no modificar)
└── plan.md                          # Plan de tareas (crear después)
```

---

## 7. DEPENDENCIAS EXTERNAS

### Python Packages
- `fastapi>=0.104.0` — Framework web
- `uvicorn>=0.24.0` — Servidor ASGI para FastAPI
- `groq>=0.4.0` — Cliente de Groq API
- `requests>=2.31.0` — HTTP client para llamar a la API
- `python-dotenv>=1.0.0` — Cargar variables de `.env`

---

## 8. NOTAS Y ACLARACIONES

1. **Carla es el usuario final**: Todo debe estar en español y ser conversacional.
2. **Sin persistencia de sesiones**: El historial se pierde al cerrar el agente (es normal).
3. **CSV como BD**: No se usa base de datos real; archivos CSV son suficientes para esta escala.
4. **Groq sin herramientas nativas**: Se asume que Groq soporta respuestas JSON con estructura de tool_calls, o usaremos prompt engineering para forzar el formato.
5. **Rutas relativas**: Todos los archivos (CSV, logs) se crean en raíz del proyecto.

---

## 9. DEFINICIONES DE ÉXITO

El proyecto es exitoso cuando Carla puede:

✨ **Lunes por la mañana**:
1. Iniciar el agente
2. Preguntar: "¿Tenemos suficiente café para la semana?"
3. Recibir respuesta basada en datos reales
4. Decir: "Acaban de llegar 20 kg de leche de avena"
5. Que se actualice automáticamente
6. Terminar sesión sin errores

---

**Estado**: Pendiente de aprobación  
**Próximo paso**: Revisar, aprobar, y crear plan.md y tasks.md
