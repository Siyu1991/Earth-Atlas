export default defineAppConfig({
  pages: [
    'pages/home/index',
    'pages/globe/index',
    'pages/observe/index',
    'pages/species/index',
    'pages/relationships/index',
    'pages/illustration/index',
    'pages/nearby/index',
    'pages/community/index',
    'pages/rank/index',
    'pages/profile/index',
  ],
  window: {
    backgroundTextStyle: 'light',
    navigationBarBackgroundColor: '#FFFFFF',
    navigationBarTitleText: '地球图鉴',
    navigationBarTextStyle: 'black',
    backgroundColor: '#F5F5F5',
  },
  tabBar: {
    color: '#9E9E9E',
    selectedColor: '#2E7D32',
    backgroundColor: '#FFFFFF',
    borderStyle: 'white',
    list: [
      {
        pagePath: 'pages/home/index',
        text: '探索',
        iconPath: 'assets/icons/explore.png',
        selectedIconPath: 'assets/icons/explore-active.png',
      },
      {
        pagePath: 'pages/globe/index',
        text: '图鉴',
        iconPath: 'assets/icons/atlas.png',
        selectedIconPath: 'assets/icons/atlas-active.png',
      },
      {
        pagePath: 'pages/observe/index',
        text: '观察',
        iconPath: 'assets/icons/observe.png',
        selectedIconPath: 'assets/icons/observe-active.png',
      },
      {
        pagePath: 'pages/community/index',
        text: '社区',
        iconPath: 'assets/icons/community.png',
        selectedIconPath: 'assets/icons/community-active.png',
      },
      {
        pagePath: 'pages/profile/index',
        text: '我的',
        iconPath: 'assets/icons/profile.png',
        selectedIconPath: 'assets/icons/profile-active.png',
      },
    ],
  },
});
