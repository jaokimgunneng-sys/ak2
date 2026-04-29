from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import datetime
from decimal import Decimal

from backend.services.inventory_service import get_all_products, get_product_by_id
from backend.services.order_service import get_all_orders, get_order_summary
from backend.services.customer_service import get_all_customers

app = FastAPI(title="Varehus API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def serialize(obj):
    if isinstance(obj, dict):
        return {k: serialize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [serialize(i) for i in obj]
    if isinstance(obj, (datetime.date, datetime.datetime)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    return obj

@app.get("/")
def index():
    return {"api": "Varehus REST API", "docs": "http://localhost:5000/docs"}

@app.get("/inventory")
def inventory():
    return serialize(get_all_products())

@app.get("/inventory/{vnr}")
def inventory_item(vnr: str):
    item = get_product_by_id(vnr)
    if not item:
        raise HTTPException(status_code=404, detail=f"Vare '{vnr}' ikke funnet.")
    return serialize(item)

@app.get("/orders")
def orders():
    return serialize(get_all_orders())

@app.get("/orders/{ordrenr}")
def order_detail(ordrenr: int):
    summary = get_order_summary(ordrenr)
    if not summary:
        raise HTTPException(status_code=404, detail=f"Ordre {ordrenr} ikke funnet.")
    return serialize(summary)

@app.get("/customers")
def customers():
    return serialize(get_all_customers())