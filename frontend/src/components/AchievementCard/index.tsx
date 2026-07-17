import { View, Text } from '@tarojs/components';
import './index.scss';

interface AchievementCardProps {
  achievement: {
    id: string;
    title: string;
    description: string;
    icon: string;
    unlocked_at: string | null;
    rarity: 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary';
  };
}

const RARITY_COLORS = {
  common: '#9E9E9E',
  uncommon: '#4CAF50',
  rare: '#1565C0',
  epic: '#9C27B0',
  legendary: '#F9A825',
};

const RARITY_LABELS = {
  common: 'Common',
  uncommon: 'Uncommon',
  rare: 'Rare',
  epic: 'Epic',
  legendary: 'Legendary',
};

export default function AchievementCard({ achievement }: AchievementCardProps) {
  const isUnlocked = !!achievement.unlocked_at;
  const rarityColor = RARITY_COLORS[achievement.rarity];

  return (
    <View className={`achievement-card ${isUnlocked ? '' : 'achievement-card--locked'}`}>
      <View className='achievement-card__icon-wrapper' style={{ borderColor: rarityColor }}>
        <Text className='achievement-card__icon'>{achievement.icon}</Text>
      </View>
      <View className='achievement-card__info'>
        <Text className='achievement-card__title'>{achievement.title}</Text>
        <Text className='achievement-card__description'>{achievement.description}</Text>
        <View className='achievement-card__rarity' style={{ backgroundColor: `${rarityColor}20` }}>
          <Text className='achievement-card__rarity-text' style={{ color: rarityColor }}>
            {RARITY_LABELS[achievement.rarity]}
          </Text>
        </View>
      </View>
      {!isUnlocked && (
        <View className='achievement-card__lock'>
          <Text className='achievement-card__lock-icon'>🔒</Text>
        </View>
      )}
    </View>
  );
}
