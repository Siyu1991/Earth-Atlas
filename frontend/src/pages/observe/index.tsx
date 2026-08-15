import { Button, Image, Input, ScrollView, Text, Textarea, View } from '@tarojs/components';
import { useMemo, useState } from 'react';
import Taro from '@tarojs/taro';
import TabBar from '../../components/TabBar';
import './index.scss';

type FlowState = 'ready' | 'preview' | 'analysing' | 'results' | 'success';

interface Suggestion {
  id: string;
  name: string;
  scientificName: string;
  confidence: number;
  group: string;
}

const DEMO_SUGGESTIONS: Suggestion[] = [
  { id: '1', name: '帝王蝶', scientificName: 'Danaus plexippus', confidence: 0.95, group: '昆虫纲 · 蛱蝶科' },
  { id: '2', name: '虎斑蝶', scientificName: 'Danaus genutia', confidence: 0.82, group: '昆虫纲 · 蛱蝶科' },
  { id: '3', name: '金斑蝶', scientificName: 'Danaus chrysippus', confidence: 0.68, group: '昆虫纲 · 蛱蝶科' },
];

export default function ObservePage() {
  const [flow, setFlow] = useState<FlowState>('ready');
  const [photoPath, setPhotoPath] = useState('');
  const [selectedId, setSelectedId] = useState('1');
  const [location, setLocation] = useState('尚未记录位置');
  const [notes, setNotes] = useState('');
  const [observedAt, setObservedAt] = useState('刚刚');

  const selectedSpecies = useMemo(
    () => DEMO_SUGGESTIONS.find((item) => item.id === selectedId),
    [selectedId],
  );

  const selectPhoto = (sourceType: Array<'camera' | 'album'>) => {
    Taro.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType,
      sizeType: ['compressed'],
      success: ({ tempFiles }) => {
        const path = tempFiles[0]?.tempFilePath;
        if (!path) return;
        setPhotoPath(path);
        setFlow('preview');
      },
      fail: ({ errMsg }) => {
        if (!errMsg.includes('cancel')) {
          Taro.showToast({ title: '无法读取照片，请检查相机或相册权限', icon: 'none' });
        }
      },
    });
  };

  const detectLocation = async () => {
    setLocation('正在获取位置…');
    try {
      const result = await Taro.getLocation({ type: 'gcj02' });
      setLocation(`${result.latitude.toFixed(5)}, ${result.longitude.toFixed(5)}`);
    } catch {
      setLocation('位置未授权，可稍后手动补充');
    }
  };

  const identify = () => {
    if (!photoPath) return;
    setFlow('analysing');
    // 第一阶段接入服务端识别；保留明确的异步状态，避免伪装成本地即时结果。
    setTimeout(() => setFlow('results'), 1200);
    if (location === '尚未记录位置') detectLocation();
  };

  const reset = () => {
    setFlow('ready');
    setPhotoPath('');
    setSelectedId('1');
    setNotes('');
    setObservedAt('刚刚');
  };

  const submit = () => {
    if (!selectedSpecies) {
      Taro.showToast({ title: '请先选择一个识别结果', icon: 'none' });
      return;
    }
    setFlow('success');
  };

  return (
    <View className='observe page-shell'>
      <View className='observe__topbar safe-area-top'>
        <View>
          <Text className='observe__eyebrow'>新增观察</Text>
          <Text className='observe__heading'>识别身边的生命</Text>
        </View>
        {flow !== 'ready' && flow !== 'success' && (
          <Button className='observe__text-button' onClick={reset}>重新拍摄</Button>
        )}
      </View>

      <ScrollView scrollY className='observe__scroll' enhanced showScrollbar={false}>
        <View className='observe__content'>
          {flow === 'ready' && (
            <>
              <View className='observe__camera-card'>
                <View className='observe__focus-mark observe__focus-mark--tl' />
                <View className='observe__focus-mark observe__focus-mark--tr' />
                <View className='observe__focus-mark observe__focus-mark--bl' />
                <View className='observe__focus-mark observe__focus-mark--br' />
                <View className='observe__leaf-symbol'>◎</View>
                <Text className='observe__camera-title'>让物种主体位于取景框中央</Text>
                <Text className='observe__camera-copy'>保持画面清晰，尽量只拍一个主体。不会在未确认前上传照片。</Text>
              </View>

              <View className='observe__primary-actions'>
                <Button className='observe__capture' onClick={() => selectPhoto(['camera'])}>
                  <View className='observe__shutter'><View className='observe__shutter-core' /></View>
                  <Text>拍摄照片</Text>
                </Button>
                <Button className='observe__album' onClick={() => selectPhoto(['album'])}>
                  <Text className='observe__album-icon'>▧</Text>
                  <Text>从相册选择</Text>
                </Button>
              </View>

              <View className='observe__tips surface-card'>
                <Text className='section-label'>提高识别准确率</Text>
                <View className='observe__tip-row'>
                  <Text className='observe__tip-index'>01</Text>
                  <View><Text className='observe__tip-title'>主体清晰完整</Text><Text className='observe__tip-copy'>避免遮挡、过暗和远距离拍摄</Text></View>
                </View>
                <View className='observe__tip-row'>
                  <Text className='observe__tip-index'>02</Text>
                  <View><Text className='observe__tip-title'>补拍关键特征</Text><Text className='observe__tip-copy'>植物可补拍叶片、花朵或果实</Text></View>
                </View>
              </View>
            </>
          )}

          {(flow === 'preview' || flow === 'analysing') && (
            <View className='observe__preview-section'>
              <View className='observe__preview'>
                <Image className='observe__preview-image' src={photoPath} mode='aspectFill' />
                {flow === 'analysing' && (
                  <View className='observe__analyse-overlay'>
                    <View className='observe__scan-line' />
                    <View className='observe__loader' />
                    <Text className='observe__analyse-title'>正在分析物种特征</Text>
                    <Text className='observe__analyse-copy'>结合图像、分类信息和拍摄位置进行判断</Text>
                  </View>
                )}
              </View>
              {flow === 'preview' && (
                <>
                  <View className='observe__quality surface-card'>
                    <View><Text className='observe__quality-title'>照片质量良好</Text><Text className='observe__quality-copy'>主体可见，可以开始识别</Text></View>
                    <Text className='observe__quality-status'>通过</Text>
                  </View>
                  <Button className='primary-button' onClick={identify}>开始识别</Button>
                  <Text className='observe__privacy'>识别需要联网；照片仅用于本次识别与您确认提交的观察记录。</Text>
                </>
              )}
            </View>
          )}

          {flow === 'results' && (
            <>
              <View className='observe__result-header'>
                <View><Text className='section-label'>识别结果</Text><Text className='observe__result-title'>请选择最接近的物种</Text></View>
                <Image className='observe__result-thumb' src={photoPath} mode='aspectFill' />
              </View>

              <View className='observe__suggestions'>
                {DEMO_SUGGESTIONS.map((item, index) => (
                  <View
                    key={item.id}
                    className={`observe__suggestion ${selectedId === item.id ? 'observe__suggestion--selected' : ''}`}
                    onClick={() => setSelectedId(item.id)}
                  >
                    <View className='observe__rank'>{index + 1}</View>
                    <View className='observe__species-copy'>
                      <Text className='observe__species-name'>{item.name}</Text>
                      <Text className='observe__species-latin'>{item.scientificName}</Text>
                      <Text className='observe__species-group'>{item.group}</Text>
                    </View>
                    <View className='observe__confidence'>
                      <Text className='observe__confidence-value'>{Math.round(item.confidence * 100)}%</Text>
                      <Text className='observe__confidence-label'>匹配度</Text>
                    </View>
                    <View className='observe__radio'><View className='observe__radio-dot' /></View>
                  </View>
                ))}
              </View>

              <Button className='observe__not-found'>都不是？搜索或手动填写物种</Button>

              <View className='observe__form surface-card'>
                <Text className='section-label'>观察信息</Text>
                <View className='observe__field' onClick={detectLocation}>
                  <Text className='observe__field-label'>位置</Text>
                  <Text className='observe__field-value'>{location}</Text>
                  <Text className='observe__field-action'>更新</Text>
                </View>
                <View className='observe__field'>
                  <Text className='observe__field-label'>时间</Text>
                  <Input className='observe__field-input' value={observedAt} onInput={(event) => setObservedAt(event.detail.value)} />
                </View>
                <View className='observe__notes'>
                  <Text className='observe__field-label'>补充记录</Text>
                  <Textarea value={notes} onInput={(event) => setNotes(event.detail.value)} maxlength={280} placeholder='例如数量、行为、栖息环境等（选填）' />
                </View>
              </View>

              <Button className='primary-button' onClick={submit}>确认并提交观察</Button>
              <Text className='observe__disclaimer'>AI 结果仅作为建议。提交后可由社区或专家进一步确认。</Text>
            </>
          )}

          {flow === 'success' && (
            <View className='observe__success'>
              <View className='observe__success-mark'>✓</View>
              <Text className='observe__success-title'>观察记录已保存</Text>
              <Text className='observe__success-copy'>这条记录将帮助完善物种分布与季节活动数据。</Text>
              <View className='observe__success-species surface-card'>
                <Text className='observe__species-name'>{selectedSpecies?.name}</Text>
                <Text className='observe__species-latin'>{selectedSpecies?.scientificName}</Text>
                <Text className='observe__success-location'>{location}</Text>
              </View>
              <Button className='primary-button' onClick={reset}>继续观察</Button>
              <Button className='observe__not-found' onClick={() => Taro.switchTab({ url: '/pages/profile/index' })}>查看我的记录</Button>
            </View>
          )}
        </View>
      </ScrollView>

      <TabBar current='observe' />
    </View>
  );
}
