const store = require('./utils/store')

App({
  globalData: {
    userInfo: null,
    version: '1.0.0',
    // 发布成功 / 下架成功后，回首页时置 true 触发列表刷新
    refreshList: false
  },

  onLaunch() {
    store.init()
    this.globalData.userInfo = store.getUser()
  },

  /**
   * 登录态统一放在 store + globalData 两处，页面只读 globalData
   */
  setUser(user) {
    this.globalData.userInfo = user
    store.saveUser(user)
  },

  clearUser() {
    this.globalData.userInfo = null
    store.clearUser()
  }
})
