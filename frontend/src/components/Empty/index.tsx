import { View, Text } from '@tarojs/components';
import './index.scss';

interface EmptyProps {
  icon?: string;
  title?: string;
  description?: string;
  actionText?: string;
  onAction?: () => void;
}

export default function Empty({
  icon = '🌍',
  title = 'Nothing here yet',
  description = 'Start exploring to discover amazing biodiversity',
  actionText,
  onAction,
}: EmptyProps) {
  return (
    <View className='empty'>
      <Text className='empty__icon'>{icon}</Text>
      <Text className='empty__title'>{title}</Text>
      <Text className='empty__description'>{description}</Text>
      {actionText && onAction && (
        <View className='empty__action' onClick={onAction}>
          <Text className='empty__action-text'>{actionText}</Text>
        </View>
      )}
    </View>
  );
}
