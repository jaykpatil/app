# Westside Clone - Full Stack Implementation Contract

## 1. Current Mock Data (to be replaced with backend)

### Frontend Mock Data (mockData.js)
- **categories**: Navigation categories (Woman, Man, Kids, Beauty, etc.)
- **heroSlides**: Carousel images and content
- **featuredCollections**: Featured category banners
- **products**: Product listings with prices, images, discounts
- **footerLinks**: Footer navigation links

## 2. API Contracts

### Authentication APIs
```
POST /api/auth/register
Body: { email, password, name }
Response: { user, token }

POST /api/auth/login
Body: { email, password }
Response: { user, token }

GET /api/auth/me
Headers: { Authorization: Bearer <token> }
Response: { user }
```

### Product APIs
```
GET /api/products
Query: { category?, search?, page?, limit? }
Response: { products: [], total, page, totalPages }

GET /api/products/:id
Response: { product }

POST /api/products (Admin only)
Body: { name, price, originalPrice, category, image, description, stock }
Response: { product }
```

### Cart APIs
```
GET /api/cart
Headers: { Authorization: Bearer <token> }
Response: { cart: { items: [], total } }

POST /api/cart/add
Body: { productId, quantity }
Response: { cart }

DELETE /api/cart/remove/:productId
Response: { cart }

PUT /api/cart/update/:productId
Body: { quantity }
Response: { cart }
```

### Wishlist APIs
```
GET /api/wishlist
Headers: { Authorization: Bearer <token> }
Response: { wishlist: [] }

POST /api/wishlist/add/:productId
Response: { wishlist }

DELETE /api/wishlist/remove/:productId
Response: { wishlist }
```

### Order APIs
```
POST /api/orders
Body: { items, shippingAddress, paymentMethod }
Response: { order }

GET /api/orders
Response: { orders: [] }

GET /api/orders/:id
Response: { order }
```

### Category APIs
```
GET /api/categories
Response: { categories: [] }
```

## 3. Database Models

### User Model
- id, email, password (hashed), name, role (user/admin)
- created_at, updated_at

### Product Model
- id, name, description, price, originalPrice, discount
- category, image, images (array), stock, isNew
- created_at, updated_at

### Category Model
- id, name, slug, hasDropdown

### Cart Model
- id, userId, items: [{ productId, quantity, price }], total
- updated_at

### Wishlist Model
- id, userId, productIds: []

### Order Model
- id, userId, items: [{ productId, name, quantity, price }]
- total, status (pending/processing/shipped/delivered)
- shippingAddress, paymentMethod
- created_at, updated_at

## 4. Backend Implementation Plan

### Phase 1: Core Setup
1. Create MongoDB models for all entities
2. Implement authentication with JWT
3. Create middleware for auth protection

### Phase 2: Product Management
1. Product CRUD APIs
2. Category APIs
3. Search and filtering logic

### Phase 3: Shopping Features
1. Cart management APIs
2. Wishlist APIs
3. Order creation and management

### Phase 4: Admin Features
1. Product management dashboard
2. Order management

## 5. Frontend-Backend Integration Plan

### Replace Mock Data
1. **Header.jsx**: Fetch categories from API
2. **HeroSection.jsx**: Keep static or fetch from CMS API
3. **ProductGrid.jsx**: Replace mock products with API call
4. **Cart functionality**: Integrate with cart APIs
5. **Wishlist functionality**: Integrate with wishlist APIs

### New Components to Create
1. **Login/Register Modal**: User authentication UI
2. **ProductDetail Page**: Individual product view
3. **Cart Page**: Full cart management
4. **Checkout Page**: Order placement
5. **Profile Page**: User orders and settings
6. **Search Results Page**: Product search
7. **Category Page**: Filtered products by category

### Context/State Management
1. **AuthContext**: User authentication state
2. **CartContext**: Cart state management
3. **WishlistContext**: Wishlist state

## 6. Features to Implement

### User Features
- ✅ User registration and login
- ✅ Product browsing with pagination
- ✅ Product search and filtering
- ✅ Product detail view
- ✅ Add to cart
- ✅ Wishlist management
- ✅ Checkout process
- ✅ Order history
- ✅ User profile

### Admin Features (Future)
- Product management
- Order management
- Analytics dashboard

## 7. Testing Checklist

### Backend Testing
- [ ] User registration and login
- [ ] Product CRUD operations
- [ ] Cart operations
- [ ] Wishlist operations
- [ ] Order creation
- [ ] Search and filtering

### Frontend Testing
- [ ] Login/Register flow
- [ ] Product listing and pagination
- [ ] Add to cart functionality
- [ ] Wishlist functionality
- [ ] Checkout flow
- [ ] Responsive design
- [ ] Navigation and routing
