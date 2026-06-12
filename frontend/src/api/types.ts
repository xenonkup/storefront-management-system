export type Role = 'seller' | 'buyer';

export interface User {
  id: number;
  username: string;
  email: string;
  role: Role;
}

export interface Product {
  id: number;
  seller: string;
  title: string;
  description: string;
  image: string;
  unit_price: string;
  quantity: number;
  in_stock: boolean;
  created_at: string;
  updated_at: string;
}

export interface CartItem {
  id: number;
  product: Product;
  quantity: number;
}

export interface Cart {
  id: number;
  items: CartItem[];
  total: string;
}

export interface OrderItem {
  id: number;
  product: number;
  title: string;
  quantity: number;
  unit_price: string;
}

export interface Order {
  id: number;
  status: string;
  created_at: string;
  items: OrderItem[];
  total: string;
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
