from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from pymongo import MongoClient
from datetime import datetime
import uuid
import os

app = FastAPI(title="Payment Service")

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
payments_collection = db["payments"]

# Models
class PaymentCreate(BaseModel):
    order_id: str
    amount: float
    payment_method: str  # card, cash, upi, wallet
    card_number: Optional[str] = None

class PaymentResponse(BaseModel):
    payment_id: str
    order_id: str
    amount: float
    payment_method: str
    status: str
    transaction_id: str
    created_at: str

# Initialize
def init_db():
    """Initialize database with indexes"""
    payments_collection.create_index("payment_id", unique=True)
    payments_collection.create_index("order_id")
    payments_collection.create_index("transaction_id", unique=True)

@app.on_event("startup")
def startup():
    init_db()

# Routes
@app.get("/")
def root():
    return {"message": "Payment Service", "service": "payment"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "payment-service"}

@app.post("/api/payments", response_model=PaymentResponse, status_code=201)
def process_payment(payment: PaymentCreate):
    """Process a payment (mockup)"""
    payment_id = f"PAY-{str(uuid.uuid4())[:8]}"
    transaction_id = f"TXN-{str(uuid.uuid4())[:12]}"
    
    # Mockup payment processing - always succeeds
    payment_doc = {
        "payment_id": payment_id,
        "order_id": payment.order_id,
        "amount": payment.amount,
        "payment_method": payment.payment_method,
        "status": "completed",
        "transaction_id": transaction_id,
        "created_at": datetime.now().isoformat()
    }
    
    payments_collection.insert_one(payment_doc)
    payment_doc.pop("_id", None)
    
    return payment_doc

@app.get("/api/payments/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: str):
    """Get payment by ID"""
    payment = payments_collection.find_one({"payment_id": payment_id}, {"_id": 0})
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment

@app.get("/api/payments/order/{order_id}")
def get_payment_by_order(order_id: str):
    """Get payment by order ID"""
    payment = payments_collection.find_one({"order_id": order_id}, {"_id": 0})
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found for this order")
    return payment

@app.get("/api/payments")
def get_all_payments():
    """Get all payments"""
    payments = list(payments_collection.find({}, {"_id": 0}).sort("created_at", -1))
    return {"payments": payments, "count": len(payments)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
