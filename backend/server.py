from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, File, UploadFile, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from pydantic import BaseModel, Field, EmailStr
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Dict, Any
import jwt

import os
import pandas as pd
import json
import tempfile
from pathlib import Path
import math
import requests
import logging
from dotenv import load_dotenv

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Database setup
DATABASE_URL = os.getenv("DB_URL", "sqlite:///./msme.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Security setup
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

# LLM setup
LLM_HOST = os.getenv("LLM_HOST", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1:8b")

# Create FastAPI app
app = FastAPI(title="MSME Supply Chain Management", version="1.0.0")
api_router = APIRouter(prefix="/api")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ANALYSIS_DIR = Path("analysis_results")
ANALYSIS_DIR.mkdir(exist_ok=True)

SAMPLE_DATA_DIR = Path("sample_data")
SAMPLE_DATA_DIR.mkdir(exist_ok=True)

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    business_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    phone = Column(String)
    city = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    products = relationship("Product", back_populates="user")
    purchase_orders = relationship("PurchaseOrder", back_populates="user")
    analytics_uploads = relationship("AnalyticsUpload", back_populates="user")
    alerts = relationship("Alert", back_populates="user")

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    sku = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    quantity = Column(Integer, default=0)
    reorder_point = Column(Integer, default=10)
    unit_price = Column(Float, nullable=False)
    expiry_date = Column(DateTime)
    last_updated = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="products")
    purchase_orders = relationship("PurchaseOrder", back_populates="product")

class Supplier(Base):
    __tablename__ = "suppliers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    rating = Column(Float, default=4.0)
    product_categories = Column(Text)  # CSV format
    price_estimate = Column(Float)
    delivery_time_days = Column(Integer, default=5)
    contact_info = Column(String)
    
    purchase_orders = relationship("PurchaseOrder", back_populates="supplier")

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    supplier_id = Column(Integer, ForeignKey("suppliers.id"))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    status = Column(String, default="pending")  # pending, approved, received, cancelled
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    approved_at = Column(DateTime)
    
    user = relationship("User", back_populates="purchase_orders")
    product = relationship("Product", back_populates="purchase_orders")
    supplier = relationship("Supplier", back_populates="purchase_orders")

class AnalyticsUpload(Base):
    __tablename__ = "analytics_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    filename = Column(String, nullable=False)
    mapping_json = Column(Text)
    cleaned_path = Column(String)
    insights_json = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="analytics_uploads")

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    type = Column(String, nullable=False)  # low_stock, critical_stock, reorder_suggestion
    entity_id = Column(Integer)  # product_id
    message = Column(String, nullable=False)
    seen = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="alerts")

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Models
class UserCreate(BaseModel):
    business_name: str
    email: EmailStr
    phone: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    business_name: str
    email: str
    phone: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    sku: str
    name: str
    category: str
    quantity: int
    reorder_point: int = 10
    unit_price: float
    expiry_date: Optional[datetime] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    quantity: Optional[int] = None
    reorder_point: Optional[int] = None
    unit_price: Optional[float] = None
    expiry_date: Optional[datetime] = None

class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    category: str
    quantity: int
    reorder_point: int
    unit_price: float
    expiry_date: Optional[datetime] = None
    last_updated: datetime
    
    class Config:
        from_attributes = True

class PurchaseOrderCreate(BaseModel):
    product_id: int
    supplier_id: Optional[int] = None
    quantity: int
    unit_price: float

class PurchaseOrderResponse(BaseModel):
    id: int
    product_id: int
    supplier_id: Optional[int] = None
    quantity: int
    unit_price: float
    total_price: float
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class SupplierCreate(BaseModel):
    name: str
    city: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    rating: float = 4.0
    product_categories: str
    price_estimate: Optional[float] = None
    delivery_time_days: int = 5
    contact_info: Optional[str] = None

class SupplierResponse(BaseModel):
    id: int
    name: str
    city: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    rating: float
    product_categories: str
    price_estimate: Optional[float] = None
    delivery_time_days: int
    contact_info: Optional[str] = None
    distance_km: Optional[float] = None
    score: Optional[float] = None
    
    class Config:
        from_attributes = True

class AlertResponse(BaseModel):
    id: int
    type: str
    entity_id: Optional[int] = None
    message: str
    seen: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class AnalyticsInsightRequest(BaseModel):
    upload_id: int
    question: Optional[str] = None

class StatsResponse(BaseModel):
    total_skus: int
    low_stock_count: int
    critical_stock_count: int
    inventory_value: float

# Utility functions
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        user_id = int(user_id_str)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2) * math.sin(dlat/2) + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2) * math.sin(dlon/2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    distance = R * c
    
    return round(distance, 2)

def create_alerts_for_user(user_id: int, db: Session):
    """Create alerts for low stock items"""
    products = db.query(Product).filter(Product.user_id == user_id).all()
    
    for product in products:
        # Remove existing alerts for this product
        db.query(Alert).filter(Alert.user_id == user_id, Alert.entity_id == product.id).delete()
        
        if product.quantity < product.reorder_point:
            alert_type = "critical_stock" if product.quantity == 0 else "low_stock"
            message = f"{product.name} is {'out of stock' if product.quantity == 0 else 'running low'} (Current: {product.quantity}, Reorder at: {product.reorder_point})"
            
            alert = Alert(
                user_id=user_id,
                type=alert_type,
                entity_id=product.id,
                message=message
            )
            db.add(alert)
    
    db.commit()

async def call_local_llm(prompt: str) -> str:
    """Call local LLM via Ollama"""
    try:
        response = requests.post(
            f"{LLM_HOST}/api/generate",
            json={
                "model": LLM_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        if response.status_code == 200:
            return response.json().get("response", "No insights generated")
        else:
            return "LLM service unavailable - using fallback analysis"
    except Exception as e:
        logging.warning(f"LLM call failed: {e}")
        return "LLM service unavailable - using fallback analysis"

# Auth Routes
@api_router.post("/auth/signup")
async def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    """Create new user account"""
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = hash_password(user_data.password)
    user = User(
        business_name=user_data.business_name,
        email=user_data.email,
        phone=user_data.phone,
        password_hash=hashed_password
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.from_orm(user)
    }

@api_router.post("/auth/login")
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.from_orm(user)
    }

# Inventory Routes
@api_router.get("/inventory/stats", response_model=StatsResponse)
async def get_inventory_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get inventory statistics"""
    products = db.query(Product).filter(Product.user_id == current_user.id).all()
    
    total_skus = len(products)
    low_stock_count = len([p for p in products if p.quantity < p.reorder_point and p.quantity > 0])
    critical_stock_count = len([p for p in products if p.quantity == 0])
    inventory_value = sum(p.quantity * p.unit_price for p in products)
    
    return StatsResponse(
        total_skus=total_skus,
        low_stock_count=low_stock_count,
        critical_stock_count=critical_stock_count,
        inventory_value=inventory_value
    )

@api_router.get("/inventory/products", response_model=List[ProductResponse])
async def get_products(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get all products for user"""
    products = db.query(Product).filter(Product.user_id == current_user.id).all()
    return products

@api_router.post("/inventory/products", response_model=ProductResponse)
async def create_product(product_data: ProductCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create new product"""
    # Check if SKU exists
    existing = db.query(Product).filter(Product.sku == product_data.sku).first()
    if existing:
        raise HTTPException(status_code=400, detail="SKU already exists")
    
    product = Product(
        user_id=current_user.id,
        **product_data.dict()
    )
    
    db.add(product)
    db.commit()
    db.refresh(product)
    
    # Create alerts
    create_alerts_for_user(current_user.id, db)
    
    return product

@api_router.put("/inventory/products/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, product_data: ProductUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Update product"""
    product = db.query(Product).filter(Product.id == product_id, Product.user_id == current_user.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    for field, value in product_data.dict(exclude_unset=True).items():
        setattr(product, field, value)
    
    product.last_updated = datetime.now(timezone.utc)
    db.commit()
    db.refresh(product)
    
    # Update alerts
    create_alerts_for_user(current_user.id, db)
    
    return product

@api_router.delete("/inventory/products/{product_id}")
async def delete_product(product_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Delete product"""
    product = db.query(Product).filter(Product.id == product_id, Product.user_id == current_user.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    
    return {"message": "Product deleted successfully"}

@api_router.get("/inventory/alerts", response_model=List[AlertResponse])
async def get_alerts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get alerts for user"""
    # Update alerts first
    create_alerts_for_user(current_user.id, db)
    
    alerts = db.query(Alert).filter(Alert.user_id == current_user.id, Alert.seen == False).order_by(Alert.created_at.desc()).all()
    return alerts

@api_router.post("/inventory/products/{product_id}/reorder")
async def create_reorder_suggestion(product_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create purchase order suggestion for reorder"""
    product = db.query(Product).filter(Product.id == product_id, Product.user_id == current_user.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Calculate suggested quantity
    suggested_qty = max(product.reorder_point * 2 - product.quantity, 10)
    
    # Find suppliers for this product category
    suppliers = db.query(Supplier).filter(Supplier.product_categories.contains(product.category)).all()
    
    po_data = {
        "product_id": product.id,
        "quantity": suggested_qty,
        "unit_price": product.unit_price,
        "suggested_suppliers": [SupplierResponse.from_orm(s) for s in suppliers[:3]]
    }
    
    return po_data

# Analytics Routes
@api_router.post("/analytics/upload")
async def upload_analytics_file(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Upload CSV/Excel file for analysis"""
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported")
    
    # Save uploaded file
    file_path = UPLOAD_DIR / f"{current_user.id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Try to read file and get preview
    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
        
        preview_rows = df.head(10).to_dict('records')
        
        # Create analytics upload record
        upload = AnalyticsUpload(
            user_id=current_user.id,
            filename=file.filename,
            cleaned_path=str(file_path)
        )
        
        db.add(upload)
        db.commit()
        db.refresh(upload)
        
        return {
            "upload_id": upload.id,
            "filename": file.filename,
            "rows": len(df),
            "columns": list(df.columns),
            "preview_rows": preview_rows
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

@api_router.post("/analytics/insights")
async def generate_insights(request: AnalyticsInsightRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Generate insights from uploaded file"""
    upload = db.query(AnalyticsUpload).filter(
        AnalyticsUpload.id == request.upload_id,
        AnalyticsUpload.user_id == current_user.id
    ).first()
    
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    
    try:
        # Read the file
        if upload.filename.endswith('.csv'):
            df = pd.read_csv(upload.cleaned_path)
        else:
            df = pd.read_excel(upload.cleaned_path)
        
        # Basic analysis
        analysis = {
            "shape": {"rows": len(df), "columns": len(df.columns)},
            "columns": list(df.columns),
            "data_types": df.dtypes.astype(str).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "numeric_summary": df.describe().to_dict() if len(df.select_dtypes(include=['number']).columns) > 0 else {}
        }
        
        # Prepare prompt for LLM
        sample_data = df.head(5).to_string()
        prompt = f"""
        Analyze this dataset and provide business insights:
        
        Dataset Info:
        - Shape: {analysis['shape']}
        - Columns: {analysis['columns']}
        - Data Types: {analysis['data_types']}
        
        Sample Data:
        {sample_data}
        
        Please provide:
        1. Key business insights (3-5 points)
        2. Data quality assessment
        3. Recommendations for action
        4. Potential opportunities or risks identified
        
        Format as structured bullet points.
        """
        
        # Get LLM insights
        llm_insights = await call_local_llm(prompt)
        
        # Store insights
        upload.insights_json = json.dumps({
            "analysis": analysis,
            "llm_insights": llm_insights,
            "generated_at": datetime.now(timezone.utc).isoformat()
        })
        db.commit()
        
        return {
            "upload_id": upload.id,
            "analysis": analysis,
            "insights": llm_insights,
            "charts_suggestions": [
                {"type": "histogram", "column": col} for col in df.select_dtypes(include=['number']).columns[:3]
            ] + [
                {"type": "bar_chart", "column": col} for col in df.select_dtypes(include=['object']).columns[:2]
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

# Suppliers Routes
@api_router.get("/suppliers", response_model=List[SupplierResponse])
async def get_suppliers(category: Optional[str] = None, db: Session = Depends(get_db)):
    """Get suppliers, optionally filtered by category"""
    query = db.query(Supplier)
    
    if category:
        query = query.filter(Supplier.product_categories.contains(category))
    
    suppliers = query.all()
    return suppliers

@api_router.post("/suppliers", response_model=SupplierResponse)
async def create_supplier(supplier_data: SupplierCreate, db: Session = Depends(get_db)):
    """Create new supplier"""
    supplier = Supplier(**supplier_data.dict())
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier

@api_router.get("/recommendations")
async def get_supplier_recommendations(
    vendor_lat: float,
    vendor_lon: float,
    category: Optional[str] = None,
    w_rating: float = 0.7,
    w_distance: float = 0.3,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get supplier recommendations based on distance and rating"""
    query = db.query(Supplier)
    
    if category:
        query = query.filter(Supplier.product_categories.contains(category))
    
    suppliers = query.all()
    recommendations = []
    
    max_distance = 100  # 100km cap
    
    for supplier in suppliers:
        # Calculate distance
        if supplier.latitude and supplier.longitude:
            distance = haversine_distance(vendor_lat, vendor_lon, supplier.latitude, supplier.longitude)
        else:
            distance = max_distance  # Treat missing coordinates as max distance
        
        # Calculate normalized scores
        rating_norm = supplier.rating / 5.0
        distance_norm = min(distance, max_distance) / max_distance
        inverse_distance = 1 - distance_norm
        
        # Calculate combined score
        score = w_rating * rating_norm + w_distance * inverse_distance
        
        supplier_dict = SupplierResponse.from_orm(supplier).dict()
        supplier_dict["distance_km"] = distance
        supplier_dict["score"] = round(score, 3)
        
        recommendations.append(supplier_dict)
    
    # Sort by score (descending) and limit results
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    
    return recommendations[:limit]

# Purchase Orders Routes
@api_router.get("/purchase_orders", response_model=List[PurchaseOrderResponse])
async def get_purchase_orders(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get all purchase orders for user"""
    orders = db.query(PurchaseOrder).filter(PurchaseOrder.user_id == current_user.id).all()
    return orders

@api_router.post("/purchase_orders", response_model=PurchaseOrderResponse)
async def create_purchase_order(order_data: PurchaseOrderCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create new purchase order"""
    total_price = order_data.quantity * order_data.unit_price
    
    order = PurchaseOrder(
        user_id=current_user.id,
        total_price=total_price,
        **order_data.dict()
    )
    
    db.add(order)
    db.commit()
    db.refresh(order)
    
    return order

@api_router.put("/purchase_orders/{order_id}/approve")
async def approve_purchase_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Approve purchase order"""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id, PurchaseOrder.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    
    order.status = "approved"
    order.approved_at = datetime.now(timezone.utc)
    db.commit()
    
    return {"message": "Purchase order approved"}

@api_router.put("/purchase_orders/{order_id}/receive")
async def receive_purchase_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Mark purchase order as received and update inventory"""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id, PurchaseOrder.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    
    # Update product quantity
    product = db.query(Product).filter(Product.id == order.product_id).first()
    if product:
        product.quantity += order.quantity
        product.last_updated = datetime.now(timezone.utc)
    
    order.status = "received"
    db.commit()
    
    # Update alerts
    create_alerts_for_user(current_user.id, db)
    
    return {"message": "Purchase order received and inventory updated"}

# Seed data route
@api_router.get("/seed/sample-data")
async def seed_sample_data(db: Session = Depends(get_db)):
    """Seed sample data for demonstration"""
    # Create demo user
    demo_user = db.query(User).filter(User.email == "demo@msme.com").first()
    if not demo_user:
        demo_user = User(
            business_name="Demo MSME Business",
            email="demo@msme.com",
            phone="+1-555-0123",
            password_hash=hash_password("demo123"),
            city="Mumbai",
            latitude=19.0760,
            longitude=72.8777
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
    
    # Sample products
    sample_products = [
        {"sku": "ELEC001", "name": "LED Bulb 9W", "category": "Electronics", "quantity": 25, "reorder_point": 20, "unit_price": 150.0},
        {"sku": "ELEC002", "name": "Power Cable 3m", "category": "Electronics", "quantity": 8, "reorder_point": 15, "unit_price": 75.0},
        {"sku": "FURN001", "name": "Office Chair", "category": "Furniture", "quantity": 0, "reorder_point": 5, "unit_price": 4500.0},
        {"sku": "STAT001", "name": "A4 Paper Ream", "category": "Stationery", "quantity": 45, "reorder_point": 10, "unit_price": 280.0},
        {"sku": "STAT002", "name": "Pen Set (10 pcs)", "category": "Stationery", "quantity": 12, "reorder_point": 20, "unit_price": 120.0},
    ]
    
    for prod_data in sample_products:
        existing = db.query(Product).filter(Product.sku == prod_data["sku"]).first()
        if not existing:
            product = Product(user_id=demo_user.id, **prod_data)
            db.add(product)
    
    # Sample suppliers
    sample_suppliers = [
        {"name": "ElectroSupply Co", "city": "Delhi", "latitude": 28.6139, "longitude": 77.2090, "rating": 4.5, "product_categories": "Electronics", "price_estimate": 100.0, "delivery_time_days": 3, "contact_info": "contact@electrosupply.com"},
        {"name": "Mumbai Furniture Hub", "city": "Mumbai", "latitude": 19.0760, "longitude": 72.8777, "rating": 4.2, "product_categories": "Furniture", "price_estimate": 4000.0, "delivery_time_days": 7, "contact_info": "+91-22-1234-5678"},
        {"name": "Office Essentials", "city": "Bangalore", "latitude": 12.9716, "longitude": 77.5946, "rating": 4.8, "product_categories": "Stationery,Electronics", "price_estimate": 200.0, "delivery_time_days": 2, "contact_info": "orders@officeessentials.in"},
        {"name": "TechMart Wholesale", "city": "Chennai", "latitude": 13.0827, "longitude": 80.2707, "rating": 4.3, "product_categories": "Electronics", "price_estimate": 80.0, "delivery_time_days": 4, "contact_info": "+91-44-9876-5432"},
    ]
    
    for supp_data in sample_suppliers:
        existing = db.query(Supplier).filter(Supplier.name == supp_data["name"]).first()
        if not existing:
            supplier = Supplier(**supp_data)
            db.add(supplier)
    
    db.commit()
    
    # Generate alerts
    create_alerts_for_user(demo_user.id, db)
    
    return {"message": "Sample data seeded successfully", "demo_user": {"email": "demo@msme.com", "password": "demo123"}}

# Include router in app
app.include_router(api_router)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)