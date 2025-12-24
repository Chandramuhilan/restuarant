from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from pymongo import MongoClient
from datetime import datetime
import os

app = FastAPI(title="Location Service")

# MongoDB
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGODB_URI)
db = client["restaurant_db"]
locations_collection = db["locations"]

# Models
class Location(BaseModel):
    user_id: str
    address: str
    latitude: float
    longitude: float
    city: str
    pincode: str
    landmark: Optional[str] = None
    address_type: str = "home"  # home, work, other

class LocationResponse(BaseModel):
    location_id: str
    user_id: str
    address: str
    latitude: float
    longitude: float
    city: str
    pincode: str
    landmark: Optional[str]
    address_type: str
    created_at: str

class DistanceResponse(BaseModel):
    distance_km: float
    estimated_time_minutes: int
    available_for_delivery: bool

# Initialize
def init_db():
    """Initialize database with indexes"""
    locations_collection.create_index("location_id", unique=True)
    locations_collection.create_index("user_id")

@app.on_event("startup")
def startup():
    init_db()

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate approximate distance between two coordinates (mockup)"""
    distance = ((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2) ** 0.5
    distance_km = distance * 111  # 1 degree ≈ 111 km
    return round(distance_km, 2)

# Routes
@app.get("/")
def read_root():
    return {
        "service": "Location Service",
        "status": "running",
        "endpoints": ["/locations", "/locations/{user_id}", "/distance", "/nearby-restaurants"]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "location-service"}

@app.post("/locations", response_model=LocationResponse)
def add_location(location: Location):
    """Add a new location for a user"""
    # Count existing locations for location_id
    count = locations_collection.count_documents({})
    location_id = f"LOC_{count + 1:04d}"
    
    location_doc = {
        "location_id": location_id,
        "user_id": location.user_id,
        "address": location.address,
        "latitude": location.latitude,
        "longitude": location.longitude,
        "city": location.city,
        "pincode": location.pincode,
        "landmark": location.landmark,
        "address_type": location.address_type,
        "created_at": datetime.now().isoformat()
    }
    
    locations_collection.insert_one(location_doc)
    location_doc.pop("_id", None)
    
    return location_doc

@app.get("/locations/{user_id}", response_model=List[LocationResponse])
def get_user_locations(user_id: str):
    """Get all locations for a specific user"""
    user_locations = list(locations_collection.find({"user_id": user_id}, {"_id": 0}))
    
    if not user_locations:
        raise HTTPException(status_code=404, detail="No locations found for this user")
    
    return user_locations

@app.get("/locations")
def get_all_locations():
    """Get all locations (admin endpoint)"""
    locations = list(locations_collection.find({}, {"_id": 0}))
    return {"locations": locations, "count": len(locations)}

@app.delete("/locations/{location_id}")
def delete_location(location_id: str):
    """Delete a location"""
    result = locations_collection.delete_one({"location_id": location_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Location not found")
    
    return {"message": "Location deleted successfully"}

@app.post("/distance", response_model=DistanceResponse)
def calculate_delivery_distance(
    user_lat: float,
    user_lon: float,
    restaurant_lat: float,
    restaurant_lon: float
):
    """Calculate distance and estimated delivery time between user and restaurant"""
    distance_km = calculate_distance(user_lat, user_lon, restaurant_lat, restaurant_lon)
    
    # Mockup delivery time calculation: assume 3 km/10 min average
    estimated_time = int((distance_km / 3) * 10) + 15  # Add 15 min prep time
    
    # Check if delivery is available (mockup: within 15 km)
    available = distance_km <= 15
    
    return {
        "distance_km": distance_km,
        "estimated_time_minutes": estimated_time,
        "available_for_delivery": available
    }

@app.get("/nearby-restaurants")
def get_nearby_restaurants(latitude: float, longitude: float, radius_km: float = 10):
    """Get restaurants within a certain radius (mockup with sample data)"""
    # Mockup restaurant data
    mock_restaurants = [
        {"restaurant_id": "REST_001", "name": "Pizza Palace", "latitude": latitude + 0.01, 
         "longitude": longitude + 0.01, "city": "Bangalore", "rating": 4.5, "cuisine": ["Italian", "Pizza"]},
        {"restaurant_id": "REST_002", "name": "Biryani House", "latitude": latitude + 0.02, 
         "longitude": longitude - 0.01, "city": "Bangalore", "rating": 4.3, "cuisine": ["Indian", "Biryani"]},
        {"restaurant_id": "REST_003", "name": "Burger Junction", "latitude": latitude - 0.01, 
         "longitude": longitude + 0.02, "city": "Bangalore", "rating": 4.1, "cuisine": ["American", "Burgers"]},
    ]
    
    # Calculate distance for each restaurant
    nearby = []
    for restaurant in mock_restaurants:
        distance = calculate_distance(latitude, longitude, restaurant["latitude"], restaurant["longitude"])
        if distance <= radius_km:
            restaurant["distance_km"] = distance
            nearby.append(restaurant)
    
    nearby.sort(key=lambda x: x["distance_km"])
    
    return {"user_location": {"latitude": latitude, "longitude": longitude}, 
            "radius_km": radius_km, "restaurants": nearby, "count": len(nearby)}

@app.get("/geocode")
def geocode_address(address: str):
    """Convert address to coordinates (mockup)"""
    city_coords = {
        "bangalore": {"latitude": 12.9716, "longitude": 77.5946},
        "mumbai": {"latitude": 19.0760, "longitude": 72.8777},
        "delhi": {"latitude": 28.7041, "longitude": 77.1025},
        "hyderabad": {"latitude": 17.3850, "longitude": 78.4867},
        "chennai": {"latitude": 13.0827, "longitude": 80.2707}
    }
    
    address_lower = address.lower()
    for city, coords in city_coords.items():
        if city in address_lower:
            return {"address": address, "latitude": coords["latitude"], 
                    "longitude": coords["longitude"], "city": city.title()}
    
    # Default mockup location
    return {"address": address, "latitude": 12.9716, "longitude": 77.5946, 
            "city": "Unknown", "note": "Using default coordinates (mockup)"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
