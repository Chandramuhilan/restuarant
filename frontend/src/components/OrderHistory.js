import React, { useState, useEffect } from 'react';
import { orderAPI, paymentAPI, deliveryAPI } from '../api';
import './OrderHistory.css';

function OrderHistory() {
  const [orderDetails, setOrderDetails] = useState({}); // Store payment & delivery info
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchOrders();
  }, []);

  const fetchOrders = async () => {
    try {
      setLoading(true);
      const data = await orderAPI.getAllOrders();
      const sortedOrders = data.sort((a, b) => 
        new Date(b.created_at) - new Date(a.created_at)
      );
      setOrders(sortedOrders);
      
      // Fetch payment and delivery info for each order
      const details = {};
      for (const order of sortedOrders) {
        try {
          const payment = await paymentAPI.getPaymentByOrder(order.order_id);
          const delivery = await deliveryAPI.getDeliveryByOrder(order.order_id);
          details[order.order_id] = { payment, delivery };
        } catch (err) {
          console.log(`Could not fetch details for order ${order.order_id}:`, err.message);
          details[order.order_id] = { payment: null, delivery: null };
        }
      }
      setOrderDetails(details);
      setError(null);
    } catch (err) {
      setError('Failed to load orders. Please make sure the API Gateway is running.');
      console.error('Error fetching orders:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: '#ff9800',
      confirmed: '#2196f3',
      preparing: '#9c27b0',
      out_for_delivery: '#00bcd4',
      delivered: '#4caf50',
      cancelled: '#f44336'
    };
    return colors[status] || '#999';
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return <div className="loading">Loading orders...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  return (
    <div className="order-history">
      <h2>My Orders</h2>
      
      {orders.length === 0 ? (
        <div className="no-orders">
          <p>No orders yet</p>
          <p className="no-orders-hint">Place your first order to see it here!</p>
        </div>
      ) : (
        <div className="orders-list">
          {orders.map(order => (
            <div key={order.order_id} className="order-card">
              <div className="order-header">
                <div>
                  <h3>Order #{order.order_id.substring(0, 8)}</h3>
                  <p className="order-date">{formatDate(order.created_at)}</p>
                </div>
                <span
                  className="order-status"
                  style={{ backgroundColor: getStatusColor(order.status) }}
                >
                  {order.status.replace('_', ' ').toUpperCase()}
                </span>
              </div>

              <div className="order-items">
                {order.items.map((item, index) => (
                  <div key={index} className="order-item">
                    <span>{item.quantity}x Item #{item.menu_item_id}</span>
                    <span>${(item.price * item.quantity).toFixed(2)}</span>
                  </div>
                ))}
              </div>

              <div className="order-details">
                <div className="detail-row">
                  <strong>Customer:</strong>
                  <span>{order.customer_name}</span>
                </div>
                <div className="detail-row">
                  <strong>Phone:</strong>
                  <span>{order.customer_phone}</span>
                </div>
                <div className="detail-row">
                  <strong>Delivery Address:</strong>
                  <span>{order.delivery_address}</span>
                </div>
                {order.special_instructions && (
                  <div className="detail-row">
                    <strong>Special Instructions:</strong>
                    <span>{order.special_instructions}</span>
                  </div>
                )}
              </div>

              {/* Payment Information */}
              {orderDetails[order.order_id]?.payment && (
                <div className="payment-info">
                  <h4>💳 Payment Details</h4>
                  <div className="detail-row">
                    <strong>Status:</strong>
                    <span className={`payment-status ${orderDetails[order.order_id].payment.status}`}>
                      {orderDetails[order.order_id].payment.status.toUpperCase()}
                    </span>
                  </div>
                  <div className="detail-row">
                    <strong>Method:</strong>
                    <span>{orderDetails[order.order_id].payment.payment_method.replace('_', ' ').toUpperCase()}</span>
                  </div>
                  <div className="detail-row">
                    <strong>Transaction ID:</strong>
                    <span>{orderDetails[order.order_id].payment.transaction_id}</span>
                  </div>
                </div>
              )}

              {/* Delivery Information */}
              {orderDetails[order.order_id]?.delivery && (
                <div className="delivery-info">
                  <h4>🚚 Delivery Details</h4>
                  <div className="detail-row">
                    <strong>Status:</strong>
                    <span className={`delivery-status ${orderDetails[order.order_id].delivery.status}`}>
                      {orderDetails[order.order_id].delivery.status.toUpperCase()}
                    </span>
                  </div>
                  <div className="detail-row">
                    <strong>Driver ID:</strong>
                    <span>{orderDetails[order.order_id].delivery.driver_id || 'Not assigned'}</span>
                  </div>
                  {orderDetails[order.order_id].delivery.updated_at && (
                    <div className="detail-row">
                      <strong>Last Updated:</strong>
                      <span>{formatDate(orderDetails[order.order_id].delivery.updated_at)}</span>
                    </div>
                  )}
                </div>
              )}

              <div className="order-total">
                <strong>Total Amount:</strong>
                <strong className="total-amount">${order.total_amount.toFixed(2)}</strong>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default OrderHistory;
