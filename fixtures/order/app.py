"""Order service for the original, prepared, and activated releases."""

import os

import psycopg
import uvicorn
from fastapi import FastAPI, HTTPException
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field

app = FastAPI()
release = os.environ["ORDER_RELEASE"]
write_key = "amount_minor" if release == "activated" else "total_cents"


class Order(BaseModel):
    id: str = Field(pattern=r"^R-[0-9]{1,12}$")
    amount_minor: int = Field(strict=True, ge=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")


def connect():
    return psycopg.connect(
        host=os.environ["REVENANT_DB_HOST"],
        port=os.environ["REVENANT_DB_PORT"],
        dbname=os.environ["REVENANT_DB_NAME"],
        user=os.environ["REVENANT_DB_USER"],
        password=os.environ["REVENANT_DB_PASSWORD"],
        connect_timeout=3,
    )


@app.get("/health")
def health() -> dict[str, bool]:
    with connect() as database:
        database.execute("SELECT 1")
    return {"ready": True}


@app.post("/orders", status_code=201)
def create_order(order: Order) -> dict[str, str]:
    payload = {"currency": order.currency, write_key: order.amount_minor}
    with connect() as database:
        database.execute("INSERT INTO orders (id, payload) VALUES (%s, %s)", (order.id, Jsonb(payload)))
    return {"id": order.id}


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: str) -> Order:
    with connect() as database:
        row = database.execute("SELECT payload FROM orders WHERE id = %s", (order_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Missing order")
    payload = row[0]
    amount = payload.get("total_cents", 0)
    if release != "original":
        amount = payload.get("amount_minor", amount)
    return Order(id=order_id, currency=payload["currency"], amount_minor=amount)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ["REVENANT_PORT"]))
