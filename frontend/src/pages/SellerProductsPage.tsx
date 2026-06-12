import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { isAxiosError } from 'axios';
import { api } from '../api/client';
import type { Paginated, Product } from '../api/types';

interface FormState {
  title: string;
  description: string;
  unit_price: string;
  quantity: string;
  image: File | null;
}

const emptyForm: FormState = {
  title: '',
  description: '',
  unit_price: '',
  quantity: '',
  image: null,
};

export default function SellerProductsPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [form, setForm] = useState<FormState>(emptyForm);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [error, setError] = useState('');

  function load() {
    api
      .get<Paginated<Product>>('/products/', { params: { mine: 'true' } })
      .then(({ data }) => setProducts(data.results));
  }

  useEffect(load, []);

  function startEdit(product: Product) {
    setEditingId(product.id);
    setForm({
      title: product.title,
      description: product.description,
      unit_price: product.unit_price,
      quantity: String(product.quantity),
      image: null,
    });
  }

  function cancelEdit() {
    setEditingId(null);
    setForm(emptyForm);
    setError('');
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError('');

    const data = new FormData();
    data.append('title', form.title);
    data.append('description', form.description);
    data.append('unit_price', form.unit_price);
    data.append('quantity', form.quantity);
    if (form.image) data.append('image', form.image);

    try {
      if (editingId) {
        await api.patch(`/products/${editingId}/`, data);
      } else {
        await api.post('/products/', data);
      }
      cancelEdit();
      load();
    } catch (err) {
      if (isAxiosError(err) && err.response) {
        setError(JSON.stringify(err.response.data));
      } else {
        setError('Save failed.');
      }
    }
  }

  async function handleDelete(id: number) {
    if (!confirm('Delete this listing?')) return;
    await api.delete(`/products/${id}/`);
    load();
  }

  return (
    <div>
      <h1>My products</h1>
      <form className="card form" onSubmit={handleSubmit}>
        <h2>{editingId ? 'Edit listing' : 'New listing'}</h2>
        {error && <p className="error">{error}</p>}
        <label>
          Title
          <input
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            required
          />
        </label>
        <label>
          Description
          <textarea
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </label>
        <label>
          Unit price
          <input
            type="number"
            step="0.01"
            min="0"
            value={form.unit_price}
            onChange={(e) => setForm({ ...form, unit_price: e.target.value })}
            required
          />
        </label>
        <label>
          Quantity
          <input
            type="number"
            min="0"
            value={form.quantity}
            onChange={(e) => setForm({ ...form, quantity: e.target.value })}
            required
          />
        </label>
        <label>
          Image {editingId && '(leave empty to keep current)'}
          <input
            type="file"
            accept="image/*"
            onChange={(e) => setForm({ ...form, image: e.target.files?.[0] ?? null })}
            required={!editingId}
          />
        </label>
        <div className="form-actions">
          <button type="submit">{editingId ? 'Save changes' : 'Create listing'}</button>
          {editingId && (
            <button type="button" onClick={cancelEdit}>Cancel</button>
          )}
        </div>
      </form>

      <div className="grid">
        {products.map((product) => (
          <div key={product.id} className="card product-card">
            <img src={product.image} alt={product.title} />
            <h2>{product.title}</h2>
            <p className="price">฿{product.unit_price}</p>
            <p className="stock">{product.quantity} in stock</p>
            <div className="form-actions">
              <button onClick={() => startEdit(product)}>Edit</button>
              <button className="danger" onClick={() => handleDelete(product.id)}>
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
