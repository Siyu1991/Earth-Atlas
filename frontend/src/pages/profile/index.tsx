import { View, Text, ScrollView, Image } from '@tarojs/components';
import { useState } from 'react';
import Taro from '@tarojs/taro';
import Avatar from '../../components/Avatar';
import AchievementCard from '../../components/AchievementCard';
import { mockStats, mockAchievements, mockHistory } from '../../api/user';
import './index.scss';

export default function ProfilePage() {
  const [stats] = useState(mockStats);
  const [achievements] = useState(mockAchievements);
  const [history] = useState(mockHistory);

  return (
    <View className='profile'>
      <ScrollView scrollY className='profile__scroll' enhanced showScrollbar={false}>
        {/* Status Bar */}
        <View className='profile__status-bar' />

        {/* Profile Header */}
        <View className='profile__header'>
          <Avatar name='Alex Morgan' size='xlarge' level={stats.level} showBadge />
          <Text className='profile__name'>Alex Morgan</Text>
          <Text className='profile__bio'>Nature enthusiast & biodiversity researcher</Text>
        </View>

        {/* Stats Bar */}
        <View className='profile__stats'>
          <View className='profile__stat'>
            <Text className='profile__stat-value'>{stats.observations_count}</Text>
            <Text className='profile__stat-label'>Observations</Text>
          </View>
          <View className='profile__stat-divider' />
          <View className='profile__stat'>
            <Text className='profile__stat-value'>{stats.species_count}</Text>
            <Text className='profile__stat-label'>Species</Text>
          </View>
          <View className='profile__stat-divider' />
          <View className='profile__stat'>
            <Text className='profile__stat-value'>{stats.countries_count}</Text>
            <Text className='profile__stat-label'>Countries</Text>
          </View>
        </View>

        {/* Impact Score */}
        <View className='profile__impact'>
          <View className='profile__impact-circle'>
            <Text className='profile__impact-value'>{stats.impact_score}</Text>
          </View>
          <View className='profile__impact-info'>
            <Text className='profile__impact-title'>Impact Score</Text>
            <Text className='profile__impact-desc'>Top 5% of global contributors</Text>
          </View>
        </View>

        {/* Observation History */}
        <View className='profile__section'>
          <View className='profile__section-header'>
            <Text className='profile__section-title'>Recent Observations</Text>
            <Text className='profile__section-link'>View All →</Text>
          </View>
          <View className='profile__history-list'>
            {history.map((item) => (
              <View key={item.id} className='profile__history-item'>
                <View className='profile__history-icon'>📷</View>
                <View className='profile__history-info'>
                  <Text className='profile__history-name'>{item.species_name}</Text>
                  <Text className='profile__history-meta'>{item.location} · {item.date}</Text>
                </View>
              </View>
            ))}
          </View>
        </View>

        {/* Achievement Showcase */}
        <View className='profile__section'>
          <View className='profile__section-header'>
            <Text className='profile__section-title'>Achievements</Text>
            <Text className='profile__section-link'>View All →</Text>
          </View>
          <View className='profile__achievements'>
            {achievements.slice(0, 3).map((achievement) => (
              <AchievementCard key={achievement.id} achievement={achievement} />
            ))}
          </View>
        </View>

        {/* Settings */}
        <View className='profile__section'>
          <Text className='profile__section-title'>Settings</Text>
          <View className='profile__settings'>
            <View className='profile__settings-item'>
              <Text className='profile__settings-icon'>🔔</Text>
              <Text className='profile__settings-text'>Notifications</Text>
              <Text className='profile__settings-arrow'>›</Text>
            </View>
            <View className='profile__settings-item'>
              <Text className='profile__settings-icon'>🔒</Text>
              <Text className='profile__settings-text'>Privacy Controls</Text>
              <Text className='profile__settings-arrow'>›</Text>
            </View>
            <View className='profile__settings-item'>
              <Text className='profile__settings-icon'>🌐</Text>
              <Text className='profile__settings-text'>Language</Text>
              <Text className='profile__settings-value'>English</Text>
              <Text className='profile__settings-arrow'>›</Text>
            </View>
            <View className='profile__settings-item'>
              <Text className='profile__settings-icon'>📱</Text>
              <Text className='profile__settings-text'>About</Text>
              <Text className='profile__settings-arrow'>›</Text>
            </View>
          </View>
        </View>

        {/* Logout Button */}
        <View className='profile__logout' onClick={() => {
          Taro.removeStorageSync('access_token');
          Taro.showToast({ title: 'Logged out', icon: 'success' });
        }}>
          <Text className='profile__logout-text'>Log Out</Text>
        </View>

        <View className='profile__bottom-spacer' />
      </ScrollView>
    </View>
  );
}
