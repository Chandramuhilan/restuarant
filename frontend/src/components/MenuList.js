import React, { useState, useEffect } from 'react';
import { menuAPI } from '../api';
import './MenuList.css';

function MenuList({ onAddToCart }) {
  const [menuItems, setMenuItems] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchMenuItems = async () => {
    try {
      setLoading(true);
      const data = await menuAPI.getAllMenuItems(selectedCategory);
      console.log('Fetched menu items:', data);
      console.log('First item is_available:', data[0]?.is_available, typeof data[0]?.is_available);
      setMenuItems(data);
      setError(null);
    } catch (err) {
      setError('Failed to load menu items. Please make sure the API Gateway is running.');
      console.error('Error fetching menu:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMenuItems();
    fetchCategories();
  }, [selectedCategory]); // eslint-disable-line react-hooks/exhaustive-deps

  const fetchCategories = async () => {
    try {
      const data = await menuAPI.getCategories();
      setCategories(data.categories);
    } catch (err) {
      console.error('Error fetching categories:', err);
    }
  };

  if (loading) {
    return <div className="loading">Loading menu...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  return (
    <div className="menu-list">
      <h2>Our Menu</h2>
      
      <div className="category-filter">
        <button
          className={selectedCategory === null ? 'category-btn active' : 'category-btn'}
          onClick={() => setSelectedCategory(null)}
        >
          All
        </button>
        {categories.map(category => (
          <button
            key={category}
            className={selectedCategory === category ? 'category-btn active' : 'category-btn'}
            onClick={() => setSelectedCategory(category)}
          >
            {category}
          </button>
        ))}
      </div>

      <div className="menu-grid">
        {menuItems.map(item => {
          console.log(`Item: ${item.name}, is_available: ${item.is_available}, type: ${typeof item.is_available}, disabled: ${!item.is_available}`);
          return (
            <div key={item.item_id} className="menu-item">
              <img src={item.image_url} alt={item.name} />
              <div className="menu-item-content">
                <h3>{item.name}</h3>
                <span className="category-badge">{item.category}</span>
                <p className="description">{item.description}</p>
                <div className="menu-item-footer">
                  <span className="price">${item.price.toFixed(2)}</span>
                  <button
                    className="add-btn"
                    onClick={() => onAddToCart({ ...item, id: item.item_id, available: item.is_available })}
                    disabled={!item.is_available}
                  >
                    {item.is_available ? 'Add to Cart' : 'Unavailable'}
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default MenuList;
