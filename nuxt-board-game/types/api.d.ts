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
  hourly_rate: number;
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
  description: string;
  image_url: string;
  image_file: File | null;
};

export type GameItemResponse = {
  cafe_game_id: number;
  cafe: number;
  game: string;
  game_detail: Boardgame;
  count: number;
  in_use: number;
  ai_description: string;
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
  start_date: string;
  start_clock: string;
  end_date: string | null;
  end_clock: string | null;
  number_of_people: number | null;
  status: string | null;
  created_date: string | null;
  created_clock: string | null;
  cafe_game_id: steing | null;
};

export type SessionListItem = {
  session_id: number;
  table_number: number;
  cafe_name: string;
  customers_num: number;
  start_date: string;
  start_time: string;
  end_date: string | null;
  end_time: string | null;
  games: GameSessionInfo[] | null;
};

export type GameSessionInfo = {
  cafe_game_id: integer;
  name: string;
};

export type Customer = {
  name: string;
  session: SessionInfo;
  arrive_date: string;
  arrive_clock: string;
  exit_date: string;
  exit_clock: string;
};
export type NewEmployeeRequest = {
  username: string;
  email: string;
  password: string;
  password_confirm: string;
  first_name: string;
  last_name: string;
};

export type CreateSessionRequest = {
  table_id: number;
  reservation_id?: number;
  start_date: string;
  start_time: string;
  customer_count: number;
  games: number[] | null;
};

export type ReservationListItem = {
  reservation_id: number;
  table_number: number;
  customer_name: string;
  start_date: string;
  start_time: string;
  number_of_people: number;
  status: string;
};

export interface SessionCustomer {
  customer_id?: number| null;
  name: string | null;
  join_time: string;
  leave_time: string | null;
}

export interface SessionDetailResponse {
  session_id: number;
  table_id: number;
  table_number: number;
  start_date: string;
  start_time: string;
  end_date: string | null;
  end_time: string | null;
  customers: SessionCustomer[];
  games: number[];
}

export interface UpdateSessionRequest {
  end_date?: string;
  end_time?: string;
  customers: SessionCustomer[];
  games: number[];
}

export interface InvoiceItem {
  customer_name: string;
  join_time: string;
  leave_time: string;
  duration_hours: number;
  amount: number;
}

export interface InvoiceDetails {
  items: InvoiceItem[];
  total_amount: number;
  discount_percent: number;
  hourly_rate: number;
}

export interface InvoiceResponse {
  invoice_id: number;
  session_id: number;
  total_amount: number;
  discount_percent: number;
  hourly_rate: number;
  details: InvoiceDetails;
}

export interface CreateInvoiceRequest {
  session_id: number;
  discount_percent: number;
}
