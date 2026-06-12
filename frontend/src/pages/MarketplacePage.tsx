import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client';
import type { Paginated, Product } from '../api/types';

export default function MarketplacePage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [search, setSearch] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [inStockOnly, setInStockOnly] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const params: Record<string, string> = {};
    if (search) params.search = search;
    if (maxPrice) params.max_price = maxPrice;
    if (inStockOnly) params.in_stock = 'true';

    setLoading(true);
    api
      .get<Paginated<Product>>('/products/', { params })
      .then(({ data }) => setProducts(data.results))
      .finally(() => setLoading(false));
  }, [search, maxPrice, inStockOnly]);

  return (
    <div>
      <h1>Marketplace</h1>
      <div className="filters">
        <input
          placeholder="Search products…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <input
          type="number"
          placeholder="Max price"
          min="0"
          value={maxPrice}
          onChange={(e) => setMaxPrice(e.target.value)}
        />
        <label className="checkbox">
          <input
            type="checkbox"
            checked={inStockOnly}
            onChange={(e) => setInStockOnly(e.target.checked)}
          />
          In stock only
        </label>
      </div>
      {loading ? (
        <p className="status">Loading…</p>
      ) : products.length === 0 ? (
        <p className="status">No products found.</p>
      ) : (
        <div className="grid">
          {products.map((product) => (
            <Link key={product.id} to={`/products/${product.id}`} className="card product-card">
              <img src={product.image} alt={product.title} />
              <h2>{product.title}</h2>
              <p className="price">฿{product.unit_price}</p>
              <p className={product.in_stock ? 'stock' : 'stock out'}>
                {product.in_stock ? `${product.quantity} in stock` : 'Out of stock'}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
