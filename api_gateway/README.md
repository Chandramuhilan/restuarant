# API Gateway

Central entry point for all microservices. Routes requests to appropriate services.

## Port
8000

## Installation
```bash
pip install -r requirements.txt
```

## Running
```bash
python main.py
```

## Endpoints

### Gateway Status
- `GET /` - Gateway info
- `GET /health` - Health check for all services
- `GET /api/services` - List all registered services

### Proxied Routes

**Auth & User Service (Port 8002)**
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user
- `GET /api/users` - Get all users
- `GET /api/users/{user_id}` - Get user by ID
- `PUT /api/users/{user_id}` - Update user
- `DELETE /api/users/{user_id}` - Delete user

**Restaurant & Menu Service (Port 8003)**
- `POST /api/restaurants` - Create restaurant
- `GET /api/restaurants` - Get all restaurants
- `GET /api/restaurants/{id}` - Get restaurant
- `POST /api/menu` - Create menu item
- `GET /api/menu` - Get all menu items
- `GET /api/categories` - Get categories

**Order Service (Port 8004)**
- `POST /api/orders` - Create order
- `GET /api/orders` - Get all orders
- `GET /api/orders/{id}` - Get order
- `PUT /api/orders/{id}/status` - Update order status
- `DELETE /api/orders/{id}` - Cancel order

**Payment Service (Port 8005)**
- `POST /api/payments` - Process payment
- `GET /api/payments` - Get all payments
- `GET /api/payments/{id}` - Get payment
- `POST /api/payments/{id}/refund` - Refund payment

**Delivery Service (Port 8006)**
- `POST /api/deliveries` - Create delivery
- `GET /api/deliveries` - Get all deliveries
- `GET /api/deliveries/{id}` - Get delivery
- `PUT /api/deliveries/{id}/status` - Update delivery status
- `POST /api/drivers` - Register driver
- `GET /api/drivers` - Get all drivers
