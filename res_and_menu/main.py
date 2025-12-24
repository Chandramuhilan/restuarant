from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from pymongo import MongoClient
from datetime import datetime
import uuid
import os

app = FastAPI(title="Restaurant & Menu Service")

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
restaurants_collection = db["restaurants"]
menu_items_collection = db["menu_items"]

# Models
class Restaurant(BaseModel):
    name: str
    address: str
    cuisine: str
    rating: float = 4.0
    phone: str
    opening_hours: str = "9:00 AM - 11:00 PM"

class RestaurantResponse(BaseModel):
    restaurant_id: str
    name: str
    address: str
    cuisine: str
    rating: float
    phone: str
    opening_hours: str
    created_at: str

class MenuItem(BaseModel):
    name: str
    description: str
    price: float
    category: str
    restaurant_id: str = "rest-001"
    is_available: bool = True
    image_url: Optional[str] = None

class MenuItemResponse(BaseModel):
    item_id: str
    name: str
    description: str
    price: float
    category: str
    restaurant_id: str
    is_available: bool
    image_url: Optional[str]
    created_at: str

# Initialize
def init_db():
    """Initialize database with indexes"""
    restaurants_collection.create_index("restaurant_id", unique=True)
    menu_items_collection.create_index("item_id", unique=True)
    menu_items_collection.create_index("restaurant_id")
    menu_items_collection.create_index("category")
    
    # Add sample data if empty
    if restaurants_collection.count_documents({}) == 0:
        sample_restaurant = {
            "restaurant_id": "rest-001",
            "name": "Default Restaurant",
            "address": "123 Main St",
            "cuisine": "Multi-cuisine",
            "rating": 4.5,
            "phone": "123-456-7890",
            "opening_hours": "9:00 AM - 11:00 PM",
            "created_at": datetime.now().isoformat()
        }
        restaurants_collection.insert_one(sample_restaurant)
    
    if menu_items_collection.count_documents({}) == 0:
        sample_items = [
            {
                "item_id": f"item-{i:03d}",
                "name": item["name"],
                "description": item["description"],
                "price": item["price"],
                "category": item["category"],
                "restaurant_id": "rest-001",
                "is_available": True,
                "image_url": None,
                "created_at": datetime.now().isoformat()
            }
            for i, item in enumerate([
                {"name": "Margherita Pizza", "description": "Classic tomato and mozzarella", "price": 12.99, "category": "Pizza"},
                {"name": "Chicken Biryani", "description": "Aromatic rice with spiced chicken", "price": 15.99, "category": "Indian"},
                {"name": "Cheeseburger", "description": "Juicy beef patty with cheese", "price": 10.99, "category": "Burgers"},
                {"name": "Caesar Salad", "description": "Fresh romaine with caesar dressing", "price": 8.99, "category": "Salads"},
                {"name": "Pad Thai", "description": "Stir-fried rice noodles", "price": 13.99, "category": "Asian"},
            ], 1)
        ]
        menu_items_collection.insert_many(sample_items)

@app.on_event("startup")
def startup():
    init_db()

# Routes
@app.get("/")
def root():
    return {"message": "Restaurant & Menu Service", "service": "res_and_menu"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "menu-service"}

# Restaurant endpoints
@app.get("/api/restaurants")
def get_restaurants():
    """Get all restaurants"""
    restaurants = list(restaurants_collection.find({}, {"_id": 0}))
    return {"restaurants": restaurants, "count": len(restaurants)}

@app.get("/api/restaurants/{restaurant_id}")
def get_restaurant(restaurant_id: str):
    """Get restaurant by ID"""
    restaurant = restaurants_collection.find_one({"restaurant_id": restaurant_id}, {"_id": 0})
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@app.post("/api/restaurants", response_model=RestaurantResponse, status_code=201)
def create_restaurant(restaurant: Restaurant):
    """Create a new restaurant"""
    restaurant_id = f"rest-{str(uuid.uuid4())[:8]}"
    restaurant_doc = {
        "restaurant_id": restaurant_id,
        **restaurant.dict(),
        "created_at": datetime.now().isoformat()
    }
    restaurants_collection.insert_one(restaurant_doc)
    restaurant_doc.pop("_id", None)
    return restaurant_doc

# Menu endpoints
@app.get("/api/menu")
def get_menu(category: Optional[str] = None, restaurant_id: Optional[str] = None):
    """Get menu items with optional filters"""
    query = {}
    if category:
        query["category"] = category
    if restaurant_id:
        query["restaurant_id"] = restaurant_id
    
    items = list(menu_items_collection.find(query, {"_id": 0}))
    return {"items": items, "count": len(items)}

@app.get("/api/menu/{item_id}")
def get_menu_item(item_id: str):
    """Get menu item by ID"""
    item = menu_items_collection.find_one({"item_id": item_id}, {"_id": 0})
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item

@app.post("/api/menu", response_model=MenuItemResponse, status_code=201)
def create_menu_item(item: MenuItem):
    """Create a new menu item"""
    item_id = f"item-{str(uuid.uuid4())[:8]}"
    item_doc = {
        "item_id": item_id,
        **item.dict(),
        "created_at": datetime.now().isoformat()
    }
    menu_items_collection.insert_one(item_doc)
    item_doc.pop("_id", None)
    return item_doc

@app.put("/api/menu/{item_id}")
def update_menu_item(item_id: str, item: MenuItem):
    """Update menu item"""
    result = menu_items_collection.update_one(
        {"item_id": item_id},
        {"$set": item.dict()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    updated_item = menu_items_collection.find_one({"item_id": item_id}, {"_id": 0})
    return updated_item

@app.delete("/api/menu/{item_id}")
def delete_menu_item(item_id: str):
    """Delete menu item"""
    result = menu_items_collection.delete_one({"item_id": item_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return {"message": "Item deleted successfully"}

@app.get("/api/categories")
def get_categories():
    """Get all unique categories"""
    categories = menu_items_collection.distinct("category")
    return {"categories": categories}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
