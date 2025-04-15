// types/api.d.ts
export type LoginResponse = {
  access: string;
  refresh: string;
};

export interface UserResponse {
  user_id: number;
  cafe: Cafe | null;
  username: string;
  role: string;
  created_at: string;
}

export interface Cafe {
  cafe_id: number;
  name: string;
  address: string;
  created_at: string;
}
