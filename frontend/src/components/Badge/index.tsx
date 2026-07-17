import { View, Text } from '@tarojs/components';
import './index.scss';

interface BadgeProps {
  status: string;
  label?: string;
  size?: 'small' | 'medium' | 'large';
}

const STATUS_COLORS: Record<string, string> = {
  LC: '#4CAF50',
  NT: '#8BC34A',
  VU: '#FFC107',
  EN: '#FF9800',
  CR: '#F44336',
  EW: '#9C27B0',
  EX: '#212121',
  DD: '#9E9E9E',
  NE: '#BDBDBD',
};

const STATUS_LABELS: Record<string, string> = {
  LC: 'LEAST CONCERN',
  NT: 'NEAR THREATENED',
  VU: 'VULNERABLE',
  EN: 'ENDANGERED',
  CR: 'CRITICALLY ENDANGERED',
  EW: 'EXTINCT IN WILD',
  EX: 'EXTINCT',
  DD: 'DATA DEFICIENT',
  NE: 'NOT EVALUATED',
};

export default function Badge({ status, label, size = 'medium' }: BadgeProps) {
  const color = STATUS_COLORS[status] || '#9E9E9E';
  const displayLabel = label || STATUS_LABELS[status] || status;

  return (
    <View className={`badge badge--${size}`} style={{ backgroundColor: `${color}18`, borderColor: color }}>
      <View className='badge__dot' style={{ backgroundColor: color }} />
      <Text className='badge__text' style={{ color }}>{displayLabel}</Text>
    </View>
  );
}
