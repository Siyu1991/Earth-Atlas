import { View, Text } from '@tarojs/components';
import './index.scss';

interface Category {
  key: string;
  label: string;
  icon: string;
}

interface CategoryChipsProps {
  categories: Category[];
  selected: string;
  onSelect: (key: string) => void;
}

export default function CategoryChips({ categories, selected, onSelect }: CategoryChipsProps) {
  return (
    <View className='category-chips'>
      {categories.map((cat) => (
        <View
          key={cat.key}
          className={`category-chip ${selected === cat.key ? 'category-chip--active' : ''}`}
          onClick={() => onSelect(cat.key)}
        >
          <Text className='category-chip__icon'>{cat.icon}</Text>
          <Text className='category-chip__label'>{cat.label}</Text>
        </View>
      ))}
    </View>
  );
}
