import { useEffect, useState } from 'react';
import { isAxiosError } from 'axios';
import { useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import type { Cart } from '../api/types';

export default function CartPage() {
  const [cart, setCart] = useState<Cart | null>(null);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  function load() {
    api.get<Cart>('/cart/').then(({ data }) => setCart(data));
  }

  useEffect(load, []);

  if (!cart) return <p className="status">Loading…</p>;

  async function updateQuantity(itemId: number, quantity: number) {
    setError('');
    try {
      await api.patch(`/cart/items/${itemId}/`, { quantity });
      load();
    } catch (err) {
      if (isAxiosError(err) && err.response) {
        setError(Object.values(err.response.data).flat().join(' '));
      }
    }
  }

  async function removeItem(itemId: number) {
    await api.delete(`/cart/items/${itemId}/`);
    load();
  }

  async function checkout() {
    setError('');
    try {
      await api.post('/checkout/');
      navigate('/orders');
    } catch (err) {
      if (isAxiosError(err) && err.response) {
        setError(Object.values(err.response.data).flat().join(' '));
      } else {
        setError('Checkout failed.');
      }
    }
  }

  return (
    <div>
      <h1>Cart</h1>
      {error && <p className="error">{error}</p>}
      {cart.items.length === 0 ? (
        <p className="status">Your cart is empty.</p>
      ) : (
        <>
          <table className="cart-table">
            <thead>
              <tr>
                <th>Product</th>
                <th>Price</th>
                <th>Quantity</th>
                <th>Subtotal</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {cart.items.map((item) => (
                <tr key={item.id}>
                  <td>{item.product.title}</td>
                  <td>฿{item.product.unit_price}</td>
                  <td>
                    <input
                      type="number"
                      min={1}
                      max={item.product.quantity}
                      value={item.quantity}
                      onChange={(e) => updateQuantity(item.id, Number(e.target.value))}
                    />
                  </td>
                  <td>฿{(Number(item.product.unit_price) * item.quantity).toFixed(2)}</td>
                  <td>
                    <button className="danger" onClick={() => removeItem(item.id)}>
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="total">Total: ฿{cart.total}</p>
          <button onClick={checkout}>Checkout</button>
        </>
      )}
    </div>
  );
}
