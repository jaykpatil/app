from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Optional
from datetime import timedelta

from models import (
    User, UserCreate, UserInDB, LoginRequest, Token,
    Product, ProductCreate, Category,
    Cart, AddToCartRequest, UpdateCartRequest,
    Wishlist, Order, OrderCreate
)
from auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# ========== Helper Functions ==========
async def get_current_user_with_db(credentials = Depends(get_current_user)):
    return await get_current_user(credentials, db=db)

# ========== Authentication Routes ==========
@api_router.post("/auth/register", response_model=dict)
async def register(user_data: UserCreate):
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user = User(email=user_data.email, name=user_data.name)
    user_in_db = UserInDB(**user.dict(), hashed_password=hashed_password)
    
    await db.users.insert_one(user_in_db.dict())
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {
        "user": user.dict(),
        "token": access_token
    }

@api_router.post("/auth/login", response_model=dict)
async def login(login_data: LoginRequest):
    # Find user
    user_dict = await db.users.find_one({"email": login_data.email})
    if not user_dict:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    user_in_db = UserInDB(**user_dict)
    
    # Verify password
    if not verify_password(login_data.password, user_in_db.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user_in_db.email},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    user = User(**{k: v for k, v in user_dict.items() if k != 'hashed_password'})
    
    return {
        "user": user.dict(),
        "token": access_token
    }

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user_with_db)):
    return current_user

# ========== Category Routes ==========
@api_router.get("/categories", response_model=List[Category])
async def get_categories():
    categories = await db.categories.find().to_list(100)
    if not categories:
        # Return default categories if none exist
        default_categories = [
            Category(name='Woman', slug='woman', hasDropdown=True),
            Category(name='Man', slug='man', hasDropdown=True),
            Category(name='Kids', slug='kids', hasDropdown=True),
            Category(name='Beauty', slug='beauty', hasDropdown=True),
            Category(name='Fine Jewellery', slug='fine-jewellery', hasDropdown=True),
            Category(name='Home', slug='home', hasDropdown=True),
            Category(name='Gift Shop', slug='gift-shop', hasDropdown=False),
            Category(name='Brand', slug='brand', hasDropdown=True),
        ]
        return default_categories
    return [Category(**cat) for cat in categories]

# ========== Product Routes ==========
@api_router.get("/products", response_model=dict)
async def get_products(
    category: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50)
):
    query = {}
    if category:
        query["category"] = category
    if search:
        query["name"] = {"$regex": search, "$options": "i"}
    
    skip = (page - 1) * limit
    
    products = await db.products.find(query).skip(skip).limit(limit).to_list(limit)
    total = await db.products.count_documents(query)
    
    return {
        "products": [Product(**p) for p in products],
        "total": total,
        "page": page,
        "totalPages": (total + limit - 1) // limit
    }

@api_router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    product = await db.products.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return Product(**product)

@api_router.post("/products", response_model=Product)
async def create_product(product_data: ProductCreate):
    product = Product(**product_data.dict())
    
    # Calculate discount if originalPrice is provided
    if product.originalPrice and product.originalPrice > product.price:
        product.discount = int(((product.originalPrice - product.price) / product.originalPrice) * 100)
    
    await db.products.insert_one(product.dict())
    return product

# ========== Cart Routes ==========
@api_router.get("/cart", response_model=Cart)
async def get_cart(current_user: User = Depends(get_current_user_with_db)):
    cart = await db.carts.find_one({"userId": current_user.id})
    if not cart:
        # Create empty cart
        cart = Cart(userId=current_user.id, items=[], total=0)
        await db.carts.insert_one(cart.dict())
    return Cart(**cart)

@api_router.post("/cart/add", response_model=Cart)
async def add_to_cart(
    request: AddToCartRequest,
    current_user: User = Depends(get_current_user_with_db)
):
    # Get product
    product = await db.products.find_one({"id": request.productId})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Get or create cart
    cart = await db.carts.find_one({"userId": current_user.id})
    if not cart:
        cart = Cart(userId=current_user.id, items=[], total=0).dict()
    
    # Check if product already in cart
    item_found = False
    for item in cart["items"]:
        if item["productId"] == request.productId:
            item["quantity"] += request.quantity
            item_found = True
            break
    
    if not item_found:
        cart["items"].append({
            "productId": product["id"],
            "name": product["name"],
            "image": product["image"],
            "price": product["price"],
            "quantity": request.quantity
        })
    
    # Calculate total
    cart["total"] = sum(item["price"] * item["quantity"] for item in cart["items"])
    
    # Update cart
    await db.carts.update_one(
        {"userId": current_user.id},
        {"$set": cart},
        upsert=True
    )
    
    return Cart(**cart)

@api_router.delete("/cart/remove/{product_id}", response_model=Cart)
async def remove_from_cart(
    product_id: str,
    current_user: User = Depends(get_current_user_with_db)
):
    cart = await db.carts.find_one({"userId": current_user.id})
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    # Remove item
    cart["items"] = [item for item in cart["items"] if item["productId"] != product_id]
    cart["total"] = sum(item["price"] * item["quantity"] for item in cart["items"])
    
    await db.carts.update_one(
        {"userId": current_user.id},
        {"$set": cart}
    )
    
    return Cart(**cart)

@api_router.put("/cart/update/{product_id}", response_model=Cart)
async def update_cart_item(
    product_id: str,
    request: UpdateCartRequest,
    current_user: User = Depends(get_current_user_with_db)
):
    cart = await db.carts.find_one({"userId": current_user.id})
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    # Update quantity
    for item in cart["items"]:
        if item["productId"] == product_id:
            item["quantity"] = request.quantity
            break
    
    cart["total"] = sum(item["price"] * item["quantity"] for item in cart["items"])
    
    await db.carts.update_one(
        {"userId": current_user.id},
        {"$set": cart}
    )
    
    return Cart(**cart)

# ========== Wishlist Routes ==========
@api_router.get("/wishlist", response_model=Wishlist)
async def get_wishlist(current_user: User = Depends(get_current_user_with_db)):
    wishlist = await db.wishlists.find_one({"userId": current_user.id})
    if not wishlist:
        wishlist = Wishlist(userId=current_user.id, productIds=[])
        await db.wishlists.insert_one(wishlist.dict())
    return Wishlist(**wishlist)

@api_router.post("/wishlist/add/{product_id}", response_model=Wishlist)
async def add_to_wishlist(
    product_id: str,
    current_user: User = Depends(get_current_user_with_db)
):
    # Check if product exists
    product = await db.products.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Get or create wishlist
    wishlist = await db.wishlists.find_one({"userId": current_user.id})
    if not wishlist:
        wishlist = Wishlist(userId=current_user.id, productIds=[]).dict()
    
    # Add product if not already in wishlist
    if product_id not in wishlist["productIds"]:
        wishlist["productIds"].append(product_id)
    
    await db.wishlists.update_one(
        {"userId": current_user.id},
        {"$set": wishlist},
        upsert=True
    )
    
    return Wishlist(**wishlist)

@api_router.delete("/wishlist/remove/{product_id}", response_model=Wishlist)
async def remove_from_wishlist(
    product_id: str,
    current_user: User = Depends(get_current_user_with_db)
):
    wishlist = await db.wishlists.find_one({"userId": current_user.id})
    if not wishlist:
        raise HTTPException(status_code=404, detail="Wishlist not found")
    
    wishlist["productIds"] = [pid for pid in wishlist["productIds"] if pid != product_id]
    
    await db.wishlists.update_one(
        {"userId": current_user.id},
        {"$set": wishlist}
    )
    
    return Wishlist(**wishlist)

# ========== Order Routes ==========
@api_router.post("/orders", response_model=Order)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user_with_db)
):
    # Calculate total
    total = sum(item.price * item.quantity for item in order_data.items)
    
    order = Order(
        userId=current_user.id,
        items=[item.dict() for item in order_data.items],
        total=total,
        shippingAddress=order_data.shippingAddress.dict(),
        paymentMethod=order_data.paymentMethod
    )
    
    await db.orders.insert_one(order.dict())
    
    # Clear cart after order
    await db.carts.update_one(
        {"userId": current_user.id},
        {"$set": {"items": [], "total": 0}}
    )
    
    return order

@api_router.get("/orders", response_model=List[Order])
async def get_orders(current_user: User = Depends(get_current_user_with_db)):
    orders = await db.orders.find({"userId": current_user.id}).sort("created_at", -1).to_list(100)
    return [Order(**order) for order in orders]

@api_router.get("/orders/{order_id}", response_model=Order)
async def get_order(
    order_id: str,
    current_user: User = Depends(get_current_user_with_db)
):
    order = await db.orders.find_one({"id": order_id, "userId": current_user.id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return Order(**order)

# ========== Root Route ==========
@api_router.get("/")
async def root():
    return {"message": "Westside Clone API"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()