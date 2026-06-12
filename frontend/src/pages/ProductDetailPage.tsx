import { useEffect, useState } from 'react';
import { isAxiosError } from 'axios';
import { useParams } from 'react-router-dom';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import type { Product } from '../api/types';

export default function ProductDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const [product, setProduct] = useState<Product | null>(null);
  const [quantity, setQuantity] = useState(1);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    api.get<Product>(`/products/${id}/`).then(({ data }) => setProduct(data));
  }, [id]);

  if (!product) return <p className="status">Loading…</p>;

  async function addToCart() {
    setMessage('');
    setError('');
    try {
      await api.post('/cart/items/', { product_id: product!.id, quantity });
      setMessage('Added to cart.');
    } catch (err) {
      if (isAxiosError(err) && err.response) {
        setError(Object.values(err.response.data).flat().join(' '));
      } else {
        setError('Could not add to cart.');
      }
    }
  }

  return (
    <div className="card detail">
      <img src={product.image} alt={product.title} />
      <div>
        <h1>{product.title}</h1>
        <p className="seller">Sold by {product.seller}</p>
        <p>{product.description}</p>
        <p className="price">฿{product.unit_price}</p>
        <p className={product.in_stock ? 'stock' : 'stock out'}>
          {product.in_stock ? `${product.quantity} in stock` : 'Out of stock'}
        </p>
        {user?.role === 'buyer' && product.in_stock && (
          <div className="add-to-cart">
            <input
              type="number"
              min={1}
              max={product.quantity}
              value={quantity}
              onChange={(e) => setQuantity(Number(e.target.value))}
            />
            <button onClick={addToCart}>Add to cart</button>
          </div>
        )}
        {message && <p className="success">{message}</p>}
        {error && <p className="error">{error}</p>}
      </div>
    </div>
  );
}
