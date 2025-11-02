import React, { useState, useEffect } from 'react';
import { Heart, ShoppingBag } from 'lucide-react';
import { useCart } from '../contexts/CartContext';
import { useWishlist } from '../contexts/WishlistContext';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ProductGrid = () => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const { addToCart } = useCart();
  const { isInWishlist, addToWishlist, removeFromWishlist } = useWishlist();

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      const response = await axios.get(`${API}/products?limit=12`);
      setProducts(response.data.products);
    } catch (error) {
      console.error('Error fetching products:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleToggleWishlist = async (productId, e) => {
    e.stopPropagation();
    if (isInWishlist(productId)) {
      await removeFromWishlist(productId);
    } else {
      await addToWishlist(productId);
    }
  };

  const handleAddToCart = async (productId, e) => {
    e.stopPropagation();
    const result = await addToCart(productId, 1);
    if (result.success) {
      // Show success toast (simplified with alert for now)
      alert('Added to cart!');
    }
  };

  if (loading) {
    return (
      <section className=\"py-12 md:py-16 bg-gray-50\">
        <div className=\"max-w-[1920px] mx-auto px-6 text-center\">
          <p className=\"text-gray-600\">Loading products...</p>
        </div>
      </section>
    );
  }

  return (
    <section className="py-12 md:py-16 bg-gray-50">
      <div className="max-w-[1920px] mx-auto px-6">
        <div className="text-center mb-12">
          <h2 className="text-3xl md:text-4xl font-serif italic text-gray-800 mb-4">
            New Arrivals
          </h2>
          <p className="text-gray-600">Discover the latest trends in fashion</p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
          {products.map((product) => (
            <div
              key={product.id}
              className="bg-white rounded-lg overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300 group"
            >
              <div className="relative aspect-[3/4] overflow-hidden">
                <img
                  src={product.image}
                  alt={product.name}
                  className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
                />
                {product.isNew && (
                  <span className="absolute top-3 left-3 bg-green-600 text-white text-xs px-2 py-1 rounded">
                    NEW
                  </span>
                )}
                {product.discount && (
                  <span className="absolute top-3 right-3 bg-red-600 text-white text-xs px-2 py-1 rounded">
                    {product.discount}% OFF
                  </span>
                )}
                
                {/* Hover Actions */}
                <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex items-center justify-center gap-3">
                  <button
                    onClick={(e) => handleToggleWishlist(product.id, e)}
                    className="p-3 bg-white rounded-full hover:bg-gray-100 transition-colors"
                  >
                    <Heart
                      size={20}
                      className={isInWishlist(product.id) ? 'fill-red-500 text-red-500' : 'text-gray-800'}
                    />
                  </button>
                  <button
                    onClick={(e) => handleAddToCart(product.id, e)}
                    className="p-3 bg-white rounded-full hover:bg-gray-100 transition-colors"
                  >
                    <ShoppingBag size={20} className="text-gray-800" />
                  </button>
                </div>
              </div>

              <div className="p-4">
                <p className="text-xs text-gray-500 mb-1">{product.category}</p>
                <h3 className="text-sm md:text-base font-medium text-gray-800 mb-2 line-clamp-2">
                  {product.name}
                </h3>
                <div className="flex items-center gap-2">
                  <span className="text-lg font-bold text-gray-900">₹{product.price}</span>
                  {product.originalPrice && (
                    <span className="text-sm text-gray-500 line-through">₹{product.originalPrice}</span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="text-center mt-12">
          <button className="px-8 py-3 border-2 border-gray-800 text-gray-800 rounded hover:bg-gray-800 hover:text-white transition-all duration-300 font-medium">
            View All Products
          </button>
        </div>
      </div>
    </section>
  );
};

export default ProductGrid;