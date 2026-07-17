import api from './index';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  display_name: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: UserProfile;
}

export interface UserProfile {
  id: string;
  email: string;
  display_name: string;
  avatar_url: string;
  bio: string;
  level: number;
  xp: number;
  observations_count: number;
  species_count: number;
  countries_count: number;
  created_at: string;
}

export const authApi = {
  login: (data: LoginRequest) => api.post<AuthResponse>('/auth/login', data),
  register: (data: RegisterRequest) => api.post<AuthResponse>('/auth/register', data),
  getProfile: () => api.get<UserProfile>('/auth/me'),
  updateProfile: (data: Partial<UserProfile>) => api.put<UserProfile>('/auth/me', data),
  refreshToken: () => api.post<{ access_token: string }>('/auth/refresh', {}),
};
