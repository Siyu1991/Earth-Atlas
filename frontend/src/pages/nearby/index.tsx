import { View, Text, ScrollView } from '@tarojs/components';
import { useState } from 'react';
import ObservationCard from '../../components/ObservationCard';
import { mockObservations } from '../../api/observations';
import './index.scss';

const SPECIES_FILTERS = [
  { key: 'all', label: 'All' },
  { key: 'birds', label: 'Birds' },
  { key: 'mammals', label: 'Mammals' },
  { key: 'plants', label: 'Plants' },
  { key: 'fungi', label: 'Fungi' },
  { key: 'insects', label: 'Insects' },
];

export default function NearbyPage() {
  const [activeFilter, setActiveFilter] = useState('all');

  return (
    <View className='nearby'>
      {/* Map Preview */}
      <View className='nearby__map'>
        <View className='nearby__map-placeholder'>
          <View className='nearby__map-grid' />
          <View className='nearby__map-pins'>
            {mockObservations.map((obs, idx) => (
              <View
                key={obs.id}
                className='nearby__map-pin'
                style={{ left: `${30 + idx * 20}%`, top: `${40 + (idx % 2) * 15}%` }}
              >
                <View className='nearby__map-pin-dot' />
              </View>
            ))}
          </View>
          <View className='nearby__map-center'>
            <View className='nearby__map-center-dot' />
          </View>
          <Text className='nearby__map-text'>📍 Your Location</Text>
        </View>
      </View>

      {/* Species Filter Tabs */}
      <View className='nearby__filters'>
        <ScrollView scrollX enhanced showScrollbar={false}>
          {SPECIES_FILTERS.map((filter) => (
            <View
              key={filter.key}
              className={`nearby__filter ${activeFilter === filter.key ? 'nearby__filter--active' : ''}`}
              onClick={() => setActiveFilter(filter.key)}
            >
              <Text className='nearby__filter-text'>{filter.label}</Text>
            </View>
          ))}
        </ScrollView>
      </View>

      {/* Live Activity Indicator */}
      <View className='nearby__live'>
        <View className='nearby__live-dot' />
        <Text className='nearby__live-text'>12 observations near you in the last hour</Text>
      </View>

      {/* Observation Feed */}
      <ScrollView scrollY className='nearby__feed' enhanced showScrollbar={false}>
        {mockObservations.map((obs) => (
          <View key={obs.id} className='nearby__card-wrapper'>
            <View className='nearby__distance'>
              <Text className='nearby__distance-text'>
                {(Math.random() * 5 + 0.1).toFixed(1)} km away
              </Text>
            </View>
            <ObservationCard
              observation={obs}
              onClick={(id) => console.log('observation clicked', id)}
              onLike={(id) => console.log('observation liked', id)}
            />
          </View>
        ))}
        <View className='nearby__bottom-spacer' />
      </ScrollView>
    </View>
  );
}
