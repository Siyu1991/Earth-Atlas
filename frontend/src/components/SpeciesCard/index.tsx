import { View, Text, Image } from '@tarojs/components';
import Badge from '../Badge';
import './index.scss';

interface SpeciesCardProps {
  species: {
    id: string;
    common_name: string;
    scientific_name: string;
    conservation_status: string;
    image_url: string;
    observations_count?: number;
  };
  onClick?: (id: string) => void;
  variant?: 'default' | 'hero' | 'compact';
}

export default function SpeciesCard({ species, onClick, variant = 'default' }: SpeciesCardProps) {
  return (
    <View className={`species-card species-card--${variant}`} onClick={() => onClick?.(species.id)}>
      <View className='species-card__image-wrapper'>
        <Image
          className='species-card__image'
          src={species.image_url}
          mode='aspectFill'
        />
        <View className='species-card__overlay' />
        <View className='species-card__badge'>
          <Badge status={species.conservation_status} size='small' />
        </View>
      </View>
      <View className='species-card__info'>
        <Text className='species-card__name'>{species.common_name}</Text>
        <Text className='species-card__scientific'>{species.scientific_name}</Text>
        {species.observations_count !== undefined && (
          <Text className='species-card__observations'>
            {species.observations_count.toLocaleString()} observations
          </Text>
        )}
      </View>
    </View>
  );
}
