import csv
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "products.csv"
FIELDNAMES = ["id", "name", "quantity", "unit", "min_threshold"]

app = FastAPI(title="API Inventario Carla")


class Producto(BaseModel):
    id: int
    name: str
    quantity: float
    unit: str
    min_threshold: float


class ProductoRequest(BaseModel):
    name: str = Field(min_length=1)
    quantity: float = Field(ge=0)
    unit: str = Field(min_length=1)
    min_threshold: float = Field(default=10.0, ge=0)


class UpdateStockRequest(BaseModel):
    delta: float


def read_products() -> list[dict]:
    if not CSV_PATH.exists():
        return []

    try:
        with CSV_PATH.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != FIELDNAMES:
                raise ValueError("Encabezados de CSV inválidos")
            return [
                {
                    "id": int(row["id"]),
                    "name": row["name"],
                    "quantity": float(row["quantity"]),
                    "unit": row["unit"],
                    "min_threshold": float(row["min_threshold"]),
                }
                for row in reader
            ]
    except (OSError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=500, detail=f"No se pudo leer el inventario: {exc}") from exc


def write_products(products: list[dict]) -> None:
    try:
        with CSV_PATH.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(products)
    except OSError as exc:
        raise HTTPException(status_code=500, detail="No se pudo guardar el inventario") from exc


def find_product_by_id(product_id: int) -> dict | None:
    return next((product for product in read_products() if product["id"] == product_id), None)


def find_product_by_name(name: str) -> dict | None:
    normalized_name = name.strip().casefold()
    return next(
        (product for product in read_products() if product["name"].strip().casefold() == normalized_name),
        None,
    )


def get_next_id() -> int:
    return max((product["id"] for product in read_products()), default=0) + 1


@app.get("/")
def read_root() -> dict[str, str]:
    return {"mensaje": "API de Inventario funcionando"}


@app.get("/inventory", response_model=list[Producto])
def get_inventory() -> list[dict]:
    return read_products()


@app.post("/inventory", response_model=Producto, status_code=201)
def create_product(product: ProductoRequest) -> dict:
    products = read_products()
    normalized_name = product.name.strip()
    if any(existing["name"].strip().casefold() == normalized_name.casefold() for existing in products):
        raise HTTPException(status_code=409, detail="Producto ya existe")

    new_product = {
        "id": max((existing["id"] for existing in products), default=0) + 1,
        "name": normalized_name,
        "quantity": product.quantity,
        "unit": product.unit.strip(),
        "min_threshold": product.min_threshold,
    }
    products.append(new_product)
    write_products(products)
    return new_product


@app.patch("/inventory/{product_id}", response_model=Producto)
def update_stock(product_id: int, update: UpdateStockRequest) -> dict:
    products = read_products()
    product = next((item for item in products if item["id"] == product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    new_quantity = product["quantity"] + update.delta
    if new_quantity < 0:
        raise HTTPException(status_code=400, detail="Cantidad no puede ser negativa")

    product["quantity"] = new_quantity
    write_products(products)
    return product


@app.get("/inventory/alerts", response_model=list[Producto])
def get_alerts(threshold: Annotated[float | None, Query(ge=0)] = None) -> list[dict]:
    return [
        product
        for product in read_products()
        if product["quantity"] < (threshold if threshold is not None else product["min_threshold"])
    ]
