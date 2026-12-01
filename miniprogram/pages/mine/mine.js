const api = require('../../utils/api')

Page({
  data: {
    user: null,
    stats: { published: 0, favorites: 0, views: 0 },
    tab: 'publish',
    myItems: [],
    favItems: [],
    loading: true
  },

  onShow() {
    this.refresh()
  },

  refresh() {
    const self = this
    const user = getApp().globalData.userInfo
    this.setData({ user: user, stats: api.getStats() })

    if (!user) {
      this.setData({ myItems: [], favItems: [], loading: false })
      return
    }

    Promise.all([api.getMyItems(), api.getFavorites()])
      .then(function (res) {
        self.setData({ myItems: res[0], favItems: res[1], loading: false })
      })
      .catch(function () {
        self.setData({ loading: false })
      })
  },

  login() {
    const self = this
    wx.showLoading({ title: '登录中', mask: true })
    api
      .login()
      .then(function (user) {
        getApp().setUser(user)
        wx.hideLoading()
        self.refresh()
        wx.showToast({ title: '登录成功', icon: 'none' })
      })
      .catch(function () {
        wx.hideLoading()
        wx.showToast({ title: '登录失败，请重试', icon: 'none' })
      })
  },

  logout() {
    const self = this
    wx.showModal({
      title: '退出登录',
      content: '退出后需要重新登录才能发布和收藏，确定退出？',
      success: function (res) {
        if (!res.confirm) return
        getApp().clearUser()
        self.refresh()
        wx.showToast({ title: '已退出登录', icon: 'none' })
      }
    })
  },

  onTabTap(e) {
    const tab = e.currentTarget.dataset.tab
    if (tab === this.data.tab) return
    this.setData({ tab: tab })
  },

  goDetail(e) {
    wx.navigateTo({ url: '/pages/detail/detail?id=' + e.currentTarget.dataset.id })
  },

  goPublish() {
    wx.switchTab({ url: '/pages/publish/publish' })
  },

  goHome() {
    wx.switchTab({ url: '/pages/index/index' })
  },

  offShelf(e) {
    const self = this
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '下架商品',
      content: '下架后其他同学将看不到这件商品，可以重新发布，确定下架？',
      success: function (res) {
        if (!res.confirm) return
        api.offShelf(id).then(function () {
          getApp().globalData.refreshList = true
          self.refresh()
          wx.showToast({ title: '已下架', icon: 'none' })
        })
      }
    })
  },

  removeItem(e) {
    const self = this
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '删除商品',
      content: '删除后不可恢复，确定删除？',
      confirmColor: '#e05a4f',
      success: function (res) {
        if (!res.confirm) return
        api.removeItem(id).then(function () {
          getApp().globalData.refreshList = true
          self.refresh()
          wx.showToast({ title: '已删除', icon: 'none' })
        })
      }
    })
  },

  unfavorite(e) {
    const self = this
    const id = e.currentTarget.dataset.id
    api.toggleFavorite(id).then(function () {
      // 取消收藏后立即刷新列表（BUG-011 回归点）
      self.refresh()
      wx.showToast({ title: '已取消收藏', icon: 'none' })
    })
  },

  clearCache() {
    const self = this
    wx.showModal({
      title: '清除缓存',
      content: '将清空本机发布的商品、收藏和登录状态，并恢复演示数据，确定继续？',
      success: function (res) {
        if (!res.confirm) return
        api.resetData().then(function () {
          getApp().clearUser()
          self.setData({ tab: 'publish' })
          self.refresh()
          wx.showToast({ title: '已恢复演示数据', icon: 'none' })
        })
      }
    })
  },

  about() {
    wx.showModal({
      title: '关于校园淘',
      content: '校园淘 v1.0.0\n广商校园二手交易小程序（测试练习项目）\n技术栈：原生小程序 + 本地缓存 Mock',
      showCancel: false,
      confirmText: '知道了'
    })
  }
})
