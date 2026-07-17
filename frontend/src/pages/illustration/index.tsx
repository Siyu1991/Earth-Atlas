import { View, Text, Image, ScrollView } from '@tarojs/components';
import { useState } from 'react';
import './index.scss';

const VIEW_MODES = [
  { key: 'anatomy', label: 'Anatomy', icon: '🔬' },
  { key: 'skeleton', label: 'Skeleton', icon: '🦴' },
  { key: 'morphology', label: 'Morphology', icon: '🧬' },
  { key: 'lifecycle', label: 'Life Cycle', icon: '🔄' },
];

const ANATOMY_LABELS = [
  { id: '1', name: 'Cranium', x: 45, y: 15 },
  { id: '2', name: 'Vertebral Column', x: 55, y: 30 },
  { id: '3', name: 'Rib Cage', x: 40, y: 35 },
  { id: '4', name: 'Pelvic Girdle', x: 55, y: 50 },
  { id: '5', name: 'Femur', x: 50, y: 65 },
  { id: '6', name: 'Tail Vertebrae', x: 70, y: 55 },
];

export default function IllustrationPage() {
  const [activeMode, setActiveMode] = useState('anatomy');
  const [showLabels, setShowLabels] = useState(true);
  const [showAR, setShowAR] = useState(false);

  return (
    <View className='illustration'>
      {/* Illustration View */}
      <View className='illustration__viewport'>
        <View className='illustration__canvas'>
          <View className='illustration__placeholder'>
            <Text className='illustration__placeholder-icon'>🎨</Text>
            <Text className='illustration__placeholder-text'>Scientific Illustration</Text>
            <Text className='illustration__placeholder-sub'>Museum-quality detailed rendering</Text>
          </View>

          {/* Labels Overlay */}
          {showLabels && activeMode === 'anatomy' && (
            <View className='illustration__labels'>
              {ANATOMY_LABELS.map((label) => (
                <View
                  key={label.id}
                  className='illustration__label'
                  style={{ left: `${label.x}%`, top: `${label.y}%` }}
                >
                  <View className='illustration__label-dot' />
                  <View className='illustration__label-line' />
                  <View className='illustration__label-text'>
                    <Text className='illustration__label-name'>{label.name}</Text>
                  </View>
                </View>
              ))}
            </View>
          )}
        </View>
      </View>

      {/* View Mode Selector */}
      <View className='illustration__modes'>
        {VIEW_MODES.map((mode) => (
          <View
            key={mode.key}
            className={`illustration__mode ${activeMode === mode.key ? 'illustration__mode--active' : ''}`}
            onClick={() => setActiveMode(mode.key)}
          >
            <Text className='illustration__mode-icon'>{mode.icon}</Text>
            <Text className='illustration__mode-label'>{mode.label}</Text>
          </View>
        ))}
      </View>

      {/* Controls */}
      <View className='illustration__controls'>
        <View className='illustration__control-row'>
          <View
            className={`illustration__toggle ${showLabels ? 'illustration__toggle--active' : ''}`}
            onClick={() => setShowLabels(!showLabels)}
          >
            <Text className='illustration__toggle-icon'>🏷️</Text>
            <Text className='illustration__toggle-text'>Labels</Text>
          </View>

          <View className='illustration__btn' onClick={() => setShowAR(!showAR)}>
            <Text className='illustration__btn-icon'>📱</Text>
            <Text className='illustration__btn-text'>AR Viewer</Text>
          </View>

          <View className='illustration__btn'>
            <Text className='illustration__btn-icon'>🌐</Text>
            <Text className='illustration__btn-text'>3D Viewer</Text>
          </View>
        </View>
      </View>

      {/* Educational Mode */}
      <View className='illustration__edu'>
        <View className='illustration__edu-header'>
          <Text className='illustration__edu-title'>📚 Educational Mode</Text>
        </View>
        <View className='illustration__edu-content'>
          <Text className='illustration__edu-text'>
            Tap on any labeled part to learn about its function and significance in the species' anatomy.
          </Text>
          <View className='illustration__edu-facts'>
            <View className='illustration__edu-fact'>
              <Text className='illustration__edu-fact-label'>Total Bones</Text>
              <Text className='illustration__edu-fact-value'>~220</Text>
            </View>
            <View className='illustration__edu-fact'>
              <Text className='illustration__edu-fact-label'>Muscle Groups</Text>
              <Text className='illustration__edu-fact-value'>~450</Text>
            </View>
            <View className='illustration__edu-fact'>
              <Text className='illustration__edu-fact-label'>Unique Features</Text>
              <Text className='illustration__edu-fact-value'>6</Text>
            </View>
          </View>
        </View>
      </View>
    </View>
  );
}
