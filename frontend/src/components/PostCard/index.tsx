import { View, Text, Image } from '@tarojs/components';
import Avatar from '../Avatar';
import './index.scss';

interface PostCardProps {
  post: {
    id: string;
    user_name: string;
    user_avatar: string;
    user_level: number;
    content: string;
    images: string[];
    species_tags: string[];
    location: string;
    likes_count: number;
    comments_count: number;
    shares_count: number;
    created_at: string;
  };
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

export default function PostCard({ post, onLike }: PostCardProps) {
  return (
    <View className='post-card'>
      <View className='post-card__header'>
        <Avatar src={post.user_avatar} name={post.user_name} size='medium' level={post.user_level} showBadge />
        <View className='post-card__user-info'>
          <Text className='post-card__user-name'>{post.user_name}</Text>
          <View className='post-card__meta'>
            <Text className='post-card__time'>{timeAgo(post.created_at)}</Text>
            {post.location && <Text className='post-card__location'> · {post.location}</Text>}
          </View>
        </View>
      </View>

      <Text className='post-card__content'>{post.content}</Text>

      {post.images.length > 0 && (
        <View className={`post-card__images post-card__images--${post.images.length}`}>
          {post.images.slice(0, 4).map((img, idx) => (
            <Image key={idx} className='post-card__image' src={img} mode='aspectFill' />
          ))}
        </View>
      )}

      {post.species_tags.length > 0 && (
        <View className='post-card__tags'>
          {post.species_tags.map((tag, idx) => (
            <View key={idx} className='post-card__tag'>
              <Text className='post-card__tag-text'>🌿 {tag}</Text>
            </View>
          ))}
        </View>
      )}

      <View className='post-card__actions'>
        <View className='post-card__action' onClick={() => onLike?.(post.id)}>
          <Text className='post-card__action-icon'>❤️</Text>
          <Text className='post-card__action-count'>{post.likes_count}</Text>
        </View>
        <View className='post-card__action'>
          <Text className='post-card__action-icon'>💬</Text>
          <Text className='post-card__action-count'>{post.comments_count}</Text>
        </View>
        <View className='post-card__action'>
          <Text className='post-card__action-icon'>↗️</Text>
          <Text className='post-card__action-count'>{post.shares_count}</Text>
        </View>
      </View>
    </View>
  );
}
