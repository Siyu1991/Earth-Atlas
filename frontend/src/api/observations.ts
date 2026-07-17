import api from './index';

export interface Observation {
  id: string;
  species_id: string;
  species_name: string;
  species_scientific_name: string;
  species_image: string;
  user_id: string;
  user_name: string;
  user_avatar: string;
  latitude: number;
  longitude: number;
  location_name: string;
  image_url: string;
  notes: string;
  confidence: number;
  identified_by: string;
  created_at: string;
  likes_count: number;
  comments_count: number;
  isLiked: boolean;
}

export interface ObservationListResponse {
  items: Observation[];
  total: number;
  page: number;
  page_size: number;
}

export interface NearbyParams {
  latitude: number;
  longitude: number;
  radius_km?: number;
  species_type?: string;
  page?: number;
  page_size?: number;
}

export interface CreateObservationRequest {
  species_id?: string;
  latitude: number;
  longitude: number;
  location_name: string;
  image_url: string;
  notes: string;
}

export const observationsApi = {
  list: (params?: { page?: number; page_size?: number }) => {
    const query = new URLSearchParams();
    if (params) {
      Object.entries(params).forEach(([key, val]) => {
        if (val !== undefined) query.set(key, String(val));
      });
    }
    return api.get<ObservationListResponse>(`/observations?${query.toString()}`);
  },
  get: (id: string) => api.get<Observation>(`/observations/${id}`),
  create: (data: CreateObservationRequest) =>
    api.post<Observation>('/observations', data),
  nearby: (params: NearbyParams) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, val]) => {
      if (val !== undefined) query.set(key, String(val));
    });
    return api.get<ObservationListResponse>(`/observations/nearby?${query.toString()}`);
  },
  like: (id: string) => api.post(`/observations/${id}/like`, {}),
  unlike: (id: string) => api.delete(`/observations/${id}/like`),
  identify: (imageUrl: string) =>
    api.post<{ species: string; confidence: number }[]>('/observations/identify', { image_url: imageUrl }),
};

export const mockObservations: Observation[] = [
  {
    id: '1',
    species_id: '1',
    species_name: 'Red Panda',
    species_scientific_name: 'Ailurus fulgens',
    species_image: 'https://images.unsplash.com/photo-1590005024862-6b67679c7bdf?w=400',
    user_id: 'u1',
    user_name: 'Sarah Chen',
    user_avatar: '',
    latitude: 27.9881,
    longitude: 86.925,
    location_name: 'Sagarmatha, Nepal',
    image_url: 'https://images.unsplash.com/photo-1590005024862-6b67679c7bdf?w=400',
    notes: 'Spotted a family of red pandas near the bamboo grove at dawn.',
    confidence: 0.95,
    identified_by: 'AI',
    created_at: '2026-06-19T08:30:00Z',
    likes_count: 42,
    comments_count: 8,
    isLiked: false,
  },
  {
    id: '2',
    species_id: '2',
    species_name: 'Blue Morpho Butterfly',
    species_scientific_name: 'Morpho menelaus',
    species_image: 'https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=400',
    user_id: 'u2',
    user_name: 'James Wilson',
    user_avatar: '',
    latitude: -3.4653,
    longitude: -62.2159,
    location_name: 'Manaus, Brazil',
    image_url: 'https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=400',
    notes: 'Beautiful iridescent blue wings catching the sunlight in the rainforest canopy.',
    confidence: 0.88,
    identified_by: 'AI',
    created_at: '2026-06-18T14:20:00Z',
    likes_count: 87,
    comments_count: 15,
    isLiked: true,
  },
  {
    id: '3',
    species_id: '3',
    species_name: 'Giant Sequoia',
    species_scientific_name: 'Sequoiadendron giganteum',
    species_image: 'https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?w=400',
    user_id: 'u3',
    user_name: 'Maria Garcia',
    user_avatar: '',
    latitude: 36.5759,
    longitude: -118.8293,
    location_name: 'Sequoia National Park, USA',
    image_url: 'https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?w=400',
    notes: 'Standing beneath these ancient giants, measuring over 80 meters tall.',
    confidence: 0.99,
    identified_by: 'Human',
    created_at: '2026-06-17T11:45:00Z',
    likes_count: 156,
    comments_count: 23,
    isLiked: false,
  },
];
