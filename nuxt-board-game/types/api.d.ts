// types/api.d.ts
export type LoginResponse = {
  access: string;
  refresh: string;
};


export interface Cafe {
  cafe_id: number;
  name: string;
  address: string;
  created_at: string;
}

export interface UserResponse {
  user_id: number;
  cafe: Cafe | null;
  email: string;
  username: string;
  password: string;
  role: string;
  first_name: string;
  last_name: string;
}
