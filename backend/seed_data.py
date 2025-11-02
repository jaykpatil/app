import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
from models import Product, Category

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

sample_products = [
    {
        "name": "Floral Print Midi Dress",
        "description": "Elegant floral printed midi dress perfect for any occasion. Made from premium quality fabric.",
        "price": 2499,
        "originalPrice": 3999,
        "category": "Women",
        "image": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=800&q=80",
            "https://images.unsplash.com/photo-1515372039744-b8f02a3ae446?w=800&q=80"
        ],
        "stock": 50,
        "isNew": True
    },
    {
        "name": "Casual Cotton Shirt",
        "description": "Comfortable cotton shirt for everyday wear. Available in multiple colors.",
        "price": 1299,
        "originalPrice": 1799,
        "category": "Men",
        "image": "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=800&q=80",
            "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=800&q=80"
        ],
        "stock": 100,
        "isNew": True
    },
    {
        "name": "Ethnic Kurta Set",
        "description": "Beautiful ethnic kurta set with intricate embroidery. Perfect for festive occasions.",
        "price": 3499,
        "originalPrice": 4999,
        "category": "Women",
        "image": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=800&q=80"
        ],
        "stock": 30,
        "isNew": False
    },
    {
        "name": "Kids Cotton T-Shirt",
        "description": "Soft and comfortable cotton t-shirt for kids. Fun designs and vibrant colors.",
        "price": 499,
        "originalPrice": 799,
        "category": "Kids",
        "image": "https://images.unsplash.com/photo-1519238263530-99bdd11df2ea?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1519238263530-99bdd11df2ea?w=800&q=80"
        ],
        "stock": 80,
        "isNew": True
    },
    {
        "name": "Formal Blazer",
        "description": "Premium quality blazer for formal occasions. Tailored fit with elegant design.",
        "price": 4999,
        "originalPrice": 6999,
        "category": "Men",
        "image": "https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=800&q=80",
            "https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=800&q=80"
        ],
        "stock": 25,
        "isNew": False
    },
    {
        "name": "Designer Saree",
        "description": "Exquisite designer saree with elegant draping. Perfect for weddings and special events.",
        "price": 5999,
        "originalPrice": 8999,
        "category": "Women",
        "image": "https://images.unsplash.com/photo-1610030469717-a5f2d0a5a3bb?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1610030469717-a5f2d0a5a3bb?w=800&q=80"
        ],
        "stock": 20,
        "isNew": True
    },
    {
        "name": "Denim Jeans",
        "description": "Classic denim jeans with perfect fit. Durable and stylish.",
        "price": 1999,
        "originalPrice": 2999,
        "category": "Men",
        "image": "https://images.unsplash.com/photo-1542272604-787c3835535d?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1542272604-787c3835535d?w=800&q=80"
        ],
        "stock": 60,
        "isNew": False
    },
    {
        "name": "Kids Party Dress",
        "description": "Adorable party dress for kids. Makes every occasion special.",
        "price": 1499,
        "originalPrice": 2499,
        "category": "Kids",
        "image": "https://images.unsplash.com/photo-1518831959646-742c3a14ebf7?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1518831959646-742c3a14ebf7?w=800&q=80"
        ],
        "stock": 40,
        "isNew": True
    },
    {
        "name": "Silk Blend Shirt",
        "description": "Luxurious silk blend shirt with smooth texture. Perfect for special occasions.",
        "price": 2299,
        "originalPrice": 3499,
        "category": "Men",
        "image": "https://images.unsplash.com/photo-1603252110971-b8a57087be18?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1603252110971-b8a57087be18?w=800&q=80"
        ],
        "stock": 35,
        "isNew": True
    },
    {
        "name": "Palazzo Set",
        "description": "Trendy palazzo set with matching top. Comfortable and stylish.",
        "price": 1899,
        "originalPrice": 2799,
        "category": "Women",
        "image": "https://images.unsplash.com/photo-1584370848010-d7fe6bc767ec?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1584370848010-d7fe6bc767ec?w=800&q=80"
        ],
        "stock": 45,
        "isNew": False
    },
    {
        "name": "Leather Jacket",
        "description": "Premium leather jacket with modern design. Perfect for winter fashion.",
        "price": 7999,
        "originalPrice": 11999,
        "category": "Men",
        "image": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=800&q=80"
        ],
        "stock": 15,
        "isNew": True
    },
    {
        "name": "Embroidered Lehenga",
        "description": "Stunning embroidered lehenga with intricate work. Bridal collection.",
        "price": 12999,
        "originalPrice": 18999,
        "category": "Women",
        "image": "https://images.unsplash.com/photo-1583391733981-50cc49c4f974?w=400&q=80",
        "images": [
            "https://images.unsplash.com/photo-1583391733981-50cc49c4f974?w=800&q=80"
        ],
        "stock": 10,
        "isNew": True
    }
]

sample_categories = [
    {"name": "Woman", "slug": "woman", "hasDropdown": True},
    {"name": "Man", "slug": "man", "hasDropdown": True},
    {"name": "Kids", "slug": "kids", "hasDropdown": True},
    {"name": "Beauty", "slug": "beauty", "hasDropdown": True},
    {"name": "Fine Jewellery", "slug": "fine-jewellery", "hasDropdown": True},
    {"name": "Home", "slug": "home", "hasDropdown": True},
    {"name": "Gift Shop", "slug": "gift-shop", "hasDropdown": False},
    {"name": "Brand", "slug": "brand", "hasDropdown": True},
]

async def seed_database():
    print("Starting database seeding...")
    
    # Clear existing data
    await db.products.delete_many({})
    await db.categories.delete_many({})
    print("Cleared existing data")
    
    # Insert categories
    categories = [Category(**cat) for cat in sample_categories]
    await db.categories.insert_many([cat.dict() for cat in categories])
    print(f"Inserted {len(categories)} categories")
    
    # Insert products
    products = []
    for product_data in sample_products:
        product = Product(**product_data)
        # Calculate discount
        if product.originalPrice and product.originalPrice > product.price:
            product.discount = int(((product.originalPrice - product.price) / product.originalPrice) * 100)
        products.append(product)
    
    await db.products.insert_many([p.dict() for p in products])
    print(f"Inserted {len(products)} products")
    
    print("Database seeding completed!")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
