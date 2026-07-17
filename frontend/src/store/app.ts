import Taro from '@tarojs/taro';

const THEME_KEY = 'earth_atlas_theme';

export function getTheme(): 'light' | 'dark' {
  try {
    return Taro.getStorageSync(THEME_KEY) || 'light';
  } catch {
    return 'light';
  }
}

export function setTheme(theme: 'light' | 'dark'): void {
  Taro.setStorageSync(THEME_KEY, theme);
}

export function getRecentSearches(): string[] {
  try {
    return Taro.getStorageSync('earth_atlas_recent_searches') || [];
  } catch {
    return [];
  }
}

export function addRecentSearch(query: string): void {
  const searches = getRecentSearches();
  const filtered = searches.filter((s) => s !== query);
  filtered.unshift(query);
  Taro.setStorageSync('earth_atlas_recent_searches', filtered.slice(0, 10));
}

export function clearRecentSearches(): void {
  Taro.removeStorageSync('earth_atlas_recent_searches');
}
