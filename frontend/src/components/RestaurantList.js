import React, { useState, useEffect } from 'react';
import { restaurantAPI, locationAPI } from '../api';
import './RestaurantList.css';

function RestaurantList({ userLocation, onSelectRestaurant }) {
  const [restaurants, setRestaurants] = useState([]);
  const [nearbyRestaurants, setNearbyRestaurants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    loadRestaurants();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [userLocation]);

  const loadRestaurants = async () => {
    setLoading(true);
    try {
      if (userLocation) {
        // Get nearby restaurants using location service
        const nearbyData = await locationAPI.getNearbyRestaurants(
          userLocation.latitude,
          userLocation.longitude,
          15 // 15 km radius
        );
        setNearbyRestaurants(nearbyData.restaurants);
      }

      // Get all restaurants
      const allRestaurants = await restaurantAPI.getAllRestaurants();
      setRestaurants(allRestaurants.restaurants || []);
    } catch (err) {
      console.error('Failed to load restaurants:', err);
      // Use mock data if API fails
      setRestaurants(getMockRestaurants());
    } finally {
      setLoading(false);
    }
  };

  const getMockRestaurants = () => [
    {
      id: 'REST_001',
      name: 'Pizza Paradise',
      cuisine: 'Italian, Pizza',
      rating: 4.5,
      distance_km: 2.3,
      estimated_time: 25,
      image: '🍕'
    },
    {
      id: 'REST_002',
      name: 'Biryani House',
      cuisine: 'Indian, Biryani',
      rating: 4.3,
      distance_km: 3.1,
      estimated_time: 30,
      image: '🍛'
    },
    {
      id: 'REST_003',
      name: 'Burger Junction',
      cuisine: 'American, Burgers',
      rating: 4.1,
      distance_km: 1.5,
      estimated_time: 20,
      image: '🍔'
    },
    {
      id: 'REST_004',
      name: 'Sushi Master',
      cuisine: 'Japanese, Sushi',
      rating: 4.6,
      distance_km: 4.2,
      estimated_time: 35,
      image: '🍣'
    },
    {
      id: 'REST_005',
      name: 'Taco Fiesta',
      cuisine: 'Mexican',
      rating: 4.2,
      distance_km: 2.8,
      estimated_time: 28,
      image: '🌮'
    },
    {
      id: 'REST_006',
      name: 'Chinese Wok',
      cuisine: 'Chinese',
      rating: 4.4,
      distance_km: 3.5,
      estimated_time: 32,
      image: '🥡'
    }
  ];

  const filteredRestaurants = restaurants.filter(restaurant =>
    restaurant.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (restaurant.cuisine && restaurant.cuisine.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const displayRestaurants = nearbyRestaurants.length > 0 
    ? nearbyRestaurants 
    : filteredRestaurants;

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Finding best restaurants near you...</p>
      </div>
    );
  }

  return (
    <div className="restaurant-list-container">
      <div className="restaurant-header">
        <h2>🍽️ Restaurants Near You</h2>
        {userLocation && (
          <p className="location-info">
            📍 Delivering to: {userLocation.address}
          </p>
        )}
      </div>

      <div className="search-bar">
        <input
          type="text"
          placeholder="🔍 Search for restaurants or cuisines..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {!userLocation && (
        <div className="warning-banner">
          ⚠️ Select a delivery location to see available restaurants
        </div>
      )}

      <div className="restaurants-grid">
        {displayRestaurants.length > 0 ? (
          displayRestaurants.map(restaurant => (
            <div
              key={restaurant.id || restaurant.restaurant_id}
              className="restaurant-card"
              onClick={() => onSelectRestaurant(restaurant)}
            >
              <div className="restaurant-image">
                <span className="restaurant-emoji">{restaurant.image || '🍽️'}</span>
                <div className="restaurant-rating">
                  ⭐ {restaurant.rating || 4.0}
                </div>
              </div>
              <div className="restaurant-info">
                <h3>{restaurant.name}</h3>
                <p className="cuisine">{restaurant.cuisine}</p>
                <div className="restaurant-meta">
                  <span>📍 {restaurant.distance_km || '2.5'} km</span>
                  <span>🕐 {restaurant.estimated_time || '25'} mins</span>
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="no-restaurants">
            <p>😔 No restaurants found</p>
            <p>Try searching for something else</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default RestaurantList;
