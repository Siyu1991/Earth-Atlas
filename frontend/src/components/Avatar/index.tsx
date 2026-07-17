import { View, Text, Image } from '@tarojs/components';
import './index.scss';

interface AvatarProps {
  src?: string;
  name?: string;
  size?: 'small' | 'medium' | 'large' | 'xlarge';
  level?: number;
  showBadge?: boolean;
}

const LEVEL_COLORS: Record<number, string> = {
  1: '#9E9E9E',
  2: '#8BC34A',
  3: '#4CAF50',
  4: '#2E7D32',
  5: '#1565C0',
  6: '#9C27B0',
  7: '#F9A825',
  8: '#F44336',
  9: '#FF9800',
  10: '#E91E63',
};

export default function Avatar({ src, name = '', size = 'medium', level, showBadge = false }: AvatarProps) {
  const sizeMap = { small: 64, medium: 80, large: 96, xlarge: 128 };
  const fontSize = { small: 24, medium: 32, large: 36, xlarge: 48 };
  const initials = name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);

  const bgColor = LEVEL_COLORS[level || 1] || '#2E7D32';

  return (
    <View className={`avatar avatar--${size}`}>
      {src ? (
        <Image className='avatar__image' src={src} mode='aspectFill' />
      ) : (
        <View className='avatar__placeholder' style={{ backgroundColor: bgColor }}>
          <Text className='avatar__initials' style={{ fontSize: fontSize[size] }}>
            {initials || '?'}
          </Text>
        </View>
      )}
      {showBadge && level && (
        <View className='avatar__level' style={{ backgroundColor: bgColor }}>
          <Text className='avatar__level-text'>{level}</Text>
        </View>
      )}
    </View>
  );
}
