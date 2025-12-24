from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import httpx
import uuid

app = FastAPI(title="Order Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MENU_SERVICE_URL = "http://localhost:8001"

orders_db = {}

class OrderItem(BaseModel):
    menu_item_id: str
    quantity: int
    price: float

class Order(BaseModel):
    customer_name: str
    customer_email: str
    customer_phone: str
    items: List[OrderItem]
    delivery_address: str
    special_instructions: Optional[str] = None

class OrderResponse(BaseModel):
    order_id: str
    customer_name: str
    customer_email: str
    customer_phone: str
    items: List[OrderItem]
    delivery_address: str
    special_instructions: Optional[str]
    total_amount: float
    status: str
    created_at: str

@app.get("/")
async def root():
    return {"message": "Order Service API", "service": "backend1"}

@app.post("/api/orders", response_model=OrderResponse)
async def create_order(order: Order):
    """Create a new order"""
    try:
        async with httpx.AsyncClient() as client:
            for item in order.items:
                try:
                    response = await client.get(f"{MENU_SERVICE_URL}/api/menu/{item.menu_item_id}")
                    if response.status_code != 200:
                        raise HTTPException(status_code=404, detail=f"Menu item {item.menu_item_id} not found")
                except httpx.RequestError:
                    raise HTTPException(status_code=503, detail="Menu service unavailable")
        
        # Create order
        order_id = str(uuid.uuid4())
        total_amount = sum(item.price * item.quantity for item in order.items)
        
        order_data = {
            "order_id": order_id,
            "customer_name": order.customer_name,
            "customer_email": order.customer_email,
            "customer_phone": order.customer_phone,
            "items": [item.dict() for item in order.items],
            "delivery_address": order.delivery_address,
            "special_instructions": order.special_instructions,
            "total_amount": total_amount,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        orders_db[order_id] = order_data
        
        return OrderResponse(**order_data)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/orders", response_model=List[OrderResponse])
async def get_all_orders():
    """Get all orders"""
    return [OrderResponse(**order) for order in orders_db.values()]

@app.get("/api/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str):
    """Get a specific order by ID"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return OrderResponse(**orders_db[order_id])

@app.put("/api/orders/{order_id}/status")
async def update_order_status(order_id: str, status: str):
    """Update order status"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    valid_statuses = ["pending", "confirmed", "preparing", "out_for_delivery", "delivered", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    orders_db[order_id]["status"] = status
    
    return {"message": "Order status updated", "order_id": order_id, "status": status}

@app.delete("/api/orders/{order_id}")
async def cancel_order(order_id: str):
    """Cancel an order"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    orders_db[order_id]["status"] = "cancelled"
    
    return {"message": "Order cancelled", "order_id": order_id}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "order-service"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
