import api from './index';

export interface Species {
  id: string;
  common_name: string;
  scientific_name: string;
  kingdom: string;
  phylum: string;
  class: string;
  order: string;
  family: string;
  genus: string;
  species: string;
  conservation_status: string;
  description: string;
  habitat: string;
  diet: string;
  behavior: string;
  lifespan: string;
  weight: string;
  length: string;
  image_url: string;
  gallery: string[];
  audio_url: string;
  distribution: string[];
  observations_count: number;
  tags: string[];
}

export interface SpeciesListResponse {
  items: Species[];
  total: number;
  page: number;
  page_size: number;
}

export interface SpeciesSearchParams {
  q?: string;
  kingdom?: string;
  conservation_status?: string;
  page?: number;
  page_size?: number;
}

export const speciesApi = {
  list: (params?: SpeciesSearchParams) => {
    const query = new URLSearchParams();
    if (params) {
      Object.entries(params).forEach(([key, val]) => {
        if (val !== undefined) query.set(key, String(val));
      });
    }
    return api.get<SpeciesListResponse>(`/species?${query.toString()}`);
  },
  get: (id: string) => api.get<Species>(`/species/${id}`),
  search: (q: string) => api.get<SpeciesListResponse>(`/species/search?q=${encodeURIComponent(q)}`),
  getDailyFeatured: () => api.get<Species>('/species/featured/daily'),
  getRelated: (id: string) => api.get<Species[]>(`/species/${id}/related`),
  getDistribution: (id: string) => api.get<{ lat: number; lng: number }[]>(`/species/${id}/distribution`),
};

export const mockSpecies: Species = {
  id: '1',
  common_name: 'Red Panda',
  scientific_name: 'Ailurus fulgens',
  kingdom: 'Animalia',
  phylum: 'Chordata',
  class: 'Mammalia',
  order: 'Carnivora',
  family: 'Ailuridae',
  genus: 'Ailurus',
  species: 'A. fulgens',
  conservation_status: 'EN',
  description: 'The red panda is a small arboreal mammal native to the eastern Himalayas and southwestern China. It is the only living member of the family Ailuridae. With its reddish-brown fur, long bushy tail, and waddling gait, the red panda is one of the most recognizable animals in the world.',
  habitat: 'Temperate forests with bamboo understories in the Himalayas and mountains of southwestern China at elevations between 2,200 and 4,800 meters.',
  diet: 'Primarily bamboo leaves and shoots, supplemented with fruits, acorns, roots, eggs, insects, and small animals.',
  behavior: 'Solitary and predominantly nocturnal. Excellent climbers that spend most of their time in trees. They communicate through body language and a variety of vocalizations.',
  lifespan: '8-12 years in the wild, up to 15 years in captivity.',
  weight: '3-6 kg',
  length: '50-64 cm body, 28-49 cm tail',
  image_url: 'https://images.unsplash.com/photo-1590005024862-6b67679c7bdf?w=800',
  gallery: [],
  audio_url: '',
  distribution: [],
  observations_count: 12847,
  tags: ['mammal', 'endangered', 'bamboo', 'asia', 'arboreal'],
};
