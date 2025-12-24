import React, { useState, useEffect } from 'react';
import './App.css';
import MenuList from './components/MenuList';
import Cart from './components/Cart';
import OrderForm from './components/OrderForm';
import OrderHistory from './components/OrderHistory';
import Login from './components/Login';
import Register from './components/Register';
import LocationSelector from './components/LocationSelector';
import RestaurantList from './components/RestaurantList';

function App() {
  const [activeTab, setActiveTab] = useState('restaurants');
  const [cart, setCart] = useState([]);
  const [showOrderForm, setShowOrderForm] = useState(false);
  const [user, setUser] = useState(null);
  const [authView, setAuthView] = useState('login'); // 'login' or 'register'
  const [selectedLocation, setSelectedLocation] = useState(null);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);
  const [showLocationSelector, setShowLocationSelector] = useState(false)

  useEffect(() => {
    // Check if user is logged in
    const token = localStorage.getItem('token');
    const savedUser = localStorage.getItem('user');
    if (token && savedUser) {
      setUser(JSON.parse(savedUser));
    }
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleRegister = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
    setCart([]);
    setSelectedLocation(null);
    setSelectedRestaurant(null);
    setActiveTab('restaurants');
  };

  const handleLocationSelect = (location) => {
    setSelectedLocation(location);
    setShowLocationSelector(false);
  };

  const handleRestaurantSelect = (restaurant) => {
    setSelectedRestaurant(restaurant);
    setActiveTab('menu');
  };

  const addToCart = (menuItem) => {
    const existingItem = cart.find(item => item.id === menuItem.id);
    
    if (existingItem) {
      setCart(cart.map(item =>
        item.id === menuItem.id
          ? { ...item, quantity: item.quantity + 1 }
          : item
      ));
    } else {
      setCart([...cart, { ...menuItem, quantity: 1 }]);
    }
  };

  const removeFromCart = (itemId) => {
    setCart(cart.filter(item => item.id !== itemId));
  };

  const updateQuantity = (itemId, quantity) => {
    if (quantity <= 0) {
      removeFromCart(itemId);
    } else {
      setCart(cart.map(item =>
        item.id === itemId ? { ...item, quantity } : item
      ));
    }
  };

  const clearCart = () => {
    setCart([]);
  };

  const handleCheckout = () => {
    setShowOrderForm(true);
  };

  const handleOrderComplete = () => {
    setShowOrderForm(false);
    clearCart();
    setActiveTab('orders');
  };

  // If not logged in, show auth screens
  if (!user) {
    if (authView === 'login') {
      return <Login onLogin={handleLogin} onSwitchToRegister={() => setAuthView('register')} />;
    } else {
      return <Register onRegister={handleRegister} onSwitchToLogin={() => setAuthView('login')} />;
    }
  }

  return (
    <div className="App">
      <header className="app-header">
        <div className="header-content">
          <h1>🍽️ FoodSwift</h1>
          <div className="location-display" onClick={() => setShowLocationSelector(true)}>
            <span>📍 {selectedLocation ? selectedLocation.address : 'Select Location'}</span>
          </div>
          <div className="user-info">
            <span>👤 {user.full_name || user.email}</span>
            <button onClick={handleLogout} className="logout-btn">Logout</button>
          </div>
        </div>
      </header>

      <nav className="navigation">
        <button
          className={activeTab === 'restaurants' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => setActiveTab('restaurants')}
        >
          🏪 Restaurants
        </button>
        <button
          className={activeTab === 'menu' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => setActiveTab('menu')}
          disabled={!selectedRestaurant}
        >
          📋 Menu
        </button>
        <button
          className={activeTab === 'orders' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => setActiveTab('orders')}
        >
          📦 My Orders
        </button>
        <button
          className={activeTab === 'cart' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => setActiveTab('cart')}
        >
          🛒 Cart ({cart.reduce((sum, item) => sum + item.quantity, 0)})
        </button>
      </nav>

      <div className="content-container">
        {activeTab === 'restaurants' && (
          <RestaurantList 
            userLocation={selectedLocation}
            onSelectRestaurant={handleRestaurantSelect}
          />
        )}

        {activeTab === 'menu' && selectedRestaurant && (
          <div className="menu-page">
            <div className="restaurant-header">
              <h2>{selectedRestaurant.name}</h2>
              <p>{selectedRestaurant.cuisine} • {selectedRestaurant.rating} ⭐</p>
            </div>
            <MenuList onAddToCart={addToCart} restaurantId={selectedRestaurant.id} />
          </div>
        )}

        {activeTab === 'cart' && (
          <div className="cart-page">
            <Cart
              cart={cart}
              onRemove={removeFromCart}
              onUpdateQuantity={updateQuantity}
              onCheckout={handleCheckout}
            />
          </div>
        )}

        {activeTab === 'orders' && (
          <div className="orders-page">
            <OrderHistory />
          </div>
        )}
      </div>

      {showLocationSelector && (
        <LocationSelector
          userId={user.user_id || user.id}
          onSelectLocation={handleLocationSelect}
          onClose={() => setShowLocationSelector(false)}
        />
      )}

      {showOrderForm && (
        <OrderForm
          cart={cart}
          restaurant={selectedRestaurant}
          deliveryLocation={selectedLocation}
          onClose={() => setShowOrderForm(false)}
          onOrderComplete={handleOrderComplete}
        />
      )}
    </div>
  );
}

export default App;
