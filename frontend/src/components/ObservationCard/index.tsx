import { View, Text, Image } from '@tarojs/components';
import Avatar from '../Avatar';
import './index.scss';

interface ObservationCardProps {
  observation: {
    id: string;
    species_name: string;
    species_scientific_name: string;
    species_image: string;
    user_name: string;
    user_avatar: string;
    location_name: string;
    image_url: string;
    notes: string;
    confidence: number;
    created_at: string;
    likes_count: number;
    comments_count: number;
  };
  onClick?: (id: string) => void;
  onLike?: (id: string) => void;
}

function timeAgo(dateStr: string): string {
  const now = Date.now();
  const date = new Date(dateStr).getTime();
  const diff = Math.floor((now - date) / 1000);
  if (diff < 60) return 'Just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return new Date(dateStr).toLocaleDateString();
}

export default function ObservationCard({ observation, onClick, onLike }: ObservationCardProps) {
  return (
    <View className='observation-card' onClick={() => onClick?.(observation.id)}>
      <View className='observation-card__header'>
        <Avatar src={observation.user_avatar} name={observation.user_name} size='small' />
        <View className='observation-card__user-info'>
          <Text className='observation-card__user-name'>{observation.user_name}</Text>
          <Text className='observation-card__time'>{timeAgo(observation.created_at)}</Text>
        </View>
        {observation.confidence > 0 && (
          <View className='observation-card__confidence'>
            <Text className='observation-card__confidence-text'>
              {Math.round(observation.confidence * 100)}% AI
            </Text>
          </View>
        )}
      </View>

      <Image
        className='observation-card__image'
        src={observation.image_url}
        mode='aspectFill'
      />

      <View className='observation-card__body'>
        <Text className='observation-card__species'>{observation.species_name}</Text>
        <Text className='observation-card__scientific'>{observation.species_scientific_name}</Text>
        <Text className='observation-card__location'>📍 {observation.location_name}</Text>
        {observation.notes && (
          <Text className='observation-card__notes'>{observation.notes}</Text>
        )}
      </View>

      <View className='observation-card__footer'>
        <View className='observation-card__action' onClick={(e) => { e.stopPropagation(); onLike?.(observation.id); }}>
          <Text className='observation-card__action-icon'>❤️</Text>
          <Text className='observation-card__action-count'>{observation.likes_count}</Text>
        </View>
        <View className='observation-card__action'>
          <Text className='observation-card__action-icon'>💬</Text>
          <Text className='observation-card__action-count'>{observation.comments_count}</Text>
        </View>
        <View className='observation-card__action'>
          <Text className='observation-card__action-icon'>↗️</Text>
        </View>
      </View>
    </View>
  );
}
