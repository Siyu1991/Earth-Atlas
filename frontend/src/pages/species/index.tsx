import { View, Text, Image, ScrollView } from '@tarojs/components';
import { useState, useEffect } from 'react';
import Taro, { useRouter } from '@tarojs/taro';
import Badge from '../../components/Badge';
import Loading from '../../components/Loading';
import SpeciesCard from '../../components/SpeciesCard';
import { speciesApi, mockSpecies } from '../../api/species';
import type { Species } from '../../api/species';
import './index.scss';

const TABS = ['Overview', 'Taxonomy', 'Ecology', 'Gallery', 'Audio'];

export default function SpeciesPage() {
  const router = useRouter();
  const [species, setSpecies] = useState<Species>(mockSpecies);
  const [activeTab, setActiveTab] = useState('Overview');
  const [loading, setLoading] = useState(true);
  const [related, setRelated] = useState<Species[]>([]);

  useEffect(() => {
    const id = router.params.id;
    if (id) {
      loadSpecies(id);
    } else {
      setLoading(false);
    }
  }, [router.params.id]);

  const loadSpecies = async (id: string) => {
    setLoading(true);
    try {
      const data = await speciesApi.get(id);
      setSpecies(data);
      try {
        const rel = await speciesApi.getRelated(id);
        setRelated(rel);
      } catch {
        setRelated([mockSpecies]);
      }
    } catch {
      setSpecies(mockSpecies);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <View className='species-page'>
        <Loading fullScreen text='Loading species...' />
      </View>
    );
  }

  return (
    <View className='species-page'>
      <ScrollView scrollY className='species-page__scroll' enhanced showScrollbar={false}>
        {/* Hero Image */}
        <View className='species-page__hero'>
          <Image className='species-page__hero-image' src={species.image_url} mode='aspectFill' />
          <View className='species-page__hero-overlay' />
          <View className='species-page__hero-content'>
            <Text className='species-page__common-name'>{species.common_name}</Text>
            <Text className='species-page__scientific-name'>{species.scientific_name}</Text>
            <Badge status={species.conservation_status} size='large' />
          </View>
        </View>

        {/* Tabs */}
        <View className='species-page__tabs'>
          {TABS.map((tab) => (
            <View
              key={tab}
              className={`species-page__tab ${activeTab === tab ? 'species-page__tab--active' : ''}`}
              onClick={() => setActiveTab(tab)}
            >
              <Text className='species-page__tab-text'>{tab}</Text>
            </View>
          ))}
        </View>

        {/* Tab Content */}
        <View className='species-page__content'>
          {activeTab === 'Overview' && (
            <View className='species-page__overview'>
              <View className='species-page__section'>
                <Text className='species-page__section-title'>Description</Text>
                <Text className='species-page__section-text'>{species.description}</Text>
              </View>
              <View className='species-page__section'>
                <Text className='species-page__section-title'>Habitat</Text>
                <Text className='species-page__section-text'>{species.habitat}</Text>
              </View>
              <View className='species-page__section'>
                <Text className='species-page__section-title'>Diet</Text>
                <Text className='species-page__section-text'>{species.diet}</Text>
              </View>
              <View className='species-page__section'>
                <Text className='species-page__section-title'>Behavior</Text>
                <Text className='species-page__section-text'>{species.behavior}</Text>
              </View>
              <View className='species-page__quick-facts'>
                <View className='species-page__fact'>
                  <Text className='species-page__fact-icon'>⏰</Text>
                  <Text className='species-page__fact-label'>Lifespan</Text>
                  <Text className='species-page__fact-value'>{species.lifespan}</Text>
                </View>
                <View className='species-page__fact'>
                  <Text className='species-page__fact-icon'>⚖️</Text>
                  <Text className='species-page__fact-label'>Weight</Text>
                  <Text className='species-page__fact-value'>{species.weight}</Text>
                </View>
                <View className='species-page__fact'>
                  <Text className='species-page__fact-icon'>📏</Text>
                  <Text className='species-page__fact-label'>Length</Text>
                  <Text className='species-page__fact-value'>{species.length}</Text>
                </View>
              </View>
              {/* Distribution Map Placeholder */}
              <View className='species-page__distribution'>
                <Text className='species-page__section-title'>Distribution Map</Text>
                <View className='species-page__map-placeholder'>
                  <Text className='species-page__map-icon'>🗺️</Text>
                  <Text className='species-page__map-text'>Distribution data loading...</Text>
                </View>
              </View>
            </View>
          )}

          {activeTab === 'Taxonomy' && (
            <View className='species-page__taxonomy'>
              {[
                { label: 'Kingdom', value: species.kingdom },
                { label: 'Phylum', value: species.phylum },
                { label: 'Class', value: species.class },
                { label: 'Order', value: species.order },
                { label: 'Family', value: species.family },
                { label: 'Genus', value: species.genus },
                { label: 'Species', value: species.species },
              ].map((item) => (
                <View key={item.label} className='species-page__tax-row'>
                  <Text className='species-page__tax-label'>{item.label}</Text>
                  <Text className='species-page__tax-value'>{item.value}</Text>
                </View>
              ))}
            </View>
          )}

          {activeTab === 'Ecology' && (
            <View className='species-page__ecology'>
              <View className='species-page__section'>
                <Text className='species-page__section-title'>Ecological Role</Text>
                <Text className='species-page__section-text'>
                  This species plays a vital role in its ecosystem as both predator and prey, contributing to the balance of its habitat.
                </Text>
              </View>
              <View className='species-page__section'>
                <Text className='species-page__section-title'>Interactions</Text>
                <View className='species-page__interaction'>
                  <Text className='species-page__interaction-type'>🌿 Mutualism</Text>
                  <Text className='species-page__interaction-desc'>Helps disperse seeds of bamboo species</Text>
                </View>
                <View className='species-page__interaction'>
                  <Text className='species-page__interaction-type'>🦊 Predation</Text>
                  <Text className='species-page__interaction-desc'>Prey for snow leopards and birds of prey</Text>
                </View>
              </View>
            </View>
          )}

          {activeTab === 'Gallery' && (
            <View className='species-page__gallery'>
              <View className='species-page__gallery-grid'>
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <View key={i} className='species-page__gallery-item'>
                    <Image
                      className='species-page__gallery-image'
                      src={species.image_url}
                      mode='aspectFill'
                    />
                  </View>
                ))}
              </View>
            </View>
          )}

          {activeTab === 'Audio' && (
            <View className='species-page__audio'>
              <View className='species-page__audio-player'>
                <Text className='species-page__audio-icon'>🔊</Text>
                <View className='species-page__audio-info'>
                  <Text className='species-page__audio-title'>Species Vocalization</Text>
                  <Text className='species-page__audio-duration'>0:32</Text>
                </View>
                <View className='species-page__audio-play'>
                  <Text className='species-page__audio-play-icon'>▶️</Text>
                </View>
              </View>
            </View>
          )}
        </View>

        {/* Related Species */}
        {related.length > 0 && (
          <View className='species-page__related'>
            <Text className='species-page__section-title'>Related Species</Text>
            <ScrollView scrollX className='species-page__related-scroll' enhanced showScrollbar={false}>
              {related.map((s) => (
                <View key={s.id} className='species-page__related-item'>
                  <SpeciesCard
                    species={s}
                    variant='compact'
                    onClick={(id) => Taro.redirectTo({ url: `/pages/species/index?id=${id}` })}
                  />
                </View>
              ))}
            </ScrollView>
          </View>
        )}

        <View className='species-page__bottom-spacer' />
      </ScrollView>
    </View>
  );
}
