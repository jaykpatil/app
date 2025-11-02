import React from 'react';
import { featuredCollections } from '../mockData';

const FeaturedCollections = () => {
  return (
    <section className="py-12 md:py-16 bg-white">
      <div className="max-w-[1920px] mx-auto px-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-0">
          {featuredCollections.map((collection) => (
            <div
              key={collection.id}
              className="relative h-[500px] md:h-[600px] overflow-hidden group cursor-pointer"
            >
              <img
                src={collection.image}
                alt={collection.title}
                className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
              
              <div className="absolute inset-0 flex flex-col justify-center items-center text-center px-8">
                <h3 className={`text-4xl md:text-6xl font-serif italic mb-2 ${collection.titleColor}`}>
                  {collection.title}
                </h3>
                <p className="text-lg text-gray-100 mb-6">
                  {collection.subtitle}
                </p>
                <button className="px-8 py-3 bg-white text-gray-900 rounded hover:bg-gray-100 transition-all duration-300 font-medium text-sm tracking-wider">
                  {collection.cta}
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default FeaturedCollections;