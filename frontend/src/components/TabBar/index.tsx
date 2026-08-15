import { Text, View } from '@tarojs/components';
import Taro from '@tarojs/taro';
import './index.scss';

interface TabBarProps { current: string; }

const TABS = [
  { key: 'explore', text: '探索', icon: '⌕', path: '/pages/home/index' },
  { key: 'atlas', text: '图鉴', icon: '◎', path: '/pages/globe/index' },
  { key: 'observe', text: '观察', icon: '+', path: '/pages/observe/index' },
  { key: 'community', text: '社区', icon: '◇', path: '/pages/community/index' },
  { key: 'profile', text: '我的', icon: '○', path: '/pages/profile/index' },
];

export default function TabBar({ current }: TabBarProps) {
  return (
    <View className='custom-tabbar'>
      {TABS.map((tab) => {
        const active = current === tab.key;
        const center = tab.key === 'observe';
        return (
          <View
            key={tab.key}
            className={`custom-tabbar__item ${active ? 'custom-tabbar__item--active' : ''} ${center ? 'custom-tabbar__item--center' : ''}`}
            onClick={() => !active && Taro.switchTab({ url: tab.path })}
          >
            {center ? (
              <>
                <View className='custom-tabbar__fab'><Text>{tab.icon}</Text></View>
                <Text className='custom-tabbar__text'>{tab.text}</Text>
              </>
            ) : (
              <>
                <Text className='custom-tabbar__icon'>{tab.icon}</Text>
                <Text className='custom-tabbar__text'>{tab.text}</Text>
              </>
            )}
          </View>
        );
      })}
    </View>
  );
}
