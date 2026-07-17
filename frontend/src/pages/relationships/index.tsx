import { View, Text, ScrollView } from '@tarojs/components';
import { useState } from 'react';
import './index.scss';

const RELATIONSHIP_TYPES = [
  { key: 'all', label: 'All', icon: '🔗' },
  { key: 'predation', label: 'Predation', icon: '🦊' },
  { key: 'competition', label: 'Competition', icon: '⚔️' },
  { key: 'mutualism', label: 'Mutualism', icon: '🤝' },
  { key: 'parasitism', label: 'Parasitism', icon: '🦠' },
];

const CENTRAL_SPECIES = {
  name: 'Red Panda',
  scientific: 'Ailurus fulgens',
  icon: '🦊',
  status: 'EN',
};

const CONNECTED_SPECIES = [
  { id: '1', name: 'Bamboo', icon: '🌿', type: 'mutualism', relation: 'Food Source', x: 20, y: 30 },
  { id: '2', name: 'Snow Leopard', icon: '🐆', type: 'predation', relation: 'Predator', x: 75, y: 25 },
  { id: '3', name: 'Golden Pheasant', icon: '🐦', type: 'competition', relation: 'Competitor', x: 80, y: 65 },
  { id: '4', name: 'Fleas', icon: '🦠', type: 'parasitism', relation: 'Parasite', x: 15, y: 70 },
  { id: '5', name: 'Muntjac', icon: '🦌', type: 'competition', relation: 'Competitor', x: 50, y: 80 },
  { id: '6', name: 'Birds of Prey', icon: '🦅', type: 'predation', relation: 'Predator', x: 70, y: 45 },
];

export default function RelationshipsPage() {
  const [activeFilter, setActiveFilter] = useState('all');
  const [selectedSpecies, setSelectedSpecies] = useState<string | null>(null);

  const filteredSpecies = activeFilter === 'all'
    ? CONNECTED_SPECIES
    : CONNECTED_SPECIES.filter((s) => s.type === activeFilter);

  const selectedData = selectedSpecies
    ? CONNECTED_SPECIES.find((s) => s.id === selectedSpecies)
    : null;

  return (
    <View className='relationships'>
      {/* Central Node */}
      <View className='relationships__globe'>
        <View className='relationships__central'>
          <Text className='relationships__central-icon'>{CENTRAL_SPECIES.icon}</Text>
          <Text className='relationships__central-name'>{CENTRAL_SPECIES.name}</Text>
          <Text className='relationships__central-scientific'>{CENTRAL_SPECIES.scientific}</Text>
        </View>

        {/* Connected Nodes */}
        {filteredSpecies.map((species) => (
          <View
            key={species.id}
            className={`relationships__node relationships__node--${species.type} ${selectedSpecies === species.id ? 'relationships__node--selected' : ''}`}
            style={{ left: `${species.x}%`, top: `${species.y}%` }}
            onClick={() => setSelectedSpecies(selectedSpecies === species.id ? null : species.id)}
          >
            <Text className='relationships__node-icon'>{species.icon}</Text>
            <Text className='relationships__node-name'>{species.name}</Text>
          </View>
        ))}

        {/* Connection Lines */}
        <svg className='relationships__lines' viewBox='0 0 100 100' preserveAspectRatio='none'>
          {filteredSpecies.map((species) => (
            <line
              key={species.id}
              x1='50'
              y1='50'
              x2={String(species.x)}
              y2={String(species.y)}
              stroke={
                species.type === 'predation' ? '#F44336' :
                species.type === 'mutualism' ? '#4CAF50' :
                species.type === 'competition' ? '#FF9800' :
                '#9C27B0'
              }
              strokeWidth='0.5'
              strokeDasharray={species.type === 'parasitism' ? '2,2' : 'none'}
              opacity='0.6'
            />
          ))}
        </svg>
      </View>

      {/* Relationship Type Filter */}
      <View className='relationships__filter'>
        <ScrollView scrollX enhanced showScrollbar={false}>
          {RELATIONSHIP_TYPES.map((type) => (
            <View
              key={type.key}
              className={`relationships__filter-item ${activeFilter === type.key ? 'relationships__filter-item--active' : ''}`}
              onClick={() => setActiveFilter(type.key)}
            >
              <Text className='relationships__filter-icon'>{type.icon}</Text>
              <Text className='relationships__filter-label'>{type.label}</Text>
            </View>
          ))}
        </ScrollView>
      </View>

      {/* Knowledge Graph Sidebar */}
      <View className='relationships__sidebar'>
        <Text className='relationships__sidebar-title'>Knowledge Graph</Text>
        {filteredSpecies.map((species) => (
          <View
            key={species.id}
            className={`relationships__sidebar-item ${selectedSpecies === species.id ? 'relationships__sidebar-item--active' : ''}`}
            onClick={() => setSelectedSpecies(species.id)}
          >
            <Text className='relationships__sidebar-icon'>{species.icon}</Text>
            <View className='relationships__sidebar-info'>
              <Text className='relationships__sidebar-name'>{species.name}</Text>
              <Text className='relationships__sidebar-relation'>{species.relation}</Text>
            </View>
            <View className={`relationships__sidebar-type relationships__sidebar-type--${species.type}`}>
              <Text className='relationships__sidebar-type-text'>{species.type}</Text>
            </View>
          </View>
        ))}
      </View>

      {/* Selected Species Detail */}
      {selectedData && (
        <View className='relationships__detail'>
          <Text className='relationships__detail-icon'>{selectedData.icon}</Text>
          <Text className='relationships__detail-name'>{selectedData.name}</Text>
          <Text className='relationships__detail-relation'>{selectedData.relation}</Text>
        </View>
      )}
    </View>
  );
}
