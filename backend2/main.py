from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import httpx

app = FastAPI(title="Menu Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ORDER_SERVICE_URL = "http://localhost:8000"

menu_db = {
    "1": {
        "id": "1",
        "name": "Margherita Pizza",
        "description": "Classic pizza with tomato sauce, mozzarella, and basil",
        "price": 12.99,
        "category": "Pizza",
        "image_url": "https://via.placeholder.com/300x200?text=Margherita+Pizza",
        "available": True
    },
    "2": {
        "id": "2",
        "name": "Pepperoni Pizza",
        "description": "Pizza topped with pepperoni and mozzarella cheese",
        "price": 14.99,
        "category": "Pizza",
        "image_url": "https://via.placeholder.com/300x200?text=Pepperoni+Pizza",
        "available": True
    },
    "3": {
        "id": "3",
        "name": "Caesar Salad",
        "description": "Fresh romaine lettuce with Caesar dressing and croutons",
        "price": 8.99,
        "category": "Salad",
        "image_url": "https://via.placeholder.com/300x200?text=Caesar+Salad",
        "available": True
    },
    "4": {
        "id": "4",
        "name": "Chicken Burger",
        "description": "Grilled chicken burger with lettuce, tomato, and mayo",
        "price": 10.99,
        "category": "Burger",
        "image_url": "https://via.placeholder.com/300x200?text=Chicken+Burger",
        "available": True
    },
    "5": {
        "id": "5",
        "name": "Pasta Carbonara",
        "description": "Creamy pasta with bacon, eggs, and parmesan cheese",
        "price": 13.99,
        "category": "Pasta",
        "image_url": "https://via.placeholder.com/300x200?text=Pasta+Carbonara",
        "available": True
    },
    "6": {
        "id": "6",
        "name": "Chocolate Cake",
        "description": "Rich chocolate cake with chocolate frosting",
        "price": 6.99,
        "category": "Dessert",
        "image_url": "https://via.placeholder.com/300x200?text=Chocolate+Cake",
        "available": True
    }
}

class MenuItem(BaseModel):
    name: str
    description: str
    price: float
    category: str
    image_url: Optional[str] = None
    available: bool = True

class MenuItemResponse(BaseModel):
    id: str
    name: str
    description: str
    price: float
    category: str
    image_url: Optional[str] = None
    available: bool

@app.get("/")
async def root():
    return {"message": "Menu Service API", "service": "backend2"}

@app.get("/api/menu", response_model=List[MenuItemResponse])
async def get_all_menu_items(category: Optional[str] = None):
    """Get all menu items, optionally filtered by category"""
    menu_items = list(menu_db.values())
    
    if category:
        menu_items = [item for item in menu_items if item["category"].lower() == category.lower()]
    
    return [MenuItemResponse(**item) for item in menu_items]

@app.get("/api/menu/{item_id}", response_model=MenuItemResponse)
async def get_menu_item(item_id: str):
    """Get a specific menu item by ID"""
    if item_id not in menu_db:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    return MenuItemResponse(**menu_db[item_id])

@app.post("/api/menu", response_model=MenuItemResponse)
async def create_menu_item(item: MenuItem):
    """Create a new menu item"""
    new_id = str(len(menu_db) + 1)
    
    item_data = {
        "id": new_id,
        **item.dict()
    }
    
    menu_db[new_id] = item_data
    
    return MenuItemResponse(**item_data)

@app.put("/api/menu/{item_id}", response_model=MenuItemResponse)
async def update_menu_item(item_id: str, item: MenuItem):
    """Update an existing menu item"""
    if item_id not in menu_db:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    item_data = {
        "id": item_id,
        **item.dict()
    }
    
    menu_db[item_id] = item_data
    
    return MenuItemResponse(**item_data)

@app.delete("/api/menu/{item_id}")
async def delete_menu_item(item_id: str):
    """Delete a menu item"""
    if item_id not in menu_db:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    del menu_db[item_id]
    
    return {"message": "Menu item deleted", "item_id": item_id}

@app.get("/api/categories")
async def get_categories():
    """Get all available categories"""
    categories = list(set(item["category"] for item in menu_db.values()))
    return {"categories": categories}

@app.get("/api/menu/{item_id}/orders")
async def get_menu_item_orders(item_id: str):
    """Get all orders containing this menu item (calls Backend1)"""
    if item_id not in menu_db:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{ORDER_SERVICE_URL}/api/orders")
            
            if response.status_code == 200:
                all_orders = response.json()

                filtered_orders = [
                    order for order in all_orders
                    if any(item["menu_item_id"] == item_id for item in order["items"])
                ]
                return {"menu_item_id": item_id, "orders": filtered_orders, "count": len(filtered_orders)}
            else:
                raise HTTPException(status_code=503, detail="Order service unavailable")
    
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Order service unavailable")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "menu-service"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
