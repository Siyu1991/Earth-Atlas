import Taro from '@tarojs/taro';
import { authApi, UserProfile } from '../api/auth';

export interface AuthState {
  isLoggedIn: boolean;
  user: UserProfile | null;
  token: string | null;
}

const AUTH_KEY = 'earth_atlas_auth';

export function getStoredAuth(): AuthState {
  try {
    const stored = Taro.getStorageSync(AUTH_KEY);
    if (stored) {
      return JSON.parse(stored);
    }
  } catch {}
  return { isLoggedIn: false, user: null, token: null };
}

export function storeAuth(data: AuthState): void {
  Taro.setStorageSync(AUTH_KEY, JSON.stringify(data));
}

export function clearAuth(): void {
  Taro.removeStorageSync(AUTH_KEY);
  Taro.removeStorageSync('access_token');
}

export async function login(email: string, password: string): Promise<UserProfile> {
  const res = await authApi.login({ email, password });
  Taro.setStorageSync('access_token', res.access_token);
  storeAuth({
    isLoggedIn: true,
    user: res.user,
    token: res.access_token,
  });
  return res.user;
}

export async function loadUserProfile(): Promise<UserProfile | null> {
  try {
    const user = await authApi.getProfile();
    const stored = getStoredAuth();
    storeAuth({ ...stored, user });
    return user;
  } catch {
    return null;
  }
}
