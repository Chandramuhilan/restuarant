from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from pymongo import MongoClient
from datetime import datetime
import uuid
import os

app = FastAPI(title="Order Service")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGODB_URI)
db = client["restaurant_db"]
orders_collection = db["orders"]

# Models
class OrderItem(BaseModel):
    item_id: str
    name: str
    quantity: int
    price: float

class OrderCreate(BaseModel):
    user_id: str
    restaurant_id: str = "rest-001"
    items: List[OrderItem]
    delivery_address: str
    special_instructions: Optional[str] = None

class OrderResponse(BaseModel):
    order_id: str
    user_id: str
    restaurant_id: str
    items: List[OrderItem]
    delivery_address: str
    special_instructions: Optional[str]
    subtotal: float
    delivery_fee: float
    tax: float
    total_amount: float
    status: str
    payment_status: str
    created_at: str
    updated_at: str

# Initialize
def init_db():
    """Initialize database with indexes"""
    orders_collection.create_index("order_id", unique=True)
    orders_collection.create_index("user_id")
    orders_collection.create_index("status")

@app.on_event("startup")
def startup():
    init_db()

# Routes
@app.get("/")
def root():
    return {"message": "Order Service", "service": "order_service"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "order-service"}

@app.post("/api/orders", response_model=OrderResponse, status_code=201)
def create_order(order: OrderCreate):
    """Create a new order"""
    order_id = f"ORD-{str(uuid.uuid4())[:8]}"
    
    # Calculate amounts
    subtotal = sum(item.price * item.quantity for item in order.items)
    delivery_fee = 5.0 if subtotal < 50 else 0.0
    tax = subtotal * 0.1
    total_amount = subtotal + delivery_fee + tax
    
    order_doc = {
        "order_id": order_id,
        "user_id": order.user_id,
        "restaurant_id": order.restaurant_id,
        "items": [item.dict() for item in order.items],
        "delivery_address": order.delivery_address,
        "special_instructions": order.special_instructions,
        "subtotal": round(subtotal, 2),
        "delivery_fee": delivery_fee,
        "tax": round(tax, 2),
        "total_amount": round(total_amount, 2),
        "status": "pending",
        "payment_status": "pending",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    orders_collection.insert_one(order_doc)
    order_doc.pop("_id", None)
    
    return order_doc

@app.get("/api/orders")
def get_orders(user_id: Optional[str] = None, status: Optional[str] = None):
    """Get all orders with optional filters"""
    query = {}
    if user_id:
        query["user_id"] = user_id
    if status:
        query["status"] = status
    
    orders = list(orders_collection.find(query, {"_id": 0}).sort("created_at", -1))
    return {"orders": orders, "count": len(orders)}

@app.get("/api/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: str):
    """Get order by ID"""
    order = orders_collection.find_one({"order_id": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.put("/api/orders/{order_id}/status")
def update_order_status(order_id: str, status: str):
    """Update order status"""
    valid_statuses = ["pending", "confirmed", "preparing", "ready", "picked_up", "delivered", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    result = orders_collection.update_one(
        {"order_id": order_id},
        {"$set": {"status": status, "updated_at": datetime.now().isoformat()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_collection.find_one({"order_id": order_id}, {"_id": 0})
    return order

@app.put("/api/orders/{order_id}/payment")
def update_payment_status(order_id: str, payment_status: str):
    """Update payment status"""
    valid_statuses = ["pending", "processing", "completed", "failed", "refunded"]
    if payment_status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid payment status")
    
    result = orders_collection.update_one(
        {"order_id": order_id},
        {"$set": {"payment_status": payment_status, "updated_at": datetime.now().isoformat()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_collection.find_one({"order_id": order_id}, {"_id": 0})
    return order

@app.delete("/api/orders/{order_id}")
def cancel_order(order_id: str):
    """Cancel an order"""
    order = orders_collection.find_one({"order_id": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order["status"] in ["delivered", "cancelled"]:
        raise HTTPException(status_code=400, detail="Cannot cancel this order")
    
    orders_collection.update_one(
        {"order_id": order_id},
        {"$set": {"status": "cancelled", "updated_at": datetime.now().isoformat()}}
    )
    
    return {"message": "Order cancelled successfully", "order_id": order_id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
