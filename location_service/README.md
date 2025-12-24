# Location Service

A mockup location service for the restaurant food ordering platform (like Swiggy).

## Features

- **Add User Locations**: Save multiple delivery addresses for users
- **Distance Calculation**: Calculate distance between user and restaurant (mockup)
- **Nearby Restaurants**: Find restaurants within a specified radius
- **Geocoding**: Convert addresses to coordinates (mockup)
- **Delivery Availability**: Check if restaurant can deliver to user location

## API Endpoints

### 1. Add Location
```
POST /locations
```
Save a new delivery address for a user.

### 2. Get User Locations
```
GET /locations/{user_id}
```
Retrieve all saved addresses for a user.

### 3. Calculate Distance
```
POST /distance?user_lat=12.9716&user_lon=77.5946&restaurant_lat=12.9800&restaurant_lon=77.6000
```
Calculate distance and estimated delivery time.

### 4. Nearby Restaurants
```
GET /nearby-restaurants?latitude=12.9716&longitude=77.5946&radius_km=10
```
Find restaurants near a location.

### 5. Geocode Address
```
GET /geocode?address=MG Road, Bangalore
```
Convert address to coordinates.

## Running Locally

```bash
pip install -r requirements.txt
python main.py
```

Service runs on port 8006.

## Docker

```bash
docker build -t location-service .
docker run -p 8006:8006 location-service
```

## Note

This is a mockup service. In production:
- Use Google Maps API / Mapbox for real geocoding
- Implement Haversine formula for accurate distance
- Add caching for frequently accessed locations
- Integrate with real restaurant database
