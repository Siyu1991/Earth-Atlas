import { View, Text, Input } from '@tarojs/components';
import { useState } from 'react';
import './index.scss';

interface SearchBarProps {
  placeholder?: string;
  value?: string;
  onChange?: (value: string) => void;
  onSearch?: (value: string) => void;
  onFocus?: () => void;
  onBlur?: () => void;
  showCancel?: boolean;
  onCancel?: () => void;
}

export default function SearchBar({
  placeholder = 'Search species, location or taxonomy...',
  value: controlledValue,
  onChange,
  onSearch,
  onFocus,
  onBlur,
  showCancel = false,
  onCancel,
}: SearchBarProps) {
  const [internalValue, setInternalValue] = useState('');
  const [isFocused, setIsFocused] = useState(false);

  const value = controlledValue !== undefined ? controlledValue : internalValue;

  const handleChange = (e) => {
    const val = e.detail.value;
    setInternalValue(val);
    onChange?.(val);
  };

  const handleFocus = () => {
    setIsFocused(true);
    onFocus?.();
  };

  const handleBlur = () => {
    setIsFocused(false);
    onBlur?.();
  };

  const handleConfirm = () => {
    onSearch?.(value);
  };

  const handleClear = () => {
    setInternalValue('');
    onChange?.('');
  };

  return (
    <View className={`searchbar ${isFocused ? 'searchbar--focused' : ''}`}>
      <View className='searchbar__icon'>
        <Text className='searchbar__icon-text'>🔍</Text>
      </View>
      <Input
        className='searchbar__input'
        type='text'
        placeholder={placeholder}
        value={value}
        onInput={handleChange}
        onFocus={handleFocus}
        onBlur={handleBlur}
        onConfirm={handleConfirm}
        confirmType='search'
      />
      {value.length > 0 && (
        <View className='searchbar__clear' onClick={handleClear}>
          <Text className='searchbar__clear-text'>✕</Text>
        </View>
      )}
      {showCancel && (
        <View className='searchbar__cancel' onClick={onCancel}>
          <Text className='searchbar__cancel-text'>Cancel</Text>
        </View>
      )}
    </View>
  );
}
