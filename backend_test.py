#!/usr/bin/env python3
"""
Westside E-commerce Backend API Test Suite
Tests all backend APIs including Auth, Products, Cart, Wishlist, and Categories
"""

import requests
import json
import sys
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "https://westside-shop.preview.emergentagent.com/api"
TEST_USER = {
    "name": "Test User",
    "email": "test@example.com", 
    "password": "test123"
}

class APITester:
    def __init__(self):
        self.session = requests.Session()
        self.auth_token = None
        self.test_results = []
        self.user_id = None
        self.sample_product_id = None
        
    def log_result(self, test_name: str, success: bool, message: str, response_data: Any = None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "response_data": response_data
        })
        
    def make_request(self, method: str, endpoint: str, data: Dict = None, headers: Dict = None) -> requests.Response:
        """Make HTTP request with proper error handling"""
        url = f"{BASE_URL}{endpoint}"
        
        # Add auth header if token exists
        if self.auth_token and headers is None:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
        elif self.auth_token and headers:
            headers["Authorization"] = f"Bearer {self.auth_token}"
            
        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=headers)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, headers=headers)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, headers=headers)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, headers=headers)
            else:
                raise ValueError(f"Unsupported method: {method}")
                
            return response
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            raise
    
    def test_auth_register(self):
        """Test user registration"""
        print("\n=== Testing Auth Registration ===")
        
        try:
            response = self.make_request("POST", "/auth/register", TEST_USER)
            
            if response.status_code == 201 or response.status_code == 200:
                data = response.json()
                if "user" in data and "token" in data:
                    self.auth_token = data["token"]
                    self.user_id = data["user"]["id"]
                    self.log_result("Auth Register", True, f"User registered successfully with ID: {self.user_id}")
                    return True
                else:
                    self.log_result("Auth Register", False, f"Invalid response format: {data}")
                    return False
            elif response.status_code == 400:
                # User might already exist, try to continue with login
                self.log_result("Auth Register", True, "User already exists (expected for repeated tests)")
                return True
            else:
                self.log_result("Auth Register", False, f"Registration failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Auth Register", False, f"Exception during registration: {str(e)}")
            return False
    
    def test_auth_login(self):
        """Test user login"""
        print("\n=== Testing Auth Login ===")
        
        try:
            login_data = {
                "email": TEST_USER["email"],
                "password": TEST_USER["password"]
            }
            
            response = self.make_request("POST", "/auth/login", login_data)
            
            if response.status_code == 200:
                data = response.json()
                if "user" in data and "token" in data:
                    self.auth_token = data["token"]
                    self.user_id = data["user"]["id"]
                    self.log_result("Auth Login", True, f"Login successful for user: {data['user']['email']}")
                    return True
                else:
                    self.log_result("Auth Login", False, f"Invalid login response format: {data}")
                    return False
            else:
                self.log_result("Auth Login", False, f"Login failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Auth Login", False, f"Exception during login: {str(e)}")
            return False
    
    def test_auth_me(self):
        """Test get current user"""
        print("\n=== Testing Auth Me ===")
        
        if not self.auth_token:
            self.log_result("Auth Me", False, "No auth token available")
            return False
            
        try:
            response = self.make_request("GET", "/auth/me")
            
            if response.status_code == 200:
                data = response.json()
                if "email" in data and data["email"] == TEST_USER["email"]:
                    self.log_result("Auth Me", True, f"Current user retrieved: {data['email']}")
                    return True
                else:
                    self.log_result("Auth Me", False, f"Invalid user data: {data}")
                    return False
            else:
                self.log_result("Auth Me", False, f"Get current user failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Auth Me", False, f"Exception getting current user: {str(e)}")
            return False
    
    def test_categories(self):
        """Test get all categories"""
        print("\n=== Testing Categories ===")
        
        try:
            response = self.make_request("GET", "/categories")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    categories = [cat.get("name", "Unknown") for cat in data]
                    self.log_result("Categories", True, f"Retrieved {len(data)} categories: {', '.join(categories[:3])}...")
                    return True
                else:
                    self.log_result("Categories", False, f"Invalid categories response: {data}")
                    return False
            else:
                self.log_result("Categories", False, f"Get categories failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Categories", False, f"Exception getting categories: {str(e)}")
            return False
    
    def test_products_all(self):
        """Test get all products"""
        print("\n=== Testing Products - Get All ===")
        
        try:
            response = self.make_request("GET", "/products")
            
            if response.status_code == 200:
                data = response.json()
                if "products" in data and isinstance(data["products"], list):
                    products = data["products"]
                    if len(products) >= 12:  # Should have 12 seeded products
                        # Store first product ID for later tests
                        if products:
                            self.sample_product_id = products[0]["id"]
                        self.log_result("Products All", True, f"Retrieved {len(products)} products (expected 12+)")
                        return True
                    else:
                        self.log_result("Products All", False, f"Expected 12+ products, got {len(products)}")
                        return False
                else:
                    self.log_result("Products All", False, f"Invalid products response format: {data}")
                    return False
            else:
                self.log_result("Products All", False, f"Get products failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Products All", False, f"Exception getting products: {str(e)}")
            return False
    
    def test_products_filter_category(self):
        """Test filter products by category"""
        print("\n=== Testing Products - Filter by Category ===")
        
        try:
            response = self.make_request("GET", "/products?category=Women")
            
            if response.status_code == 200:
                data = response.json()
                if "products" in data and isinstance(data["products"], list):
                    products = data["products"]
                    # Check if all products are in Women category
                    women_products = [p for p in products if p.get("category") == "Women"]
                    if len(women_products) == len(products) and len(products) > 0:
                        self.log_result("Products Filter", True, f"Retrieved {len(products)} Women category products")
                        return True
                    else:
                        self.log_result("Products Filter", False, f"Category filter not working properly. Got {len(products)} products, {len(women_products)} in Women category")
                        return False
                else:
                    self.log_result("Products Filter", False, f"Invalid filtered products response: {data}")
                    return False
            else:
                self.log_result("Products Filter", False, f"Filter products failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Products Filter", False, f"Exception filtering products: {str(e)}")
            return False
    
    def test_product_by_id(self):
        """Test get specific product by ID"""
        print("\n=== Testing Products - Get by ID ===")
        
        if not self.sample_product_id:
            self.log_result("Product by ID", False, "No sample product ID available")
            return False
            
        try:
            response = self.make_request("GET", f"/products/{self.sample_product_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and data["id"] == self.sample_product_id:
                    self.log_result("Product by ID", True, f"Retrieved product: {data.get('name', 'Unknown')}")
                    return True
                else:
                    self.log_result("Product by ID", False, f"Invalid product response: {data}")
                    return False
            else:
                self.log_result("Product by ID", False, f"Get product by ID failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Product by ID", False, f"Exception getting product by ID: {str(e)}")
            return False
    
    def test_cart_add(self):
        """Test add product to cart"""
        print("\n=== Testing Cart - Add Product ===")
        
        if not self.auth_token:
            self.log_result("Cart Add", False, "No auth token available")
            return False
            
        if not self.sample_product_id:
            self.log_result("Cart Add", False, "No sample product ID available")
            return False
            
        try:
            cart_data = {
                "productId": self.sample_product_id,
                "quantity": 2
            }
            
            response = self.make_request("POST", "/cart/add", cart_data)
            
            if response.status_code == 200:
                data = response.json()
                if "items" in data and len(data["items"]) > 0:
                    added_item = data["items"][0]
                    if added_item["productId"] == self.sample_product_id and added_item["quantity"] == 2:
                        self.log_result("Cart Add", True, f"Added product to cart: {added_item['name']} (qty: {added_item['quantity']})")
                        return True
                    else:
                        self.log_result("Cart Add", False, f"Product not added correctly: {added_item}")
                        return False
                else:
                    self.log_result("Cart Add", False, f"Invalid cart response: {data}")
                    return False
            else:
                self.log_result("Cart Add", False, f"Add to cart failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Cart Add", False, f"Exception adding to cart: {str(e)}")
            return False
    
    def test_cart_get(self):
        """Test get cart"""
        print("\n=== Testing Cart - Get Cart ===")
        
        if not self.auth_token:
            self.log_result("Cart Get", False, "No auth token available")
            return False
            
        try:
            response = self.make_request("GET", "/cart")
            
            if response.status_code == 200:
                data = response.json()
                if "items" in data and "total" in data:
                    items_count = len(data["items"])
                    total = data["total"]
                    self.log_result("Cart Get", True, f"Retrieved cart with {items_count} items, total: ₹{total}")
                    return True
                else:
                    self.log_result("Cart Get", False, f"Invalid cart response format: {data}")
                    return False
            else:
                self.log_result("Cart Get", False, f"Get cart failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Cart Get", False, f"Exception getting cart: {str(e)}")
            return False
    
    def test_cart_update(self):
        """Test update cart item quantity"""
        print("\n=== Testing Cart - Update Quantity ===")
        
        if not self.auth_token:
            self.log_result("Cart Update", False, "No auth token available")
            return False
            
        if not self.sample_product_id:
            self.log_result("Cart Update", False, "No sample product ID available")
            return False
            
        try:
            update_data = {"quantity": 3}
            
            response = self.make_request("PUT", f"/cart/update/{self.sample_product_id}", update_data)
            
            if response.status_code == 200:
                data = response.json()
                if "items" in data:
                    # Find the updated item
                    updated_item = None
                    for item in data["items"]:
                        if item["productId"] == self.sample_product_id:
                            updated_item = item
                            break
                    
                    if updated_item and updated_item["quantity"] == 3:
                        self.log_result("Cart Update", True, f"Updated cart item quantity to {updated_item['quantity']}")
                        return True
                    else:
                        self.log_result("Cart Update", False, f"Quantity not updated correctly: {updated_item}")
                        return False
                else:
                    self.log_result("Cart Update", False, f"Invalid cart update response: {data}")
                    return False
            else:
                self.log_result("Cart Update", False, f"Update cart failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Cart Update", False, f"Exception updating cart: {str(e)}")
            return False
    
    def test_wishlist_add(self):
        """Test add product to wishlist"""
        print("\n=== Testing Wishlist - Add Product ===")
        
        if not self.auth_token:
            self.log_result("Wishlist Add", False, "No auth token available")
            return False
            
        if not self.sample_product_id:
            self.log_result("Wishlist Add", False, "No sample product ID available")
            return False
            
        try:
            response = self.make_request("POST", f"/wishlist/add/{self.sample_product_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "productIds" in data and self.sample_product_id in data["productIds"]:
                    self.log_result("Wishlist Add", True, f"Added product to wishlist. Total items: {len(data['productIds'])}")
                    return True
                else:
                    self.log_result("Wishlist Add", False, f"Product not added to wishlist: {data}")
                    return False
            else:
                self.log_result("Wishlist Add", False, f"Add to wishlist failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Wishlist Add", False, f"Exception adding to wishlist: {str(e)}")
            return False
    
    def test_wishlist_get(self):
        """Test get wishlist"""
        print("\n=== Testing Wishlist - Get Wishlist ===")
        
        if not self.auth_token:
            self.log_result("Wishlist Get", False, "No auth token available")
            return False
            
        try:
            response = self.make_request("GET", "/wishlist")
            
            if response.status_code == 200:
                data = response.json()
                if "productIds" in data:
                    items_count = len(data["productIds"])
                    self.log_result("Wishlist Get", True, f"Retrieved wishlist with {items_count} items")
                    return True
                else:
                    self.log_result("Wishlist Get", False, f"Invalid wishlist response format: {data}")
                    return False
            else:
                self.log_result("Wishlist Get", False, f"Get wishlist failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Wishlist Get", False, f"Exception getting wishlist: {str(e)}")
            return False
    
    def test_cart_remove(self):
        """Test remove product from cart"""
        print("\n=== Testing Cart - Remove Product ===")
        
        if not self.auth_token:
            self.log_result("Cart Remove", False, "No auth token available")
            return False
            
        if not self.sample_product_id:
            self.log_result("Cart Remove", False, "No sample product ID available")
            return False
            
        try:
            response = self.make_request("DELETE", f"/cart/remove/{self.sample_product_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "items" in data:
                    # Check that the product is no longer in cart
                    product_in_cart = any(item["productId"] == self.sample_product_id for item in data["items"])
                    if not product_in_cart:
                        self.log_result("Cart Remove", True, f"Removed product from cart. Remaining items: {len(data['items'])}")
                        return True
                    else:
                        self.log_result("Cart Remove", False, "Product still in cart after removal")
                        return False
                else:
                    self.log_result("Cart Remove", False, f"Invalid cart remove response: {data}")
                    return False
            else:
                self.log_result("Cart Remove", False, f"Remove from cart failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Cart Remove", False, f"Exception removing from cart: {str(e)}")
            return False
    
    def test_wishlist_remove(self):
        """Test remove product from wishlist"""
        print("\n=== Testing Wishlist - Remove Product ===")
        
        if not self.auth_token:
            self.log_result("Wishlist Remove", False, "No auth token available")
            return False
            
        if not self.sample_product_id:
            self.log_result("Wishlist Remove", False, "No sample product ID available")
            return False
            
        try:
            response = self.make_request("DELETE", f"/wishlist/remove/{self.sample_product_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "productIds" in data:
                    if self.sample_product_id not in data["productIds"]:
                        self.log_result("Wishlist Remove", True, f"Removed product from wishlist. Remaining items: {len(data['productIds'])}")
                        return True
                    else:
                        self.log_result("Wishlist Remove", False, "Product still in wishlist after removal")
                        return False
                else:
                    self.log_result("Wishlist Remove", False, f"Invalid wishlist remove response: {data}")
                    return False
            else:
                self.log_result("Wishlist Remove", False, f"Remove from wishlist failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Wishlist Remove", False, f"Exception removing from wishlist: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run complete test suite"""
        print(f"🚀 Starting Westside E-commerce Backend API Tests")
        print(f"🌐 Base URL: {BASE_URL}")
        print(f"👤 Test User: {TEST_USER['email']}")
        print("=" * 60)
        
        # Test sequence following user journey
        tests = [
            # Authentication flow
            self.test_auth_register,
            self.test_auth_login,
            self.test_auth_me,
            
            # Browse products
            self.test_categories,
            self.test_products_all,
            self.test_products_filter_category,
            self.test_product_by_id,
            
            # Cart operations
            self.test_cart_add,
            self.test_cart_get,
            self.test_cart_update,
            
            # Wishlist operations
            self.test_wishlist_add,
            self.test_wishlist_get,
            
            # Cleanup operations
            self.test_cart_remove,
            self.test_wishlist_remove,
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                if test():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"❌ FAIL {test.__name__}: Unexpected error - {str(e)}")
                failed += 1
        
        # Print summary
        print("\n" + "=" * 60)
        print("🏁 TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"📊 Total: {passed + failed}")
        print(f"📈 Success Rate: {(passed / (passed + failed) * 100):.1f}%")
        
        if failed == 0:
            print("\n🎉 All tests passed! Backend APIs are working correctly.")
            return True
        else:
            print(f"\n⚠️  {failed} test(s) failed. Please check the issues above.")
            return False

def main():
    """Main function to run tests"""
    tester = APITester()
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()