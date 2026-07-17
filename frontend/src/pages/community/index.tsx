import { View, Text, ScrollView } from '@tarojs/components';
import { useState } from 'react';
import Taro from '@tarojs/taro';
import PostCard from '../../components/PostCard';
import MissionCard from '../../components/MissionCard';
import Avatar from '../../components/Avatar';
import {
  mockPosts,
  mockLeaderboard,
  mockMissions,
  mockChallenges,
} from '../../api/community';
import './index.scss';

const TABS = ['Feed', 'Leaderboard', 'Missions', 'Challenges'];

export default function CommunityPage() {
  const [activeTab, setActiveTab] = useState('Feed');

  return (
    <View className='community'>
      {/* Status Bar */}
      <View className='community__status-bar' />

      {/* Header */}
      <View className='community__header'>
        <Text className='community__title'>Community</Text>
        <View className='community__create' onClick={() => Taro.showToast({ title: 'Create post coming soon!', icon: 'none' })}>
          <Text className='community__create-icon'>✏️</Text>
        </View>
      </View>

      {/* Tabs */}
      <View className='community__tabs'>
        {TABS.map((tab) => (
          <View
            key={tab}
            className={`community__tab ${activeTab === tab ? 'community__tab--active' : ''}`}
            onClick={() => setActiveTab(tab)}
          >
            <Text className='community__tab-text'>{tab}</Text>
          </View>
        ))}
      </View>

      {/* Tab Content */}
      <ScrollView scrollY className='community__content' enhanced showScrollbar={false}>
        {activeTab === 'Feed' && (
          <View className='community__feed'>
            {mockPosts.map((post) => (
              <PostCard
                key={post.id}
                post={post}
                onLike={(id) => console.log('liked', id)}
              />
            ))}
          </View>
        )}

        {activeTab === 'Leaderboard' && (
          <View className='community__leaderboard'>
            <View className='community__leaderboard-header'>
              <Text className='community__leaderboard-title'>🏆 Global Rankings</Text>
            </View>
            {mockLeaderboard.map((entry) => (
              <View key={entry.user_id} className='community__rank-item'>
                <Text className='community__rank-number'>
                  {entry.rank <= 3 ? ['🥇', '🥈', '🥉'][entry.rank - 1] : `#${entry.rank}`}
                </Text>
                <Avatar src={entry.avatar_url} name={entry.display_name} size='medium' level={entry.level} showBadge />
                <View className='community__rank-info'>
                  <Text className='community__rank-name'>{entry.display_name}</Text>
                  <Text className='community__rank-stats'>
                    {entry.observations_count} observations · {entry.species_count} species
                  </Text>
                </View>
                <Text className='community__rank-xp'>{entry.xp.toLocaleString()} XP</Text>
              </View>
            ))}
          </View>
        )}

        {activeTab === 'Missions' && (
          <View className='community__missions'>
            <Text className='community__section-title'>🎯 Active Missions</Text>
            {mockMissions.map((mission) => (
              <MissionCard key={mission.id} mission={mission} />
            ))}
          </View>
        )}

        {activeTab === 'Challenges' && (
          <View className='community__challenges'>
            <Text className='community__section-title'>🏅 Community Challenges</Text>
            {mockChallenges.map((challenge) => (
              <View key={challenge.id} className='community__challenge-card'>
                <View className='challenge-card__header'>
                  <Text className='challenge-card__title'>{challenge.title}</Text>
                  <Text className='challenge-card__prize'>{challenge.prize}</Text>
                </View>
                <Text className='challenge-card__description'>{challenge.description}</Text>
                <View className='challenge-card__footer'>
                  <Text className='challenge-card__participants'>
                    👥 {challenge.participants_count.toLocaleString()} participants
                  </Text>
                  <Text className='challenge-card__time'>
                    ⏰ Ends {new Date(challenge.ends_at).toLocaleDateString()}
                  </Text>
                </View>
              </View>
            ))}
          </View>
        )}

        <View className='community__bottom-spacer' />
      </ScrollView>
    </View>
  );
}
