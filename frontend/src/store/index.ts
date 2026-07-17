import { createContext, useContext } from 'react';

export interface AppState {
  isloggedIn: boolean;
  user: {
    id: string;
    display_name: string;
    avatar_url: string;
    level: number;
  } | null;
  loading: boolean;
  theme: 'light' | 'dark';
}

export const defaultState: AppState = {
  isloggedIn: false,
  user: null,
  loading: false,
  theme: 'light',
};

export type AppAction =
  | { type: 'SET_LOGGED_IN'; payload: boolean }
  | { type: 'SET_USER'; payload: AppState['user'] }
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'LOGOUT' };

export function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case 'SET_LOGGED_IN':
      return { ...state, isloggedIn: action.payload };
    case 'SET_USER':
      return { ...state, user: action.payload, isloggedIn: !!action.payload };
    case 'SET_LOADING':
      return { ...state, loading: action.payload };
    case 'LOGOUT':
      return { ...state, isloggedIn: false, user: null };
    default:
      return state;
  }
}

export const AppContext = createContext<{
  state: AppState;
  dispatch: React.Dispatch<AppAction>;
}>({
  state: defaultState,
  dispatch: () => null,
});

export function useAppContext() {
  return useContext(AppContext);
}
