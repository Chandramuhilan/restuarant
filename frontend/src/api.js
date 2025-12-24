import axios from 'axios';

// API Gateway URL - Single entry point for all microservices
const API_GATEWAY_URL = process.env.REACT_APP_API_GATEWAY_URL || 'http://localhost:8000';

// Menu Service APIs (through API Gateway)
export const menuAPI = {
  getAllMenuItems: async (category = null) => {
    const url = category 
      ? `${API_GATEWAY_URL}/api/menu?category=${category}`
      : `${API_GATEWAY_URL}/api/menu`;
    const response = await axios.get(url);
    return response.data;
  },

  getMenuItem: async (itemId) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/menu/${itemId}`);
    return response.data;
  },

  getCategories: async () => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/categories`);
    return response.data;
  }
};

// Order Service APIs (through API Gateway)
export const orderAPI = {
  createOrder: async (orderData) => {
    const response = await axios.post(`${API_GATEWAY_URL}/api/orders`, orderData);
    return response.data;
  },

  getAllOrders: async () => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/orders`);
    return response.data;
  },

  getOrder: async (orderId) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/orders/${orderId}`);
    return response.data;
  },

  updateOrderStatus: async (orderId, status) => {
    const response = await axios.put(
      `${API_GATEWAY_URL}/api/orders/${orderId}/status?status=${status}`
    );
    return response.data;
  },

  cancelOrder: async (orderId) => {
    const response = await axios.delete(`${API_GATEWAY_URL}/api/orders/${orderId}`);
    return response.data;
  }
};

// Auth Service APIs (through API Gateway)
export const authAPI = {
  register: async (userData) => {
    const response = await axios.post(`${API_GATEWAY_URL}/api/auth/register`, userData);
    return response.data;
  },

  login: async (email, password) => {
    const response = await axios.post(`${API_GATEWAY_URL}/api/auth/login`, {
      email,
      password
    });
    return response.data;
  },

  getCurrentUser: async (token) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/auth/me`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
  },

  updateUser: async (userId, userData, token) => {
    const response = await axios.put(
      `${API_GATEWAY_URL}/api/users/${userId}`,
      userData,
      { headers: { Authorization: `Bearer ${token}` } }
    );
    return response.data;
  }
};

// Restaurant Service APIs (through API Gateway)
export const restaurantAPI = {
  getAllRestaurants: async () => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/restaurants`);
    return response.data;
  },

  getRestaurant: async (restaurantId) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/restaurants/${restaurantId}`);
    return response.data;
  }
};

// Location Service APIs (through API Gateway)
export const locationAPI = {
  addLocation: async (locationData) => {
    const response = await axios.post(`${API_GATEWAY_URL}/api/locations`, locationData);
    return response.data;
  },

  getUserLocations: async (userId) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/locations/${userId}`);
    return response.data;
  },

  deleteLocation: async (locationId) => {
    const response = await axios.delete(`${API_GATEWAY_URL}/api/locations/${locationId}`);
    return response.data;
  },

  calculateDistance: async (userLat, userLon, restaurantLat, restaurantLon) => {
    const response = await axios.post(
      `${API_GATEWAY_URL}/api/distance?user_lat=${userLat}&user_lon=${userLon}&restaurant_lat=${restaurantLat}&restaurant_lon=${restaurantLon}`
    );
    return response.data;
  },

  getNearbyRestaurants: async (latitude, longitude, radiusKm = 10) => {
    const response = await axios.get(
      `${API_GATEWAY_URL}/api/nearby-restaurants?latitude=${latitude}&longitude=${longitude}&radius_km=${radiusKm}`
    );
    return response.data;
  },

  geocodeAddress: async (address) => {
    const response = await axios.get(
      `${API_GATEWAY_URL}/api/geocode?address=${encodeURIComponent(address)}`
    );
    return response.data;
  }
};

// Payment Service APIs (through API Gateway)
export const paymentAPI = {
  processPayment: async (paymentData) => {
    const response = await axios.post(`${API_GATEWAY_URL}/api/payments`, paymentData);
    return response.data;
  },

  getPayment: async (paymentId) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/payments/${paymentId}`);
    return response.data;
  },

  getPaymentByOrder: async (orderId) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/payments/${orderId}`);
    return response.data;
  }
};

// Delivery Service APIs (through API Gateway)
export const deliveryAPI = {
  createDelivery: async (deliveryData) => {
    const response = await axios.post(`${API_GATEWAY_URL}/api/deliveries`, deliveryData);
    return response.data;
  },

  getDeliveryByOrder: async (orderId) => {
    const response = await axios.get(`${API_GATEWAY_URL}/api/deliveries/order/${orderId}`);
    return response.data;
  },

  updateDeliveryStatus: async (deliveryId, status) => {
    const response = await axios.put(`${API_GATEWAY_URL}/api/deliveries/${deliveryId}/status?status=${status}`);
    return response.data;
  }
};
