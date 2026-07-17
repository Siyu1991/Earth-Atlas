import { View, Text } from '@tarojs/components';
import Taro from '@tarojs/taro';
import './index.scss';

interface TabItem {
  key: string;
  text: string;
  icon: string;
  iconActive: string;
  path: string;
}

interface TabBarProps {
  current: string;
}

const TABS: TabItem[] = [
  { key: 'explore', text: 'Explore', icon: '🌍', iconActive: '🌍', path: '/pages/home/index' },
  { key: 'atlas', text: 'Atlas', icon: '🗺️', iconActive: '🗺️', path: '/pages/globe/index' },
  { key: 'observe', text: 'Observe', icon: '📷', iconActive: '📷', path: '/pages/observe/index' },
  { key: 'community', text: 'Community', icon: '👥', iconActive: '👥', path: '/pages/community/index' },
  { key: 'profile', text: 'Profile', icon: '👤', iconActive: '👤', path: '/pages/profile/index' },
];

export default function TabBar({ current }: TabBarProps) {
  return (
    <View className='custom-tabbar'>
      {TABS.map((tab) => {
        const isActive = current === tab.key;
        const isCenter = tab.key === 'observe';

        return (
          <View
            key={tab.key}
            className={`custom-tabbar__item ${isActive ? 'custom-tabbar__item--active' : ''} ${isCenter ? 'custom-tabbar__item--center' : ''}`}
            onClick={() => {
              if (!isActive) {
                Taro.switchTab({ url: tab.path });
              }
            }}
          >
            {isCenter ? (
              <View className='custom-tabbar__fab'>
                <Text className='custom-tabbar__fab-icon'>+</Text>
              </View>
            ) : (
              <>
                <Text className='custom-tabbar__icon'>
                  {isActive ? tab.iconActive : tab.icon}
                </Text>
                <Text className='custom-tabbar__text'>{tab.text}</Text>
              </>
            )}
          </View>
        );
      })}
    </View>
  );
}
