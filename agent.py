import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from groq import Groq


PROJECT_ROOT = Path(__file__).resolve().parent
LOG_FILE = PROJECT_ROOT / "conversation_log.csv"
API_BASE_URL = os.getenv("INVENTORY_API_URL", "http://localhost:8000")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
MAX_TOOL_ROUNDS = 10
LOG_FIELDS = ["actor", "message", "tool_call", "timestamp"]

conversation_history: list[dict[str, Any]] = []

SYSTEM_PROMPT = (
    "Eres un asistente de inventario amable para una tienda de suministros de café. "
    "Ayudas a Carla a consultar y gestionar el inventario. Responde siempre en español. "
    "Usa las herramientas para consultar o modificar datos reales; no afirmes que una "
    "operación se completó si la herramienta devuelve un error. Si falta información, pregunta."
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "obtener_inventario",
            "description": "Obtiene la lista completa de productos en inventario",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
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
                    "unidad": {"type": "string", "description": "Unidad de medida"},
                },
                "required": ["nombre", "cantidad", "unidad"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "actualizar_stock",
            "description": "Actualiza el stock; delta positivo suma y negativo resta",
            "parameters": {
                "type": "object",
                "properties": {
                    "id_producto": {"type": "integer", "description": "ID del producto"},
                    "delta": {"type": "number", "description": "Cambio de cantidad"},
                },
                "required": ["id_producto", "delta"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obtener_alertas",
            "description": "Obtiene productos por debajo de su umbral mínimo",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


def create_groq_client() -> Groq:
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY no está configurada en el archivo .env")
    return Groq(api_key=api_key)


def initialize_log() -> None:
    if not LOG_FILE.exists():
        with LOG_FILE.open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(LOG_FIELDS)


def log_event(actor: str, message: str, tool_call: str = "") -> None:
    initialize_log()
    with LOG_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=LOG_FIELDS)
        writer.writerow(
            {
                "actor": actor,
                "message": message,
                "tool_call": tool_call,
                "timestamp": datetime.now().astimezone().isoformat(),
            }
        )


def _api_request(method: str, path: str, **kwargs: Any) -> Any:
    try:
        response = requests.request(method, f"{API_BASE_URL}{path}", timeout=10, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        detail: Any = str(exc)
        if exc.response is not None:
            try:
                detail = exc.response.json()
            except ValueError:
                detail = exc.response.text or str(exc)
        return {"error": detail}
    except ValueError as exc:
        return {"error": f"La API devolvió una respuesta JSON inválida: {exc}"}


def call_api_get_inventory() -> Any:
    return _api_request("GET", "/inventory")


def call_api_add_product(nombre: str, cantidad: float, unidad: str) -> Any:
    return _api_request(
        "POST",
        "/inventory",
        json={"name": nombre, "quantity": cantidad, "unit": unidad},
    )


def call_api_update_stock(id_producto: int, delta: float) -> Any:
    return _api_request("PATCH", f"/inventory/{id_producto}", json={"delta": delta})


def call_api_get_alerts() -> Any:
    return _api_request("GET", "/inventory/alerts")


def execute_tool_call(tool_name: str, arguments: dict[str, Any]) -> Any:
    print(f"🔧 Ejecutando herramienta: {tool_name}")
    try:
        if tool_name == "obtener_inventario":
            result = call_api_get_inventory()
        elif tool_name == "agregar_producto":
            result = call_api_add_product(
                str(arguments["nombre"]), float(arguments["cantidad"]), str(arguments["unidad"])
            )
        elif tool_name == "actualizar_stock":
            result = call_api_update_stock(int(arguments["id_producto"]), float(arguments["delta"]))
        elif tool_name == "obtener_alertas":
            result = call_api_get_alerts()
        else:
            result = {"error": f"Herramienta desconocida: {tool_name}"}
    except (KeyError, TypeError, ValueError) as exc:
        result = {"error": f"Argumentos inválidos para {tool_name}: {exc}"}

    log_event("tool", json.dumps(result, ensure_ascii=False), tool_name)
    return result


def _request_completion(client: Groq) -> Any:
    return client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}, *conversation_history],
        tools=TOOLS,
        tool_choice="auto",
        temperature=0.7,
        max_tokens=500,
        top_p=0.9,
    ).choices[0].message


def agent_loop(user_message: str, client: Groq | None = None) -> str:
    active_client = client or create_groq_client()
    log_event("user", user_message)
    conversation_history.append({"role": "user", "content": user_message})

    for _ in range(MAX_TOOL_ROUNDS):
        assistant_message = _request_completion(active_client)
        tool_calls = assistant_message.tool_calls or []
        if not tool_calls:
            final_response = assistant_message.content or "No tengo una respuesta en este momento."
            conversation_history.append({"role": "assistant", "content": final_response})
            log_event("agent", final_response)
            return final_response

        serialized_message = assistant_message.model_dump(exclude_none=True)
        conversation_history.append(serialized_message)
        for tool_call in tool_calls:
            try:
                arguments = json.loads(tool_call.function.arguments or "{}")
                result = execute_tool_call(tool_call.function.name, arguments)
            except (json.JSONDecodeError, TypeError) as exc:
                result = {"error": f"No se pudieron interpretar los argumentos: {exc}"}
                log_event("tool", json.dumps(result, ensure_ascii=False), tool_call.function.name)
            conversation_history.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_call.function.name,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

    raise RuntimeError("El agente superó el límite de iteraciones de herramientas")


def main() -> None:
    initialize_log()
    try:
        client = create_groq_client()
    except RuntimeError as exc:
        print(f"Error de configuración: {exc}")
        return

    print("=" * 60)
    print("🤖 BIENVENIDO AL ASISTENTE DE INVENTARIO")
    print("Hola Carla, puedo consultar y gestionar tu inventario.")
    print("Escribe 'salir' para terminar la sesión.")
    print("=" * 60)

    while True:
        try:
            user_input = input("Tú: ").strip()
            if user_input.casefold() == "salir":
                farewell = "Gracias por usar el sistema. ¡Hasta luego, Carla!"
                print(f"Agente: {farewell}")
                log_event("agent", farewell)
                break
            if user_input:
                answer = agent_loop(user_input, client)
                print(f"\nAgente: {answer}\n")
        except KeyboardInterrupt:
            print("\nAgente: Sesión interrumpida. ¡Hasta luego!")
            log_event("agent", "Sesión interrumpida por usuario")
            break
        except Exception as exc:
            message = f"No se pudo completar la solicitud: {exc}"
            print(f"\nAgente: {message}\n")
            log_event("agent", message)


if __name__ == "__main__":
    main()
