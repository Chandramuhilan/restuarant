from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
import jwt
import uuid
from passlib.context import CryptContext
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
import os

app = FastAPI(title="Auth & User Service")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
SECRET_KEY = "your-secret-key-change-in-production-12345678"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# MongoDB
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGODB_URI)
db = client["restaurant_db"]
users_collection = db["users"]

# Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: str
    address: Optional[str] = None

class UserResponse(BaseModel):
    user_id: str
    email: str
    full_name: str
    phone: str
    address: Optional[str]
    role: str
    created_at: str
    is_active: bool

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# Database functions
def init_db():
    """Initialize database with indexes"""
    users_collection.create_index("email", unique=True)
    users_collection.create_index("user_id", unique=True)

# Helper functions
def verify_password(plain_password, hashed_password):
    # Truncate password to 72 characters (well under 72 bytes for most cases)
    if len(plain_password) > 72:
        plain_password = plain_password[:72]
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    # Truncate password to 72 characters (well under 72 bytes for most cases)
    if len(password) > 72:
        password = password[:72]
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user_by_email(email: str):
    """Get user by email"""
    user = users_collection.find_one({"email": email})
    if user:
        user['_id'] = str(user['_id'])
    return user

def get_current_user(token: str = Depends(oauth2_scheme)):
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
    
    user = get_user_by_email(email)
    if user is None:
        raise credentials_exception
    return user

# Startup event
@app.on_event("startup")
def startup():
    init_db()

# Routes
@app.get("/")
async def root():
    return {"message": "Auth & User Service", "service": "auth_and_user"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "auth-user-service"}

# Authentication endpoints
@app.post("/api/auth/register", response_model=Token, status_code=201)
def register(user: UserCreate):
    """Register a new user"""
    # Check if user exists
    existing_user = get_user_by_email(user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user.password)
    created_at = datetime.now().isoformat()
    
    user_doc = {
        "user_id": user_id,
        "email": user.email,
        "hashed_password": hashed_password,
        "full_name": user.full_name,
        "phone": user.phone,
        "address": user.address,
        "role": "customer",
        "is_active": True,
        "created_at": created_at
    }
    
    try:
        users_collection.insert_one(user_doc)
    except DuplicateKeyError:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    user_response = UserResponse(
        user_id=user_id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        address=user.address,
        role='customer',
        created_at=created_at,
        is_active=True
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_response)

@app.post("/api/auth/login", response_model=Token)
def login(credentials: LoginRequest):
    """Login user"""
    user = get_user_by_email(credentials.email)
    
    if not user or not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"]}, expires_delta=access_token_expires
    )
    
    user_response = UserResponse(
        user_id=user["user_id"],
        email=user["email"],
        full_name=user["full_name"],
        phone=user["phone"],
        address=user["address"],
        role=user["role"],
        created_at=user["created_at"],
        is_active=bool(user["is_active"])
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_response)

@app.get("/api/auth/me", response_model=UserResponse)
def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        user_id=current_user["user_id"],
        email=current_user["email"],
        full_name=current_user["full_name"],
        phone=current_user["phone"],
        address=current_user["address"],
        role=current_user["role"],
        created_at=current_user["created_at"],
        is_active=bool(current_user["is_active"])
    )

# User management endpoints
@app.get("/api/users/{user_id}", response_model=UserResponse)
def get_user(user_id: str):
    """Get user by ID"""
    user = users_collection.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        user_id=user["user_id"],
        email=user["email"],
        full_name=user["full_name"],
        phone=user["phone"],
        address=user["address"],
        role=user["role"],
        created_at=user["created_at"],
        is_active=bool(user["is_active"])
    )

@app.put("/api/users/{user_id}", response_model=UserResponse)
def update_user(user_id: str, user_update: UserUpdate, current_user: dict = Depends(get_current_user)):
    """Update user information"""
    if current_user["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")
    
    update_data = {}
    if user_update.full_name is not None:
        update_data["full_name"] = user_update.full_name
    if user_update.phone is not None:
        update_data["phone"] = user_update.phone
    if user_update.address is not None:
        update_data["address"] = user_update.address
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    users_collection.update_one({"user_id": user_id}, {"$set": update_data})
    user = users_collection.find_one({"user_id": user_id})
    
    return UserResponse(
        user_id=user["user_id"],
        email=user["email"],
        full_name=user["full_name"],
        phone=user["phone"],
        address=user["address"],
        role=user["role"],
        created_at=user["created_at"],
        is_active=bool(user["is_active"])
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
