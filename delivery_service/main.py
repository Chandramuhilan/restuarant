from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from pymongo import MongoClient
from datetime import datetime
import uuid
import os

app = FastAPI(title="Delivery Service")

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
deliveries_collection = db["deliveries"]
drivers_collection = db["drivers"]

# Models
class DeliveryCreate(BaseModel):
    order_id: str
    pickup_address: str
    delivery_address: str
    customer_phone: str

class DeliveryResponse(BaseModel):
    delivery_id: str
    order_id: str
    driver_id: Optional[str]
    pickup_address: str
    delivery_address: str
    customer_phone: str
    status: str
    estimated_time: int
    created_at: str
    updated_at: str

class Driver(BaseModel):
    name: str
    phone: str
    vehicle_type: str
    vehicle_number: str

# Initialize
def init_db():
    """Initialize database with indexes"""
    deliveries_collection.create_index("delivery_id", unique=True)
    deliveries_collection.create_index("order_id", unique=True)
    drivers_collection.create_index("driver_id", unique=True)
    
    # Add sample drivers if empty
    if drivers_collection.count_documents({}) == 0:
        sample_drivers = [
            {
                "driver_id": f"DRV-{i:03d}",
                "name": f"Driver {i}",
                "phone": f"555-010{i}",
                "vehicle_type": "Bike" if i % 2 == 0 else "Car",
                "vehicle_number": f"DL-{i:02d}-XX-{1000+i}",
                "is_available": True,
                "rating": 4.5,
                "created_at": datetime.now().isoformat()
            }
            for i in range(1, 6)
        ]
        drivers_collection.insert_many(sample_drivers)

@app.on_event("startup")
def startup():
    init_db()

# Routes
@app.get("/")
def root():
    return {"message": "Delivery Service", "service": "delivery"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "delivery-service"}

@app.post("/api/deliveries", response_model=DeliveryResponse, status_code=201)
def create_delivery(delivery: DeliveryCreate):
    """Create a new delivery"""
    delivery_id = f"DEL-{str(uuid.uuid4())[:8]}"
    
    # Assign available driver
    driver = drivers_collection.find_one({"is_available": True})
    driver_id = driver["driver_id"] if driver else None
    
    if driver_id:
        drivers_collection.update_one(
            {"driver_id": driver_id},
            {"$set": {"is_available": False}}
        )
    
    delivery_doc = {
        "delivery_id": delivery_id,
        "order_id": delivery.order_id,
        "driver_id": driver_id,
        "pickup_address": delivery.pickup_address,
        "delivery_address": delivery.delivery_address,
        "customer_phone": delivery.customer_phone,
        "status": "assigned" if driver_id else "pending",
        "estimated_time": 30,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    deliveries_collection.insert_one(delivery_doc)
    delivery_doc.pop("_id", None)
    
    return delivery_doc

@app.get("/api/deliveries/{delivery_id}", response_model=DeliveryResponse)
def get_delivery(delivery_id: str):
    """Get delivery by ID"""
    delivery = deliveries_collection.find_one({"delivery_id": delivery_id}, {"_id": 0})
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return delivery

@app.get("/api/deliveries/order/{order_id}")
def get_delivery_by_order(order_id: str):
    """Get delivery by order ID"""
    delivery = deliveries_collection.find_one({"order_id": order_id}, {"_id": 0})
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found for this order")
    return delivery

@app.put("/api/deliveries/{delivery_id}/status")
def update_delivery_status(delivery_id: str, status: str):
    """Update delivery status"""
    valid_statuses = ["pending", "assigned", "picked_up", "in_transit", "delivered", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    delivery = deliveries_collection.find_one({"delivery_id": delivery_id})
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    # If delivered, make driver available again
    if status == "delivered" and delivery.get("driver_id"):
        drivers_collection.update_one(
            {"driver_id": delivery["driver_id"]},
            {"$set": {"is_available": True}}
        )
    
    deliveries_collection.update_one(
        {"delivery_id": delivery_id},
        {"$set": {"status": status, "updated_at": datetime.now().isoformat()}}
    )
    
    updated_delivery = deliveries_collection.find_one({"delivery_id": delivery_id}, {"_id": 0})
    return updated_delivery

@app.get("/api/drivers")
def get_drivers():
    """Get all drivers"""
    drivers = list(drivers_collection.find({}, {"_id": 0}))
    return {"drivers": drivers, "count": len(drivers)}

@app.get("/api/drivers/{driver_id}")
def get_driver(driver_id: str):
    """Get driver by ID"""
    driver = drivers_collection.find_one({"driver_id": driver_id}, {"_id": 0})
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    return driver

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
