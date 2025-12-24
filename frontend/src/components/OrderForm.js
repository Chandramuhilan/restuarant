import React, { useState } from 'react';
import { orderAPI, paymentAPI, deliveryAPI } from '../api';
import './OrderForm.css';

function OrderForm({ cart, onClose, onOrderComplete }) {
  const [formData, setFormData] = useState({
    customer_name: '',
    customer_email: '',
    customer_phone: '',
    delivery_address: '',
    special_instructions: '',
    payment_method: 'credit_card'
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      // Step 1: Create order
      const orderData = {
        user_id: localStorage.getItem('user') ? JSON.parse(localStorage.getItem('user')).user_id : 'guest-user',
        restaurant_id: 'rest-001',
        delivery_address: formData.delivery_address,
        special_instructions: formData.special_instructions,
        items: cart.map(item => ({
          item_id: item.id,
          quantity: item.quantity,
          price: item.price
        }))
      };

      console.log('Creating order with data:', orderData);
      const orderResponse = await orderAPI.createOrder(orderData);
      console.log('Order created successfully:', orderResponse);
      
      // Step 2: Process payment
      const paymentData = {
        order_id: orderResponse.order_id,
        amount: orderResponse.total_amount,
        payment_method: formData.payment_method
      };
      
      console.log('Processing payment with data:', paymentData);
      const paymentResponse = await paymentAPI.processPayment(paymentData);
      console.log('Payment processed successfully:', paymentResponse);
      
      // Step 3: Create delivery
      const deliveryData = {
        order_id: orderResponse.order_id,
        delivery_address: formData.delivery_address,
        driver_id: `driver-${Math.floor(Math.random() * 100)}`
      };
      
      console.log('Creating delivery with data:', deliveryData);
      const deliveryResponse = await deliveryAPI.createDelivery(deliveryData);
      console.log('Delivery created successfully:', deliveryResponse);
      
      alert(`Order placed successfully! 🎉\n\nOrder ID: ${orderResponse.order_id}\nPayment: ${paymentResponse.status}\nDelivery Status: ${deliveryResponse.status}`);
      onOrderComplete();
    } catch (err) {
      console.error('ERROR in order submission:', err);
      console.error('Error details:', err.response?.data || err.message);
      setError(`Failed to place order: ${err.response?.data?.detail || err.message || 'Please check services'}`);
    } finally {
      setLoading(false);
    }
  };

  const totalAmount = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0) + 3.99;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="order-form-container" onClick={(e) => e.stopPropagation()}>
        <button className="close-btn" onClick={onClose}>×</button>
        
        <h2>Complete Your Order</h2>
        
        <div className="order-summary-section">
          <h3>Order Summary</h3>
          {cart.map(item => (
            <div key={item.id} className="summary-item">
              <span>{item.name} x {item.quantity}</span>
              <span>${(item.price * item.quantity).toFixed(2)}</span>
            </div>
          ))}
          <div className="summary-total">
            <span>Total (incl. delivery):</span>
            <span>${totalAmount.toFixed(2)}</span>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="order-form">
          <div className="form-group">
            <label>Full Name *</label>
            <input
              type="text"
              name="customer_name"
              value={formData.customer_name}
              onChange={handleChange}
              required
              placeholder="John Doe"
            />
          </div>

          <div className="form-group">
            <label>Email *</label>
            <input
              type="email"
              name="customer_email"
              value={formData.customer_email}
              onChange={handleChange}
              required
              placeholder="john@example.com"
            />
          </div>

          <div className="form-group">
            <label>Phone Number *</label>
            <input
              type="tel"
              name="customer_phone"
              value={formData.customer_phone}
              onChange={handleChange}
              required
              placeholder="+1 234 567 8900"
            />
          </div>

          <div className="form-group">
            <label>Delivery Address *</label>
            <textarea
              name="delivery_address"
              value={formData.delivery_address}
              onChange={handleChange}
              required
              placeholder="123 Main St, Apt 4B, New York, NY 10001"
              rows="3"
            />
          </div>

          <div className="form-group">
            <label>Special Instructions</label>
            <textarea
              name="special_instructions"
              value={formData.special_instructions}
              onChange={handleChange}
              placeholder="Any special requests or dietary requirements..."
              rows="2"
            />
          </div>

          <div className="form-group">
            <label>Payment Method *</label>
            <select
              name="payment_method"
              value={formData.payment_method}
              onChange={handleChange}
              required
            >
              <option value="credit_card">Credit Card</option>
              <option value="debit_card">Debit Card</option>
              <option value="cash">Cash on Delivery</option>
              <option value="upi">UPI</option>
            </select>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" className="submit-order-btn" disabled={loading}>
            {loading ? 'Placing Order...' : 'Place Order'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default OrderForm;
