import { View, Text, Image, ScrollView } from '@tarojs/components';
import { useState } from 'react';
import Taro from '@tarojs/taro';
import './index.scss';

const MOCK_SUGGESTIONS = [
  { id: '1', name: 'Monarch Butterfly', scientific: 'Danaus plexippus', confidence: 0.95, icon: '🦋' },
  { id: '2', name: 'Red Maple', scientific: 'Acer rubrum', confidence: 0.82, icon: '🍁' },
  { id: '3', name: 'Eastern Gray Squirrel', scientific: 'Sciurus carolinensis', confidence: 0.78, icon: '🐿️' },
];

export default function ObservePage() {
  const [isScanning, setIsScanning] = useState(false);
  const [scanComplete, setScanComplete] = useState(false);
  const [selectedSuggestion, setSelectedSuggestion] = useState<string | null>(null);
  const [locationDetected, setLocationDetected] = useState(true);

  const handleCapture = () => {
    setIsScanning(true);
    setScanComplete(false);
    setTimeout(() => {
      setIsScanning(false);
      setScanComplete(true);
    }, 2500);
  };

  const handleUpload = () => {
    Taro.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album'],
      success: () => {
        handleCapture();
      },
    });
  };

  const handleSubmit = () => {
    Taro.showToast({ title: 'Observation submitted!', icon: 'success' });
    setTimeout(() => {
      setScanComplete(false);
      setSelectedSuggestion(null);
    }, 1500);
  };

  return (
    <View className='observe'>
      {/* Camera Viewfinder */}
      <View className='observe__viewfinder'>
        <View className='observe__camera-placeholder'>
          <View className='observe__camera-gradient' />

          {/* Scanning Animation */}
          {isScanning && (
            <View className='observe__scan'>
              <View className='observe__scan-line' />
              <View className='observe__scan-corners'>
                <View className='observe__scan-corner observe__scan-corner--tl' />
                <View className='observe__scan-corner observe__scan-corner--tr' />
                <View className='observe__scan-corner observe__scan-corner--bl' />
                <View className='observe__scan-corner observe__scan-corner--br' />
              </View>
              <Text className='observe__scan-text'>AI Identifying...</Text>
            </View>
          )}

          {/* Viewfinder Grid */}
          <View className='observe__grid'>
            <View className='observe__grid-line observe__grid-line--h1' />
            <View className='observe__grid-line observe__grid-line--h2' />
            <View className='observe__grid-line observe__grid-line--v1' />
            <View className='observe__grid-line observe__grid-line--v2' />
          </View>
        </View>
      </View>

      {/* Content Area */}
      <ScrollView scrollY className='observe__content' enhanced showScrollbar={false}>
        <View className='observe__content-inner'>
          {/* Title */}
          <View className='observe__title-section'>
            <Text className='observe__title'>AI Species Identification</Text>
            <Text className='observe__subtitle'>
              Point your camera at any species for instant identification
            </Text>
          </View>

          {/* Action Buttons */}
          {!scanComplete && (
            <View className='observe__actions'>
              <View className='observe__action-btn observe__action-btn--secondary' onClick={handleUpload}>
                <Text className='observe__action-icon'>🖼️</Text>
                <Text className='observe__action-text'>Upload Photo</Text>
              </View>
              <View className='observe__action-btn observe__action-btn--primary' onClick={handleCapture}>
                <Text className='observe__action-icon'>📸</Text>
                <Text className='observe__action-text'>Capture</Text>
              </View>
            </View>
          )}

          {/* Location Detection */}
          <View className='observe__location'>
            <Text className='observe__location-icon'>📍</Text>
            <Text className='observe__location-text'>
              {locationDetected ? 'Central Park, New York, USA' : 'Detecting location...'}
            </Text>
            <View className='observe__location-status' style={{ backgroundColor: locationDetected ? '#4CAF50' : '#FF9800' }} />
          </View>

          {/* Confidence Ranking Cards */}
          {scanComplete && (
            <View className='observe__results'>
              <Text className='observe__results-title'>🔍 Species Suggestions</Text>
              {MOCK_SUGGESTIONS.map((suggestion) => (
                <View
                  key={suggestion.id}
                  className={`observe__suggestion ${selectedSuggestion === suggestion.id ? 'observe__suggestion--selected' : ''}`}
                  onClick={() => setSelectedSuggestion(suggestion.id)}
                >
                  <Text className='observe__suggestion-icon'>{suggestion.icon}</Text>
                  <View className='observe__suggestion-info'>
                    <Text className='observe__suggestion-name'>{suggestion.name}</Text>
                    <Text className='observe__suggestion-scientific'>{suggestion.scientific}</Text>
                  </View>
                  <View className='observe__suggestion-confidence'>
                    <View className='observe__suggestion-bar'>
                      <View
                        className='observe__suggestion-fill'
                        style={{ width: `${suggestion.confidence * 100}%` }}
                      />
                    </View>
                    <Text className='observe__suggestion-percent'>
                      {Math.round(suggestion.confidence * 100)}%
                    </Text>
                  </View>
                </View>
              ))}

              {/* Submit Button */}
              <View className='observe__submit' onClick={handleSubmit}>
                <Text className='observe__submit-text'>Submit Observation</Text>
              </View>
            </View>
          )}
        </View>
      </ScrollView>
    </View>
  );
}
