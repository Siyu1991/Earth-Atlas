import { View, Text } from '@tarojs/components';
import './index.scss';

interface LoadingProps {
  text?: string;
  size?: 'small' | 'medium' | 'large';
  fullScreen?: boolean;
}

export default function Loading({ text = 'Loading...', size = 'medium', fullScreen = false }: LoadingProps) {
  return (
    <View className={`loading ${fullScreen ? 'loading--fullscreen' : ''}`}>
      <View className={`loading__spinner loading__spinner--${size}`}>
        <View className='loading__dot loading__dot--1' />
        <View className='loading__dot loading__dot--2' />
        <View className='loading__dot loading__dot--3' />
      </View>
      {text && <Text className='loading__text'>{text}</Text>}
    </View>
  );
}
