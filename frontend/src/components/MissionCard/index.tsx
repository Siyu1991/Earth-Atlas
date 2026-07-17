import { View, Text } from '@tarojs/components';
import './index.scss';

interface MissionCardProps {
  mission: {
    id: string;
    title: string;
    description: string;
    icon: string;
    target_count: number;
    current_count: number;
    xp_reward: number;
    difficulty: 'easy' | 'medium' | 'hard';
    ends_at: string;
    participants_count: number;
  };
}

const DIFFICULTY_COLORS = {
  easy: '#4CAF50',
  medium: '#FF9800',
  hard: '#F44336',
};

export default function MissionCard({ mission }: MissionCardProps) {
  const progress = Math.min(mission.current_count / mission.target_count, 1);
  const daysLeft = Math.max(0, Math.ceil((new Date(mission.ends_at).getTime() - Date.now()) / 86400000));

  return (
    <View className='mission-card'>
      <View className='mission-card__header'>
        <Text className='mission-card__icon'>{mission.icon}</Text>
        <View className='mission-card__header-info'>
          <Text className='mission-card__title'>{mission.title}</Text>
          <View className='mission-card__badges'>
            <View className='mission-card__difficulty' style={{ backgroundColor: DIFFICULTY_COLORS[mission.difficulty] }}>
              <Text className='mission-card__difficulty-text'>{mission.difficulty}</Text>
            </View>
            <Text className='mission-card__xp'>+{mission.xp_reward} XP</Text>
          </View>
        </View>
      </View>

      <Text className='mission-card__description'>{mission.description}</Text>

      <View className='mission-card__progress-wrapper'>
        <View className='mission-card__progress-bar'>
          <View className='mission-card__progress-fill' style={{ width: `${progress * 100}%` }} />
        </View>
        <Text className='mission-card__progress-text'>
          {mission.current_count}/{mission.target_count}
        </Text>
      </View>

      <View className='mission-card__footer'>
        <Text className='mission-card__participants'>👥 {mission.participants_count.toLocaleString()} participants</Text>
        <Text className='mission-card__time-left'>⏰ {daysLeft} days left</Text>
      </View>
    </View>
  );
}
