<template>
  <div class="app">
    <div class="screen">
      <!-- Header -->
      <header class="header">
        <div class="brand">
          <svg class="logo" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#2E7D32" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <path d="M2 12h20"/>
            <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10A15.3 15.3 0 0 1 12 2z"/>
          </svg>
          <span class="name">{{ t('brand') }}</span>
        </div>
        <button class="bell" aria-label="Notifications">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#1a1d18" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
            <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
          </svg>
          <span class="dot"></span>
        </button>
      </header>

      <!-- Main Content Area -->
      <div class="content">

        <!-- HERO -->
        <section class="hero">
          <div class="hero-left">
            <p class="eyebrow">{{ t('daily') }}</p>
            <h1 class="title">{{ t(`species.${currentSpecies.id}.name`) }}</h1>
            <p class="latin">{{ currentSpecies.latin }}</p>
            <div class="badge">
              <span class="badge-dot"></span>
              <span class="badge-text">
                <strong>{{ t(currentSpecies.conservationKey) }}</strong>
                <small>{{ currentSpecies.org }}</small>
              </span>
            </div>
            <div class="stats">
              <div class="stat">
                <p class="v">{{ currentSpecies.cataloged }}</p>
                <p class="k">{{ t('cataloged') }}</p>
              </div>
              <div class="stat">
                <p class="v">{{ currentSpecies.observations }}</p>
                <p class="k">{{ t('observations') }}</p>
              </div>
              <div class="stat">
                <p class="v">{{ currentSpecies.countries }}</p>
                <p class="k">{{ t('countries') }}</p>
              </div>
            </div>
          </div>
          <div class="hero-right"
               @touchstart.passive="onTouchStart"
               @touchend="onTouchEnd"
               @mousedown="onTouchStart"
               @mouseup="onTouchEnd">
            <div class="animal-shadow"></div>
            <img v-if="currentSpecies.img" class="animal-img" :src="currentSpecies.img" :alt="t(`species.${currentSpecies.id}.name`)" />
          </div>
        </section>

        <!-- Hero arrows -->
        <div class="hero-arrows">
          <button class="arrow-btn" :disabled="activeIndex === 0" @click="activeIndex--">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M15 18l-6-6 6-6"/></svg>
          </button>
          <span class="arrow-count">{{ activeIndex + 1 }} / {{ speciesList.length }}</span>
          <button class="arrow-btn" :disabled="activeIndex === speciesList.length - 1" @click="activeIndex++">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 18l6-6-6-6"/></svg>
          </button>
        </div>

        <!-- GLOBE + SEARCH -->
        <section class="globe-section">
          <Globe
            :latitude="currentSpecies.lat"
            :longitude="currentSpecies.lng"
            :points="currentSpecies.distribution"
            :arc-color="currentSpecies.arcColor"
          />
          <div class="search-overlay">
            <div class="search">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9e9e9e" stroke-width="2" stroke-linecap="round">
                <circle cx="11" cy="11" r="7" />
                <path d="m20 20-3.6-3.6" />
              </svg>
              <input type="text" :placeholder="t('search')" />
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9e9e9e" stroke-width="1.8" stroke-linecap="round">
                <path d="M4 7h9M17.5 7H20M4 17h2.5M11 17h9" />
                <circle cx="15" cy="7" r="2.3" fill="#fff" />
                <circle cx="8.5" cy="17" r="2.3" fill="#fff" />
              </svg>
            </div>
          </div>
        </section>

        <!-- CATEGORY CARDS -->
        <nav class="categories">
          <button v-for="c in categories" :key="c.key" class="cat-card">
            <span class="cat-img">
              <img :src="c.icon" :alt="t(c.key)" width="48" height="48" />
            </span>
            <span class="cat-label">{{ t(c.key) }}</span>
          </button>
        </nav>

        <!-- NETWORK STATUS -->
        <div class="network-card">
          <div class="nc-left">
            <p class="nc-title">{{ t('networkStatus') }}</p>
            <p class="nc-sub">{{ t('networkStatusLive') }}</p>
          </div>
          <div class="nc-right">
            <span class="live-dot"></span>
            <span class="nc-live">{{ t('live') }}</span>
          </div>
        </div>

      </div>

      <!-- BOTTOM NAVIGATION -->
      <nav class="tabbar">
        <button class="tab active">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88"/>
          </svg>
          <span class="tab-label">{{ t('tabExplore') }}</span>
        </button>
        <button class="tab">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
            <circle cx="12" cy="10" r="3"/>
          </svg>
          <span class="tab-label">{{ t('tabAtlas') }}</span>
        </button>
        <button class="tab tab-camera">
          <span class="camera-ring">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/>
              <circle cx="12" cy="13" r="4"/>
            </svg>
          </span>
        </button>
        <button class="tab">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
            <circle cx="9" cy="7" r="4"/>
            <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
            <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
          </svg>
          <span class="tab-label">{{ t('tabCommunity') }}</span>
        </button>
        <button class="tab">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
            <circle cx="12" cy="7" r="4"/>
          </svg>
          <span class="tab-label">{{ t('tabProfile') }}</span>
        </button>
      </nav>

      <!-- Home Indicator -->
      <div class="home-indicator">
        <div class="bar"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import Globe from './components/Globe.vue'

const { t } = useI18n()

const speciesList = ref([
  {
    id: 'parrot',
    latin: 'Pyrrhura molinae',
    img: new URL('./assets/animals/pyrrhura_molinae.png', import.meta.url).href,
    lat: -17.0,
    lng: -65.0,
    conservationKey: 'leastConcern',
    org: 'IUCN',
    cataloged: '2.4M+',
    observations: '78.6M+',
    countries: '238',
    arcColor: '#4a9e5c',
    distribution: [
      { lat: -17.0, lng: -65.0 },
      { lat: -15.0, lng: -60.0 },
      { lat: -22.0, lng: -58.0 },
      { lat: -12.0, lng: -68.0 },
    ],
  },
  {
    id: 'seal',
    latin: 'Phoca largha',
    img: new URL('./assets/animals/phoca _largha.png', import.meta.url).href,
    lat: 55.0,
    lng: 160.0,
    conservationKey: 'leastConcern',
    org: 'IUCN',
    cataloged: '2.4M+',
    observations: '78.6M+',
    countries: '238',
    arcColor: '#4a9e5c',
    distribution: [
      { lat: 55.0, lng: 160.0 },
      { lat: 52.0, lng: 155.0 },
      { lat: 60.0, lng: 165.0 },
      { lat: 48.0, lng: 140.0 },
    ],
  },
  {
    id: 'deer',
    latin: 'Cervus nippon',
    img: new URL('./assets/animals/cervus_nippon.png', import.meta.url).href,
    lat: 35.0,
    lng: 135.0,
    conservationKey: 'leastConcern',
    org: 'IUCN',
    cataloged: '2.4M+',
    observations: '78.6M+',
    countries: '238',
    arcColor: '#4a9e5c',
    distribution: [
      { lat: 35.0, lng: 135.0 },
      { lat: 36.0, lng: 140.0 },
      { lat: 34.0, lng: 132.0 },
      { lat: 38.0, lng: 128.0 },
    ],
  },
])

const activeIndex = ref(0)
const currentSpecies = computed(() => speciesList.value[activeIndex.value])

const categories = [
  { key: 'animals', icon: new URL('./assets/category/animals.png', import.meta.url).href },
  { key: 'plants', icon: new URL('./assets/category/plants.png', import.meta.url).href },
  { key: 'fungi', icon: new URL('./assets/category/fungi.png', import.meta.url).href },
  { key: 'insects', icon: new URL('./assets/category/insects.png', import.meta.url).href },
  { key: 'fish', icon: new URL('./assets/category/fish.png', import.meta.url).href },
]

let startX = 0
function onTouchStart(e) {
  startX = e.touches ? e.touches[0].clientX : e.clientX
}
function onTouchEnd(e) {
  const endX = e.changedTouches ? e.changedTouches[0].clientX : e.clientX
  const diff = startX - endX
  if (Math.abs(diff) > 50) {
    if (diff > 0 && activeIndex.value < speciesList.value.length - 1) activeIndex.value++
    else if (diff < 0 && activeIndex.value > 0) activeIndex.value--
  }
}
</script>

<style scoped>
* { margin: 0; padding: 0; box-sizing: border-box; }

.app {
  width: 100%;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f0f0;
  padding: 16px;
}

.screen {
  width: 393px;
  height: 852px;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
  border-radius: 48px;
  background: #ffffff;
  box-shadow:
    0 1px 2px rgba(0,0,0,0.04),
    0 4px 12px rgba(0,0,0,0.06),
    0 24px 60px -12px rgba(0,0,0,0.12);
}

/* ===== HEADER ===== */
.header {
  height: 56px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 8px;
}
.brand .name {
  font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
  font-size: 19px;
  font-weight: 600;
  color: #1a1d18;
  letter-spacing: -0.3px;
}
.bell {
  position: relative;
  background: none;
  border: none;
  padding: 4px;
  cursor: pointer;
}
.bell .dot {
  position: absolute;
  top: 2px;
  right: 2px;
  width: 8px;
  height: 8px;
  background: #34c759;
  border-radius: 50%;
  border: 2px solid #fff;
}

/* ===== CONTENT ===== */
.content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* ===== HERO ===== */
.hero {
  display: flex;
  align-items: flex-end;
  padding: 0 0 0 28px;
  height: 280px;
  flex-shrink: 0;
  position: relative;
}

.hero-left {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  padding-bottom: 8px;
  min-width: 0;
  padding-right: 8px;
}

.eyebrow {
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 2.5px;
  text-transform: uppercase;
  color: #a0a39a;
  margin-bottom: 5px;
}

.title {
  font-family: 'SF Pro Display', Georgia, serif;
  font-weight: 400;
  font-size: 32px;
  line-height: 1.05;
  color: #1a1d18;
  letter-spacing: -0.8px;
  margin-bottom: 2px;
}

.latin {
  font-size: 13px;
  font-style: italic;
  color: #9e9e9e;
  margin-bottom: 10px;
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px 5px 8px;
  background: #f5f7f5;
  border-radius: 8px;
  align-self: flex-start;
}
.badge-dot {
  width: 6px;
  height: 6px;
  background: #34c759;
  border-radius: 50%;
}
.badge-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}
.badge-text strong {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.5px;
  color: #34c759;
}
.badge-text small {
  font-size: 9px;
  color: #9e9e9e;
  letter-spacing: 0.3px;
}

.stats {
  display: flex;
  gap: 16px;
  margin-top: 12px;
}
.stat {
  min-width: 0;
}
.stat .v {
  font-size: 15px;
  font-weight: 600;
  color: #1a1d18;
  letter-spacing: -0.3px;
  white-space: nowrap;
}
.stat .k {
  font-size: 8px;
  font-weight: 500;
  letter-spacing: 0.8px;
  text-transform: uppercase;
  color: #a0a39a;
  margin-top: 1px;
}

.hero-right {
  width: 220px;
  height: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  flex-shrink: 0;
  cursor: grab;
  user-select: none;
  position: relative;
}
.hero-right:active { cursor: grabbing; }

.animal-shadow {
  position: absolute;
  bottom: 4px;
  left: 50%;
  transform: translateX(-50%);
  width: 130px;
  height: 20px;
  background: radial-gradient(ellipse, rgba(0,0,0,0.15) 0%, rgba(0,0,0,0) 70%);
  border-radius: 50%;
  z-index: 0;
}

.animal-img {
  max-width: 100%;
  max-height: 92%;
  object-fit: contain;
  object-position: bottom;
  filter: drop-shadow(0 6px 20px rgba(0,0,0,0.12));
  transition: opacity 0.3s ease;
  position: relative;
  z-index: 1;
}

/* ===== HERO ARROWS ===== */
.hero-arrows {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  height: 28px;
  flex-shrink: 0;
}
.arrow-btn {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: 1px solid #e0e0e0;
  background: #fff;
  display: grid;
  place-items: center;
  cursor: pointer;
  color: #1a1d18;
  transition: all 0.2s ease;
}
.arrow-btn:hover:not(:disabled) {
  background: #f5f5f5;
  border-color: #ccc;
}
.arrow-btn:disabled {
  opacity: 0.3;
  cursor: default;
}
.arrow-count {
  font-size: 12px;
  font-weight: 500;
  color: #9e9e9e;
  letter-spacing: 0.5px;
  min-width: 36px;
  text-align: center;
}

/* ===== GLOBE ===== */
.globe-section {
  flex: 1;
  position: relative;
  margin: 0 -16px;
  min-height: 0;
  overflow: hidden;
}
.globe-section::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 80px;
  background: linear-gradient(to bottom, rgba(255,255,255,0) 0%, rgba(255,255,255,1) 100%);
  pointer-events: none;
  z-index: 5;
}

.search-overlay {
  position: absolute;
  bottom: 12px;
  left: 24px;
  right: 24px;
  z-index: 10;
}
.search {
  height: 44px;
  background: #ffffff;
  border: 1px solid #ececec;
  border-radius: 22px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 16px;
  box-shadow:
    0 2px 8px rgba(0,0,0,0.06),
    0 8px 24px rgba(0,0,0,0.08);
}
.search input {
  flex: 1;
  border: none;
  outline: none;
  background: none;
  font-family: 'SF Pro Text', -apple-system, sans-serif;
  font-size: 13px;
  color: #1a1d18;
}
.search input::placeholder { color: #b0b3ac; }

/* ===== CATEGORY ===== */
.categories {
  display: flex;
  gap: 10px;
  padding: 12px 24px 0;
  flex-shrink: 0;
}
.cat-card {
  flex: 1;
  height: 52px;
  background: #f9f9f9;
  border: 1px solid #f0f0f0;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.cat-card:hover {
  background: #f2f2f2;
  transform: translateY(-1px);
}
.cat-img {
  display: flex;
  align-items: center;
  justify-content: center;
}
.cat-img img {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  object-fit: cover;
}
.cat-label {
  font-size: 10px;
  font-weight: 500;
  color: #6b6b6b;
  letter-spacing: 0.2px;
}

/* ===== NETWORK STATUS ===== */
.network-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 10px 24px 0;
  padding: 10px 16px;
  background: rgba(249, 249, 249, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid #f0f0f0;
  border-radius: 12px;
  flex-shrink: 0;
}
.nc-title {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 1px;
  text-transform: uppercase;
  color: #6b6b6b;
}
.nc-sub {
  font-size: 10px;
  color: #a0a39a;
  margin-top: 1px;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}
.nc-right {
  display: flex;
  align-items: center;
  gap: 6px;
}
.live-dot {
  width: 6px;
  height: 6px;
  background: #34c759;
  border-radius: 50%;
  animation: pulse 2s ease-in-out infinite;
}
.nc-live {
  font-size: 12px;
  font-weight: 600;
  color: #34c759;
}
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

/* ===== TAB BAR ===== */
.tabbar {
  flex-shrink: 0;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-around;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-top: none;
  padding: 0 8px;
  position: relative;
}
.tabbar::before,
.tabbar::after {
  content: '';
  position: absolute;
  top: 0;
  height: 0.5px;
  background: #e5e5e5;
}
.tabbar::before {
  left: 8px;
  right: calc(50% + 28px);
}
.tabbar::after {
  left: calc(50% + 28px);
  right: 8px;
}
.tab {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px 0;
  color: rgba(167, 175, 184, 0.8);
  transition: color 0.2s ease;
}
.tab.active {
  color: #2E7D32;
  filter: drop-shadow(0 0 3px rgba(46, 125, 50, 0.05));
}
.tab-label {
  font-size: 10px;
  font-weight: 500;
  color: #6b6b6b;
  letter-spacing: 0.2px;
}
.tab.active .tab-label {
  color: #2E7D32;
  font-weight: 600;
}
.tab-camera {
  position: relative;
}
.camera-ring {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: linear-gradient(135deg, #5fa869 0%, #2E7D32 100%);
  display: grid;
  place-items: center;
  color: #fff;
  box-shadow:
    0 4px 16px rgba(46, 125, 50, 0.35),
    0 8px 28px rgba(46, 125, 50, 0.25),
    0 0 0 4px rgba(46, 125, 50, 0.1);
  margin-top: -22px;
}

/* ===== HOME INDICATOR ===== */
.home-indicator {
  height: 22px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
}
.home-indicator .bar {
  width: 134px;
  height: 5px;
  background: #1a1d18;
  border-radius: 3px;
}
</style>
