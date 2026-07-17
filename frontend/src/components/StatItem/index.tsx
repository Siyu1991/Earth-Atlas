import { View, Text } from '@tarojs/components';
import './index.scss';

interface StatItemProps {
  value: string;
  label: string;
  icon?: string;
}

export default function StatItem({ value, label, icon }: StatItemProps) {
  return (
    <View className='stat-item'>
      {icon && <Text className='stat-item__icon'>{icon}</Text>}
      <Text className='stat-item__value'>{value}</Text>
      <Text className='stat-item__label'>{label}</Text>
    </View>
  );
}
