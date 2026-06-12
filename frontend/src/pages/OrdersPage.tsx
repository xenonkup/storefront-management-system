import { useEffect, useState } from 'react';
import { api } from '../api/client';
import type { Order, Paginated } from '../api/types';

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<Paginated<Order>>('/orders/')
      .then(({ data }) => setOrders(data.results))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="status">Loading…</p>;

  return (
    <div>
      <h1>My orders</h1>
      {orders.length === 0 ? (
        <p className="status">No orders yet.</p>
      ) : (
        orders.map((order) => (
          <div key={order.id} className="card order">
            <div className="order-header">
              <strong>Order #{order.id}</strong>
              <span>{new Date(order.created_at).toLocaleString()}</span>
              <span className="badge">{order.status}</span>
            </div>
            <ul>
              {order.items.map((item) => (
                <li key={item.id}>
                  {item.title} × {item.quantity} @ ฿{item.unit_price}
                </li>
              ))}
            </ul>
            <p className="total">Total: ฿{order.total}</p>
          </div>
        ))
      )}
    </div>
  );
}
