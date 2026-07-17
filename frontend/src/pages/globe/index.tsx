import { View, Text } from '@tarojs/components';
import { useState } from 'react';
import './index.scss';

const LAYERS = [
  { key: 'heatmap', label: 'Heatmap', icon: '🔥', active: true },
  { key: 'life', label: 'Life', icon: '🌱', active: false },
  { key: 'data', label: 'Data', icon: '📊', active: false },
  { key: 'network', label: 'Network', icon: '🌐', active: false },
];

const SPECIES_NODES = [
  { id: '1', name: 'Amazon Rainforest', count: '40,000+', x: 30, y: 55, size: 'large' },
  { id: '2', name: 'Great Barrier Reef', count: '1,500+', x: 82, y: 65, size: 'medium' },
  { id: '3', name: 'Congo Basin', count: '10,000+', x: 52, y: 58, size: 'large' },
  { id: '4', name: 'Sundaland', count: '15,000+', x: 75, y: 52, size: 'medium' },
  { id: '5', name: 'Madagascar', count: '12,000+', x: 56, y: 70, size: 'small' },
  { id: '6', name: 'Galapagos', count: '2,900+', x: 22, y: 60, size: 'small' },
  { id: '7', name: 'Borneo', count: '15,000+', x: 78, y: 54, size: 'medium' },
  { id: '8', name: 'Arctic Tundra', count: '1,700+', x: 45, y: 15, size: 'small' },
];

export default function GlobePage() {
  const [activeLayer, setActiveLayer] = useState('heatmap');
  const [selectedNode, setSelectedNode] = useState<string | null>(null);

  return (
    <View className='globe'>
      {/* Globe Visualization */}
      <View className='globe__sphere'>
        <View className='globe__sphere-inner'>
          <View className='globe__grid' />
          <View className='globe__gradient' />

          {/* Species Nodes */}
          {SPECIES_NODES.map((node) => (
            <View
              key={node.id}
              className={`globe__node globe__node--${node.size} ${selectedNode === node.id ? 'globe__node--selected' : ''}`}
              style={{ left: `${node.x}%`, top: `${node.y}%` }}
              onClick={() => setSelectedNode(selectedNode === node.id ? null : node.id)}
            >
              <View className='globe__node-pulse' />
              <View className='globe__node-dot' />
            </View>
          ))}

          {/* Connection Lines */}
          <View className='globe__connections'>
            <View className='globe__line globe__line--1' />
            <View className='globe__line globe__line--2' />
            <View className='globe__line globe__line--3' />
          </View>
        </View>
      </View>

      {/* Species Count Overlay */}
      <View className='globe__overlay'>
        <View className='globe__count'>
          <Text className='globe__count-value'>2,400,000+</Text>
          <Text className='globe__count-label'>Species Cataloged</Text>
        </View>
      </View>

      {/* Layer Toggles */}
      <View className='globe__layers'>
        {LAYERS.map((layer) => (
          <View
            key={layer.key}
            className={`globe__layer ${activeLayer === layer.key ? 'globe__layer--active' : ''}`}
            onClick={() => setActiveLayer(layer.key)}
          >
            <Text className='globe__layer-icon'>{layer.icon}</Text>
            <Text className='globe__layer-label'>{layer.label}</Text>
          </View>
        ))}
      </View>

      {/* Zoom Controls */}
      <View className='globe__controls'>
        <View className='globe__control'>
          <Text className='globe__control-text'>+</Text>
        </View>
        <View className='globe__control'>
          <Text className='globe__control-text'>−</Text>
        </View>
      </View>

      {/* Selected Node Info */}
      {selectedNode && (
        <View className='globe__info'>
          {(() => {
            const node = SPECIES_NODES.find((n) => n.id === selectedNode);
            if (!node) return null;
            return (
              <>
                <Text className='globe__info-name'>{node.name}</Text>
                <Text className='globe__info-count'>{node.count} species</Text>
              </>
            );
          })()}
        </View>
      )}
    </View>
  );
}
