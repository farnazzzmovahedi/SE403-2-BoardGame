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
  role: string;
  first_name: string;
  last_name: string;
}

export type Boardgame = {
  game_id: number;
  name: string;
  year_published: number;
  min_players: number;
  max_players: number;
  play_time_minutes: number;
  min_age: number;
  description: string;
  users_rated: number;
  rating_average: number;
  bgg_rank: number;
  complexity_average: string;
  owend_users: number;
  mechanics: string[];
  domins: string[];
};
