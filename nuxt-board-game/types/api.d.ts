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
  owend_users: number;
  mechanics: string;
  domins: string;
};

export type GameItemResponse = {
  cafe_game_id: number,
  cafe: number,
  game: string,
  game_detail: Boardgame | null,
  count: number,
  in_use: number
}

{
  "cafe_game_id": 2,
  "cafe": 1,
  "game": "Chutes and Ladders",
  "game_detail": {
      "game_id": 40685,
      "name": "Chutes and Ladders",
      "year_published": -200,
      "min_players": 2,
      "max_players": 6,
      "play_time_minutes": 30,
      "min_age": 3,
      "users_rated": 3783,
      "rating_average": 2.85567,
      "bgg_rank": 20343,
      "complexity_average": "easy",
      "owned_users": 4400,
      "mechanics": "Dice Rolling, Grid Movement, Race, Roll / Spin and Move, Square Grid",
      "domains": "Children's Games",
      "description": ""
  },
  "count": 2,
  "in_use": 0
}