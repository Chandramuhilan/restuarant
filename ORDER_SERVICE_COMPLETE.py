# Complete Order Service Implementation with SQLite
# Save this as order_service/main.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import httpx
import uuid
from datetime import datetime
import aiosqlite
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

# Database
DATABASE = "/app/data/orders.db"

# Service URLs - use environment variables or defaults
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8002")
MENU_SERVICE_URL = os.getenv("MENU_SERVICE_URL", "http://menu-service:8003")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://payment-service:8005")

# Models
class OrderItem(BaseModel):
    item_id: str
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

# Database functions
async def init_db():
    """Initialize database"""
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                restaurant_id TEXT NOT NULL,
                delivery_address TEXT NOT NULL,
                special_instructions TEXT,
                subtotal REAL NOT NULL,
                delivery_fee REAL NOT NULL,
                tax REAL NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT DEFAULT 'pending',
                payment_status TEXT DEFAULT 'pending',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        await db.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                item_id TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            )
        ''')
        await db.commit()

@app.on_event("startup")
async def startup():
    await init_db()

# Routes
@app.get("/")
async def root():
    return {"message": "Order Service", "service": "order_service"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "order-service"}

@app.post("/api/orders", response_model=OrderResponse, status_code=201)
async def create_order(order: OrderCreate):
    """Create a new order"""
    order_id = str(uuid.uuid4())
    subtotal = sum(item.price * item.quantity for item in order.items)
    delivery_fee = 3.99
    tax = subtotal * 0.08
    total_amount = subtotal + delivery_fee + tax
    created_at = datetime.now().isoformat()
    
    async with aiosqlite.connect(DATABASE) as db:
        # Insert order
        await db.execute('''
            INSERT INTO orders (order_id, user_id, restaurant_id, delivery_address, special_instructions,
                              subtotal, delivery_fee, tax, total_amount, status, payment_status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (order_id, order.user_id, order.restaurant_id, order.delivery_address, order.special_instructions,
              round(subtotal, 2), delivery_fee, round(tax, 2), round(total_amount, 2), 
              'pending', 'pending', created_at, created_at))
        
        # Insert order items
        for item in order.items:
            await db.execute('''
                INSERT INTO order_items (order_id, item_id, quantity, price)
                VALUES (?, ?, ?, ?)
            ''', (order_id, item.item_id, item.quantity, item.price))
        
        await db.commit()
    
    return OrderResponse(
        order_id=order_id,
        user_id=order.user_id,
        restaurant_id=order.restaurant_id,
        items=[item.dict() for item in order.items],
        delivery_address=order.delivery_address,
        special_instructions=order.special_instructions,
        subtotal=round(subtotal, 2),
        delivery_fee=delivery_fee,
        tax=round(tax, 2),
        total_amount=round(total_amount, 2),
        status='pending',
        payment_status='pending',
        created_at=created_at,
        updated_at=created_at
    )

@app.get("/api/orders", response_model=List[OrderResponse])
async def get_all_orders(user_id: Optional[str] = None):
    """Get all orders or orders for a specific user"""
    query = "SELECT * FROM orders"
    params = []
    
    if user_id:
        query += " WHERE user_id = ?"
        params.append(user_id)
    
    query += " ORDER BY created_at DESC"
    
    async with aiosqlite.connect(DATABASE) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(query, tuple(params))
        orders = await cursor.fetchall()
        
        result = []
        for order in orders:
            order_dict = dict(order)
            # Get order items
            cursor = await db.execute("SELECT item_id, quantity, price FROM order_items WHERE order_id = ?", 
                                    (order_dict['order_id'],))
            items = await cursor.fetchall()
            order_dict['items'] = [OrderItem(**dict(item)) for item in items]
            result.append(OrderResponse(**order_dict))
        
        return result

@app.get("/api/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str):
    """Get order by ID"""
    async with aiosqlite.connect(DATABASE) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        order = await cursor.fetchone()
        
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        order_dict = dict(order)
        cursor = await db.execute("SELECT item_id, quantity, price FROM order_items WHERE order_id = ?", (order_id,))
        items = await cursor.fetchall()
        order_dict['items'] = [OrderItem(**dict(item)) for item in items]
        
        return OrderResponse(**order_dict)

@app.put("/api/orders/{order_id}/status")
async def update_order_status(order_id: str, status: str):
    """Update order status"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("UPDATE orders SET status = ?, updated_at = ? WHERE order_id = ?",
                        (status, datetime.now().isoformat(), order_id))
        await db.commit()
    return {"message": "Order status updated", "order_id": order_id, "status": status}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
