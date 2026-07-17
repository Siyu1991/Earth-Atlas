import Taro from '@tarojs/taro';

const BASE_URL = 'http://localhost:8000/api/v1';

interface RequestOptions extends Omit<RequestInit, 'method'> {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const token = Taro.getStorageSync('access_token');
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  try {
    const res = await Taro.request({
      url: `${BASE_URL}${path}`,
      method: options.method || 'GET',
      data: options.body ? JSON.parse(options.body as string) : undefined,
      header: headers,
    });

    if (res.statusCode === 401) {
      Taro.removeStorageSync('access_token');
      Taro.navigateTo({ url: '/pages/profile/index' });
      throw new Error('Unauthorized');
    }

    if (res.statusCode >= 400) {
      throw new Error(`API Error: ${res.statusCode} - ${JSON.stringify(res.data)}`);
    }

    return res.data as T;
  } catch (err) {
    console.error(`API request failed: ${path}`, err);
    throw err;
  }
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, data: unknown) =>
    request<T>(path, { method: 'POST', body: JSON.stringify(data) }),
  put: <T>(path: string, data: unknown) =>
    request<T>(path, { method: 'PUT', body: JSON.stringify(data) }),
  patch: <T>(path: string, data: unknown) =>
    request<T>(path, { method: 'PATCH', body: JSON.stringify(data) }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
};

export default api;
