# Plan de Implementación: Agente Conversacional de Inventario

**Fecha**: 2026-12-21  
**Versión**: 1.0  
**Estado**: En desarrollo  
**Referencia**: Ver [specs/agent/spec.md](specs/agent/spec.md)

---

## 1. ARQUITECTURA GENERAL

### 1.1 Componentes del Sistema

El sistema está dividido en 3 capas independientes que se comunican mediante HTTP/JSON:

```
┌─────────────────────────────────────────────────────────────┐
│                    USUARIO (CARLA)                          │
│                 (Terminal/Interfaz CLI)                     │
└────────────────────┬────────────────────────────────────────┘
                     │ Entrada/Salida de texto
                     ▼
┌─────────────────────────────────────────────────────────────┐
│          AGENTE DE IA (agent.py)                            │
│  - Bucle Observe → Think → Act → Update                     │
│  - Mantiene historial de conversación en memoria            │
│  - Define 4 herramientas (tools)                            │
│  - Conecta a Groq LLM                                       │
│  - Registra eventos en conversation_log.csv                 │
└────────────────────┬────────────────────────────────────────┘
                     │ Llamadas HTTP REST
                     │ (requests library)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│          API REST (api/app.py)                              │
│  - FastAPI + Uvicorn                                        │
│  - 4 endpoints: GET, POST, PATCH, GET /alerts              │
│  - Gestiona products.csv                                    │
│  - Manejo de errores y validación                           │
└────────────────────┬────────────────────────────────────────┘
                     │ Lectura/Escritura
                     ▼
┌─────────────────────────────────────────────────────────────┐
│          ALMACENAMIENTO (CSV)                               │
│  - products.csv: Inventario                                 │
│  - conversation_log.csv: Historial de eventos               │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 Flujo de Datos: Caso de Uso Completo

**Escenario**: Carla dice "Acaban de llegar 30 unidades de leche de avena"

```
1. OBSERVAR (agent.py)
   └─ Leer input: "Acaban de llegar 30 unidades de leche de avena"
   └─ Registrar en memory: {"role": "user", "content": "..."}

2. PENSAR (agent.py → Groq LLM)
   └─ Enviar a Groq con:
      ├─ Sistema prompt en español
      ├─ Definiciones de 4 tools disponibles
      ├─ Historial completo de conversación
      └─ Mensaje del usuario
   
3. LLM RESPONDE
   └─ "Necesito actualizar stock de leche de avena"
   └─ Tool call: {"nombre": "actualizar_stock", 
                   "argumentos": {"id_producto": 2, "delta": 30}}

4. ACTUAR (agent.py)
   └─ Parsear respuesta del LLM
   └─ Ejecutar tool call:
      ├─ GET http://localhost:8000/inventory (obtener ID de leche)
      └─ PATCH http://localhost:8000/inventory/2 (actualizar delta +30)
   └─ Registrar en conversation_log.csv:
      ├─ actor: "agent"
      ├─ message: "actualizar_stock"
      ├─ tool_call: "actualizar_stock"
      └─ timestamp: ISO 8601

5. ACTUALIZAR (agent.py)
   └─ Recibir resultado: {"id": 2, "quantity": 60, "name": "Leche de Avena"}
   └─ Inyectar en contexto del LLM
   └─ Enviar nuevamente a Groq con resultado

6. RESPUESTA FINAL (Groq LLM)
   └─ "He registrado 30 unidades de leche de avena. Ahora tienes 60 en stock."
   └─ No hay más tool calls

7. RETORNAR (agent.py)
   └─ Mostrar respuesta al usuario
   └─ Registrar en conversation_log.csv:
      ├─ actor: "agent"
      ├─ message: "He registrado 30 unidades..."
      └─ tool_call: (vacío)
   └─ Volver a paso 1 para siguiente mensaje
```

---

## 2. DECISIONES TÉCNICAS

### 2.1 Stack de Tecnologías

| Componente | Tecnología | Razón |
|------------|-----------|-------|
| **Framework Web** | FastAPI | Moderno, tipado (Pydantic), excelente para APIs REST |
| **Servidor Web** | Uvicorn | ASGI compatible con FastAPI, ligero |
| **LLM API** | Groq (mixtral-8x7b-32768) | Rápido, disponible en tier gratuito, soporta herramientas |
| **HTTP Client** | requests | Estándar, simple, confiable |
| **Gestión de env** | python-dotenv | Estándar para manejar variables de entorno |
| **CSV** | Librería `csv` estándar | No requiere dependencias, suficiente para esta escala |
| **Lenguaje** | Python 3.15 | Ya configurado en pyproject.toml |

### 2.2 Patrones de Diseño

#### 2.2.1 Bucle del Agente (Agent Loop Pattern)
- Implementación manual sin frameworks (LangChain prohibido)
- Ciclo iterativo: Observe → Think → Act → Update → Repeat
- Historial en memoria (lista de dicts con estructura OpenAI-compatible)
- Permite múltiples iteraciones por mensaje (agent puede llamar varias tools)

#### 2.2.2 CSV como Base de Datos
- **Ventajas**: Simple, sin dependencias, fácil de auditar, funciona bien para bajo volumen
- **Desventajas**: No es escalable, sin transacciones, lectura/escritura completa
- **Estrategia**: Leer CSV completo en inicio, escribir completo en cada cambio
- **Consistencia**: Escritura atómica en archivo (Python maneja bien esto)

#### 2.2.3 Logging Append-Only
- Cada sesión agrega filas a `conversation_log.csv`
- Nunca sobrescribe datos anteriores
- Permite auditoría completa de todas las interacciones
- Formato: actor, message, tool_call, timestamp (ISO 8601)

### 2.3 Decisiones de API

#### 2.3.1 Gestión de IDs de Productos
- **Estrategia**: Auto-increment simple
  - Leer CSV
  - Encontrar max(id)
  - Nuevo ID = max(id) + 1
  - Escribir CSV completo
- **Alternativa rechazada**: UUID (más complejo, no es necesario)

#### 2.3.2 Validaciones en API
- **Producto duplicado**: Buscar por nombre (case-insensitive)
  - Retornar 409 Conflict si existe
- **Cantidad negativa**: Validar que `current + delta >= 0`
  - Retornar 400 Bad Request si falla
- **Producto no encontrado**: ID no existe
  - Retornar 404 Not Found

#### 2.3.3 Respuestas JSON
- Estructura consistente: `{"id": int, "name": str, "quantity": float, "unit": str, "min_threshold": float}`
- Errores: `{"error": str, "detail": str, "status": int}`
- Arrays: Siempre array, nunca null

### 2.4 Decisiones del Agente

#### 2.4.1 Interacción con LLM (Groq)

**Opción elegida**: Usar parámetro `tools` de Groq API con format JSON

```python
# Definición de tool para Groq
tool = {
    "type": "function",
    "function": {
        "name": "actualizar_stock",
        "description": "Actualiza la cantidad de un producto en el inventario",
        "parameters": {
            "type": "object",
            "properties": {
                "id_producto": {"type": "integer", "description": "ID del producto"},
                "delta": {"type": "number", "description": "Cambio en cantidad (+ entrada, - salida)"}
            },
            "required": ["id_producto", "delta"]
        }
    }
}
```

**Parámetros de llamada a Groq**:
- `model`: "mixtral-8x7b-32768"
- `messages`: Historial en formato OpenAI
- `tools`: Array de 4 herramientas disponibles
- `temperature`: 0.7 (balance coherencia/creatividad)
- `max_tokens`: 500 (respuestas concisas)
- `top_p`: 0.9

#### 2.4.2 Parsing de Respuestas del LLM

Groq puede responder con dos tipos:

1. **Tool Call**:
   ```json
   {
     "content": "...",
     "tool_calls": [
       {
         "id": "call_xxx",
         "type": "function",
         "function": {
           "name": "actualizar_stock",
           "arguments": "{\"id_producto\": 2, \"delta\": 30}"
         }
       }
     ]
   }
   ```

2. **Respuesta Final**:
   ```json
   {
     "content": "He registrado 30 unidades de leche de avena...",
     "tool_calls": null
   }
   ```

#### 2.4.3 Historial de Conversación (In-Memory)

Estructura compatible con OpenAI:
```python
conversation_history = [
    {"role": "user", "content": "¿Qué hay en inventario?"},
    {"role": "assistant", "content": "Obteniendo inventario...", "tool_calls": [...]},
    {"role": "user", "content": "...resultado de tool..."},
    {"role": "assistant", "content": "Tienes 50 kg de Café..."}
]
```

**Duración**: Solo en sesión actual (se pierde al cerrar)

#### 2.4.4 Manejo de Errores en Tools

Si la API retorna error (ej: 404, 400):
- Capturar excepción HTTP
- Incluir error en contexto del LLM
- Permitir que el LLM intente new strategy o explique el error al usuario

### 2.5 Decisiones de Interfaz

#### 2.5.1 CLI del Agente
```
Bienvenida a tu asistente de inventario. Escribe "salir" para terminar.

Tú: ¿Qué productos están bajo stock?
Agente: [aquí la respuesta]

Tú: salir
Gracias por usar el sistema. ¡Hasta luego!
```

#### 2.5.2 Lenguaje
- Interfaz: Español
- Prompts de sistema: Español
- Nombres de tools: Español (como requisita Carla)
- Logs: Timestamps en ISO 8601, mensajes en español

---

## 3. ESTRUCTURA DE CARPETAS Y ARCHIVOS

```
aabarca-python-hello/
│
├── api/                                    # Componente API
│   ├── __init__.py                         # Marca como paquete Python
│   └── app.py                              # Aplicación FastAPI (200-250 líneas)
│
├── agent.py                                # Agente de IA (300-400 líneas)
│
├── products.csv                            # Inventario (prellenado con 7 productos)
│
├── conversation_log.csv                    # Log append-only (creado en 1ª ejecución)
│
├── .env                                    # Variables de entorno (NO versionado)
├── .env.example                            # Template para .env
│
├── pyproject.toml                          # Dependencias (actualizado)
│
├── README.md                               # Documentación (actualizada)
├── README.es.md                            # Documentación en español (opcional)
│
├── specs/
│   └── agent/
│       └── spec.md                         # Especificación (este archivo)
│
├── plan.md                                 # Plan de implementación (nuevo, este archivo)
├── tasks.md                                # Tareas desglosadas (crear después)
│
├── main.py                                 # Archivo original (sin modificar)
├── learn.json                              # Metadatos (sin modificar)
└── .git/                                   # Repositorio Git
```

---

## 4. FASES DE IMPLEMENTACIÓN

### Fase 1: Preparación (1-2 horas)
**Objetivo**: Configurar entorno y dependencias

- [ ] Actualizar `pyproject.toml` con nuevas dependencias
- [ ] Ejecutar `uv sync` para instalar packages
- [ ] Crear `.env` con `GROQ_API_KEY` (usuario debe proporcionar)
- [ ] Crear `.env.example` con template
- [ ] Crear carpeta `api/` con `__init__.py`

**Dependencias a agregar**:
- `fastapi>=0.104.0`
- `uvicorn>=0.24.0`
- `groq>=0.4.0`
- `requests>=2.31.0`
- `python-dotenv>=1.0.0`

### Fase 2: API REST (2-3 horas)
**Objetivo**: Implementar servidor FastAPI con 4 endpoints

- [ ] Crear `api/app.py` con estructura FastAPI base
- [ ] Implementar funciones de gestión de CSV:
  - Leer CSV
  - Escribir CSV
  - Encontrar producto por ID/nombre
  - Generar nuevo ID
- [ ] Implementar endpoint `GET /inventory`
- [ ] Implementar endpoint `POST /inventory`
- [ ] Implementar endpoint `PATCH /inventory/{product_id}`
- [ ] Implementar endpoint `GET /inventory/alerts`
- [ ] Crear `products.csv` prellenado con 7 productos
- [ ] Validaciones y manejo de errores

**Validaciones críticas**:
- Cantidad nunca negativa
- Producto duplicado (case-insensitive)
- Tipos de datos correctos

### Fase 3: Agente de IA (3-4 horas)
**Objetivo**: Implementar bucle manual del agente con integración a Groq

- [ ] Crear `agent.py` con estructura básica
- [ ] Cargar `GROQ_API_KEY` desde `.env`
- [ ] Implementar funciones de utilidad:
  - Inicializar historial de conversación
  - Registrar evento en log
  - Hacer llamadas HTTP a API
- [ ] Definir 4 herramientas (tools) en formato Groq:
  - `obtener_inventario`
  - `agregar_producto`
  - `actualizar_stock`
  - `obtener_alertas`
- [ ] Implementar bucle del agente:
  - **Observe**: Leer input del usuario
  - **Think**: Enviar a Groq con tools
  - **Act**: Ejecutar tool calls a la API
  - **Update**: Inyectar resultados en historial
  - **Repeat**: Volver a pensar si hay más tools
- [ ] Interfaz CLI con prompt en español
- [ ] Manejo de comando especial "salir"

**Configuración de Groq**:
```python
temperature = 0.7
max_tokens = 500
top_p = 0.9
model = "mixtral-8x7b-32768"
```

### Fase 4: Logging de Conversación (1 hora)
**Objetivo**: Implementar append-only logging en CSV

- [ ] Crear función `log_event()` en agent.py
- [ ] Registrar eventos con 4 campos:
  - `actor`: "user" | "agent" | "tool"
  - `message`: contenido del evento
  - `tool_call`: nombre de herramienta (si aplica)
  - `timestamp`: ISO 8601
- [ ] Crear `conversation_log.csv` en 1ª ejecución
- [ ] Verificar append-only (nunca sobrescribir)

### Fase 5: Integración y Testing (2 horas)
**Objetivo**: Validar que API y Agente funcionan juntos

- [ ] Iniciar API en terminal 1: `uv run uvicorn api.app:app --reload`
- [ ] Iniciar Agente en terminal 2: `uv run agent.py`
- [ ] Prueba 1: Consultar inventario
- [ ] Prueba 2: Registrar entrada de stock
- [ ] Prueba 3: Registrar salida de stock
- [ ] Prueba 4: Consultar alertas
- [ ] Prueba 5: Crear nuevo producto
- [ ] Verificar `products.csv` actualizado
- [ ] Verificar `conversation_log.csv` con eventos

### Fase 6: Documentación (1 hora)
**Objetivo**: Actualizar README con instrucciones

- [ ] Instrucciones de instalación
- [ ] Cómo obtener clave API de Groq
- [ ] Cómo configurar `.env`
- [ ] Cómo ejecutar API
- [ ] Cómo ejecutar Agente
- [ ] Ejemplos de conversaciones esperadas
- [ ] Troubleshooting común

---

## 5. DECISIONES SOBRE GROQ Y TOOL CALLING

### 5.1 ¿Por qué Groq?

✅ **Ventajas**:
- Rápido (inference en tiempo real)
- Disponible en tier gratuito
- Soporta `tools` parameter (función de llamada de herramientas)
- Modelo `mixtral-8x7b` es potente y bien documentado
- API compatible con OpenAI (fácil de integrar)

### 5.2 ¿Cómo funciona Tool Calling en Groq?

Groq soporta el parámetro `tools` en la API, similar a OpenAI:

```python
response = client.chat.completions.create(
    model="mixtral-8x7b-32768",
    messages=conversation_history,
    tools=tools_definitions,  # Array de herramientas
    tool_choice="auto"  # Dejar que Groq elija si necesita tools
)
```

La respuesta puede contener:
- `message.content`: Texto de respuesta
- `message.tool_calls`: Array de llamadas a herramientas (si aplica)

### 5.3 Fallback si Groq no soporta tools

Si Groq no soporta `tools` parameter (poco probable), alternativa:

**Usar prompt engineering para forzar JSON**:
```
Cuando necesites invocar una herramienta, responde EXACTAMENTE en este formato JSON:
{
  "accion": "actualizar_stock",
  "id_producto": 2,
  "delta": 30
}

Si NO necesitas herramientas, responde con tu respuesta normal.
```

Luego parsear la respuesta:
```python
try:
    tool_call = json.loads(response.content)
    # Es un tool call
except:
    # Es respuesta normal
```

---

## 6. CONSIDERACIONES DE SEGURIDAD

### 6.1 Variables de Entorno
- `GROQ_API_KEY` NUNCA debe estar en código
- Usar `.env` (incluido en `.gitignore`)
- Incluir `.env.example` como template

### 6.2 Validación de Input
- Sanitizar inputs de usuario (aunque LLM es intermediario)
- Validar delta en PATCH (no confiar ciegamente en LLM)
- Tipos de datos en CSV (convertir a float/int)

### 6.3 Manejo de Errores
- Capturar excepciones de Groq API
- Capturar excepciones de HTTP calls
- Nunca exponer stack traces completos al usuario
- Registrar errores en log

---

## 7. LIMITACIONES Y TRADE-OFFS

| Limitación | Razón | Mitigation |
|-----------|-------|-----------|
| CSV no escalable | Requisito de simpleza | Si crece a 1000+ productos, migrar a BD real |
| Historial en memoria | Sesión no persiste | Normal; Carla puede iniciar nueva sesión |
| Sin transacciones | CSV no soporta | Riesgo bajo en uso single-user |
| Groq depende de internet | Requisito de LLM | Fallar con gracia si sin conexión |
| Leer CSV completo cada vez | No optimizado | Aceptable para <100 productos |

---

## 8. PLAN DE PRUEBAS (Manual)

Después de Fase 5, ejecutar estos escenarios:

| # | Acción | Entrada | Salida Esperada |
|---|--------|---------|-----------------|
| 1 | Consultar inventario | "¿Qué hay en stock?" | Lista de 7 productos |
| 2 | Registrar entrada | "Acaban de llegar 20 kg de café" | Cantidad de café sube de 50 a 70 |
| 3 | Registrar salida | "Vendimos 5 kg de té" | Cantidad de té baja de 25 a 20 |
| 4 | Ver alertas | "¿Qué está por agotarse?" | Chocolate (2 kg) aparece en alerta |
| 5 | Crear producto | "Agrega pimienta negra" | Nuevo producto creado con ID 8 |
| 6 | Conversación multi-turno | Pregunta 1 → Pregunta 2 (refencia a anterior) | Agente recuerda contexto |
| 7 | Terminar sesión | "salir" | Cierre limpio, log guardado |

---

## 9. PUNTO DE ENTRADA PRINCIPAL

**Para ejecutar el sistema**:

```bash
# Terminal 1: Iniciar API
uv run uvicorn api.app:app --reload

# Terminal 2: Iniciar Agente
uv run agent.py
```

La API debe estar levantada ANTES de iniciar el agente.

---

## 10. PRÓXIMOS PASOS

1. ✅ Especificación completada (spec.md)
2. ✅ Plan completado (plan.md - este archivo)
3. ⏳ **SIGUIENTE**: Crear `tasks.md` con tareas desglosadas y ejecutables
4. ⏳ Implementar Fase 1-6 siguiendo `tasks.md`

---

**Estado**: Listo para desglose de tareas  
**Responsable**: Desarrollador  
**Fecha de inicio recomendada**: Inmediata
