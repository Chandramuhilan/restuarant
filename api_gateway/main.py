from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
from typing import Optional

app = FastAPI(title="API Gateway", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service registry
SERVICES = {
    "auth": "http://auth-service:8002",
    "menu": "http://menu-service:8003",
    "order": "http://order-service:8004",
    "payment": "http://payment-service:8005",
    "delivery": "http://delivery-service:8006",
    "location": "http://location-service:8007"
}

@app.get("/")
async def root():
    return {
        "message": "API Gateway",
        "version": "1.0.0",
        "services": {
            "auth": f"{SERVICES['auth']} - Authentication & User Management",
            "menu": f"{SERVICES['menu']} - Restaurant & Menu Service",
            "order": f"{SERVICES['order']} - Order Management",
            "payment": f"{SERVICES['payment']} - Payment Processing",
            "delivery": f"{SERVICES['delivery']} - Delivery Tracking",
            "location": f"{SERVICES['location']} - Location & Distance Service"
        }
    }

@app.get("/health")
async def health_check():
    """Check health of all services"""
    health_status = {}
    
    async with httpx.AsyncClient() as client:
        for service_name, service_url in SERVICES.items():
            try:
                response = await client.get(f"{service_url}/health", timeout=5.0)
                health_status[service_name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "url": service_url
                }
            except Exception as e:
                health_status[service_name] = {
                    "status": "unreachable",
                    "url": service_url,
                    "error": str(e)
                }
    
    all_healthy = all(s["status"] == "healthy" for s in health_status.values())
    
    return {
        "gateway": "healthy",
        "services": health_status,
        "overall_status": "healthy" if all_healthy else "degraded"
    }

# Generic proxy handler
async def proxy_request(request: Request, service_url: str, path: str):
    """Proxy request to microservice"""
    try:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            # Get request body
            body = None
            if request.method in ["POST", "PUT", "PATCH"]:
                body = await request.body()
            
            # Forward request to microservice
            response = await client.request(
                method=request.method,
                url=f"{service_url}{path}",
                headers={k: v for k, v in request.headers.items() 
                        if k.lower() not in ["host", "content-length"]},
                params=request.query_params,
                content=body,
                timeout=30.0
            )
            
            # Filter out headers that shouldn't be forwarded
            filtered_headers = {
                k: v for k, v in response.headers.items()
                if k.lower() not in ["content-length", "content-encoding", "transfer-encoding", "connection"]
            }
            
            return JSONResponse(
                content=response.json() if response.text else {},
                status_code=response.status_code,
                headers=filtered_headers
            )
    
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail=f"Service unavailable")
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail=f"Service timeout")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Auth & User Service routes
@app.api_route("/api/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def auth_service(request: Request, path: str):
    """Route to Auth & User Service"""
    return await proxy_request(request, SERVICES["auth"], f"/api/auth/{path}")

@app.api_route("/api/users/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def users_service(request: Request, path: Optional[str] = ""):
    """Route to User Management"""
    return await proxy_request(request, SERVICES["auth"], f"/api/users/{path}")

# Restaurant & Menu Service routes
@app.api_route("/api/restaurants/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def restaurants_service(request: Request, path: Optional[str] = ""):
    """Route to Restaurant Service"""
    return await proxy_request(request, SERVICES["menu"], f"/api/restaurants/{path}")

@app.api_route("/api/menu/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def menu_service(request: Request, path: Optional[str] = ""):
    """Route to Menu Service"""
    return await proxy_request(request, SERVICES["menu"], f"/api/menu/{path}")

@app.get("/api/categories")
async def categories_service(request: Request):
    """Route to Categories"""
    return await proxy_request(request, SERVICES["menu"], "/api/categories")

# Order Service routes
@app.api_route("/api/orders/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def orders_service(request: Request, path: Optional[str] = ""):
    """Route to Order Service"""
    return await proxy_request(request, SERVICES["order"], f"/api/orders/{path}")

# Payment Service routes
@app.api_route("/api/payments/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def payments_service(request: Request, path: Optional[str] = ""):
    """Route to Payment Service"""
    return await proxy_request(request, SERVICES["payment"], f"/api/payments/{path}")

# Delivery Service routes
@app.api_route("/api/deliveries/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def deliveries_service(request: Request, path: Optional[str] = ""):
    """Route to Delivery Service"""
    return await proxy_request(request, SERVICES["delivery"], f"/api/deliveries/{path}")

@app.api_route("/api/drivers/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def drivers_service(request: Request, path: Optional[str] = ""):
    """Route to Driver Management"""
    return await proxy_request(request, SERVICES["delivery"], f"/api/drivers/{path}")

# Location Service routes
@app.api_route("/api/locations/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def locations_service(request: Request, path: Optional[str] = ""):
    """Route to Location Service"""
    return await proxy_request(request, SERVICES["location"], f"/locations/{path}")

@app.get("/api/locations")
async def get_locations(request: Request):
    """Get all locations"""
    return await proxy_request(request, SERVICES["location"], "/locations")

@app.post("/api/distance")
async def calculate_distance(request: Request):
    """Calculate distance between user and restaurant"""
    return await proxy_request(request, SERVICES["location"], "/distance")

@app.get("/api/nearby-restaurants")
async def nearby_restaurants(request: Request):
    """Get nearby restaurants"""
    return await proxy_request(request, SERVICES["location"], "/nearby-restaurants")

@app.get("/api/geocode")
async def geocode(request: Request):
    """Geocode an address"""
    return await proxy_request(request, SERVICES["location"], "/geocode")

# Service discovery endpoint
@app.get("/api/services")
async def get_services():
    """Get all registered services"""
    return {
        "services": SERVICES,
        "count": len(SERVICES)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
