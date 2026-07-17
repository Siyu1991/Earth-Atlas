import { View, Text, Image, ScrollView } from '@tarojs/components';
import { useState, useEffect } from 'react';
import Taro, { useDidShow } from '@tarojs/taro';
import SearchBar from '../../components/SearchBar';
import CategoryChips from '../../components/CategoryChips';
import StatItem from '../../components/StatItem';
import SpeciesCard from '../../components/SpeciesCard';
import Loading from '../../components/Loading';
import { speciesApi, mockSpecies } from '../../api/species';
import type { Species } from '../../api/species';
import './index.scss';

const CATEGORIES = [
  { key: 'all', label: 'All', icon: '🌍' },
  { key: 'animals', label: 'Animals', icon: '🐾' },
  { key: 'plants', label: 'Plants', icon: '🌿' },
  { key: 'fungi', label: 'Fungi', icon: '🍄' },
  { key: 'insects', label: 'Insects', icon: '🦋' },
  { key: 'marine', label: 'Marine', icon: '🐠' },
];

export default function HomePage() {
  const [featured, setFeatured] = useState<Species>(mockSpecies);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  useDidShow(() => {
    loadFeatured();
  });

  const loadFeatured = async () => {
    setLoading(true);
    try {
      const data = await speciesApi.getDailyFeatured();
      setFeatured(data);
    } catch {
      setFeatured(mockSpecies);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (value: string) => {
    setSearchQuery(value);
    if (value) {
      Taro.navigateTo({ url: `/pages/species/index?q=${encodeURIComponent(value)}` });
    }
  };

  const handleSpeciesClick = (id: string) => {
    Taro.navigateTo({ url: `/pages/species/index?id=${id}` });
  };

  return (
    <View className='home'>
      <ScrollView scrollY className='home__scroll' enhanced showScrollbar={false}>
        <View className='home__content'>
          {/* Status Bar Placeholder */}
          <View className='home__status-bar' />

          {/* Header */}
          <View className='home__header'>
            <View className='home__header-left'>
              <Text className='home__logo'>🌍</Text>
              <Text className='home__title'>Earth Atlas</Text>
            </View>
            <View className='home__header-right'>
              <Text className='home__bell'>🔔</Text>
            </View>
          </View>

          {/* Daily Featured Species */}
          <View className='home__section'>
            <Text className='home__section-label'>DAILY FEATURED SPECIES</Text>
            {loading ? (
              <Loading size='small' text='' />
            ) : (
              <View className='home__hero-card' onClick={() => handleSpeciesClick(featured.id)}>
                <Image
                  className='home__hero-image'
                  src={featured.image_url}
                  mode='aspectFill'
                />
                <View className='home__hero-overlay' />
                <View className='home__hero-info'>
                  <Text className='home__hero-name'>{featured.common_name}</Text>
                  <Text className='home__hero-scientific'>{featured.scientific_name}</Text>
                  <View className='home__hero-badge'>
                    <View className='home__hero-badge-dot' style={{ backgroundColor: '#4CAF50' }} />
                    <Text className='home__hero-badge-text'>LEAST CONCERN · IUCN</Text>
                  </View>
                </View>
              </View>
            )}
          </View>

          {/* Stats */}
          <View className='home__stats'>
            <StatItem value='2.4M+' label='Species Cataloged' icon='📚' />
            <View className='home__stats-divider' />
            <StatItem value='78.6M+' label='Observations' icon='📸' />
            <View className='home__stats-divider' />
            <StatItem value='238' label='Countries' icon='🌐' />
          </View>

          {/* Search */}
          <View className='home__search'>
            <SearchBar
              placeholder='Search species, location or taxonomy...'
              value={searchQuery}
              onChange={setSearchQuery}
              onSearch={handleSearch}
            />
          </View>

          {/* Categories */}
          <View className='home__categories'>
            <CategoryChips
              categories={CATEGORIES}
              selected={selectedCategory}
              onSelect={setSelectedCategory}
            />
          </View>

          {/* Global Biodiversity Network Status */}
          <View className='home__network'>
            <View className='home__network-header'>
              <Text className='home__network-title'>🌐 Global Biodiversity Network</Text>
              <Text className='home__network-status'>● Live</Text>
            </View>
            <View className='home__network-progress'>
              <View className='home__network-bar'>
                <View className='home__network-fill' style={{ width: '73%' }} />
              </View>
              <Text className='home__network-text'>73% of species identified worldwide</Text>
            </View>
            <View className='home__network-stats'>
              <View className='home__network-stat'>
                <Text className='home__network-stat-value'>1.2M</Text>
                <Text className='home__network-stat-label'>Active Researchers</Text>
              </View>
              <View className='home__network-stat'>
                <Text className='home__network-stat-value'>24.7K</Text>
                <Text className='home__network-stat-label'>AI Identifications Today</Text>
              </View>
            </View>
          </View>

          {/* Bottom spacing */}
          <View className='home__bottom-spacer' />
        </View>
      </ScrollView>
    </View>
  );
}
