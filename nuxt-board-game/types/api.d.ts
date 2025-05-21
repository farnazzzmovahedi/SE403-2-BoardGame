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
  year_published: string;
  min_players: number;
  max_players: number;
  play_time_minutes: number;
  min_age: number;
  description: string;
  users_rated: number;
  rating_average: number;
  bgg_rank: number;
  complexity_average: string;
  owned_users: number;
  mechanics: string[];
  domains: string[];
};

export type GameItemResponse = {
  cafe_game_id: number;
  cafe: number;
  game: string;
  game_detail: Boardgame;
  count: number;
  in_use: number;
};

export type TableInfo = {
  table_id: number;
  table_number: number;
  capacity: number;
  status: string;
};

export type AddTableRequest = {
  table_number: number;
  capacity: number;
};

export type ReservationInfo = {
  table_number: string;
  customer_name: string | null;
  customer_phone: string | null;
  start_date: string ;
  start_clock: string ;
  end_date: string | null;
  end_clock: string | null;
  number_of_people: number | null;
  status: string | null;
  created_date: string | null;
  created_clock: string | null;
  cafe_game_id: steing | null;
};

export type SessionInfo = {
  table_number: string;
  customer_name: string | null;
  start_date: string ;
  start_clock: string ;
  end_date: string | null;
  end_clock: string | null;
  number_of_people: number | null;
  status: string | null;
  games: GameItemResponse[];
  customers: Customer[]; 
};

export type Customer = {
  name: string;
  session: SessionInfo;
  arrive_date: string;
  arrive_clock: string;
  exit_date: string;
  exit_clock: string;
}
export type NewEmployeeRequest = {
  username: string;
  email: string;
  password: string;
  password_confirm: string;
  first_name: string;
  last_name: string;
};
