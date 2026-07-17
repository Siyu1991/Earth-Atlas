import { View, Text, ScrollView } from '@tarojs/components';
import { useState } from 'react';
import AchievementCard from '../../components/AchievementCard';
import Avatar from '../../components/Avatar';
import { mockStats, mockAchievements } from '../../api/user';
import './index.scss';

export default function RankPage() {
  const [stats] = useState(mockStats);
  const [achievements] = useState(mockAchievements);

  const xpProgress = ((stats.total_xp % 5000) / 5000) * 100;

  return (
    <View className='rank'>
      <ScrollView scrollY className='rank__scroll' enhanced showScrollbar={false}>
        {/* User Level Card */}
        <View className='rank__level-card'>
          <View className='rank__level-header'>
            <Avatar name='Explorer' size='xlarge' level={stats.level} showBadge />
            <View className='rank__level-info'>
              <Text className='rank__level-title'>Level {stats.level}</Text>
              <Text className='rank__level-subtitle'>Nature Explorer</Text>
              <Text className='rank__level-xp'>
                {stats.total_xp.toLocaleString()} / {((Math.floor(stats.total_xp / 5000) + 1) * 5000).toLocaleString()} XP
              </Text>
            </View>
          </View>

          {/* XP Progress Bar */}
          <View className='rank__xp-bar'>
            <View className='rank__xp-fill' style={{ width: `${xpProgress}%` }} />
          </View>
          <Text className='rank__xp-remaining'>
            {stats.xp_to_next_level.toLocaleString()} XP to Level {stats.level + 1}
          </Text>
        </View>

        {/* Progress Tracking */}
        <View className='rank__progress'>
          <Text className='rank__section-title'>📊 Progress Tracking</Text>
          <View className='rank__progress-grid'>
            <View className='rank__progress-item'>
              <Text className='rank__progress-value'>{stats.observations_count}</Text>
              <Text className='rank__progress-label'>Observations</Text>
            </View>
            <View className='rank__progress-item'>
              <Text className='rank__progress-value'>{stats.species_count}</Text>
              <Text className='rank__progress-label'>Species</Text>
            </View>
            <View className='rank__progress-item'>
              <Text className='rank__progress-value'>{stats.countries_count}</Text>
              <Text className='rank__progress-label'>Countries</Text>
            </View>
            <View className='rank__progress-item'>
              <Text className='rank__progress-value'>{stats.streak_days}</Text>
              <Text className='rank__progress-label'>Day Streak</Text>
            </View>
          </View>
        </View>

        {/* Rankings */}
        <View className='rank__rankings'>
          <Text className='rank__section-title'>🏅 Rankings</Text>
          <View className='rank__ranking-card'>
            <View className='rank__ranking-row'>
              <Text className='rank__ranking-icon'>🌍</Text>
              <View className='rank__ranking-info'>
                <Text className='rank__ranking-label'>Global Rank</Text>
                <Text className='rank__ranking-value'>#1,247</Text>
              </View>
              <Text className='rank__ranking-change rank__ranking-change--up'>↑ 23</Text>
            </View>
            <View className='rank__ranking-row'>
              <Text className='rank__ranking-icon'>🗺️</Text>
              <View className='rank__ranking-info'>
                <Text className='rank__ranking-label'>Regional Rank</Text>
                <Text className='rank__ranking-value'>#89</Text>
              </View>
              <Text className='rank__ranking-change rank__ranking-change--up'>↑ 5</Text>
            </View>
          </View>
        </View>

        {/* Impact Score */}
        <View className='rank__impact'>
          <Text className='rank__section-title'>🌱 Impact Score</Text>
          <View className='rank__impact-card'>
            <View className='rank__impact-circle'>
              <Text className='rank__impact-value'>{stats.impact_score}</Text>
              <Text className='rank__impact-max'>/10</Text>
            </View>
            <Text className='rank__impact-label'>
              Your contributions help protect biodiversity worldwide
            </Text>
          </View>
        </View>

        {/* Achievements */}
        <View className='rank__achievements'>
          <Text className='rank__section-title'>🏆 Achievements</Text>
          <View className='rank__achievements-grid'>
            {achievements.map((achievement) => (
              <View key={achievement.id} className='rank__achievement-wrapper'>
                <AchievementCard achievement={achievement} />
              </View>
            ))}
          </View>
        </View>

        <View className='rank__bottom-spacer' />
      </ScrollView>
    </View>
  );
}
