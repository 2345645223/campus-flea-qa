const api = require('../../utils/api')

const PAGE_SIZE = 10

Page({
  data: {
    keyword: '',
    categories: [],
    activeCategory: 'all',
    list: [],
    page: 1,
    total: 0,
    hasMore: true,
    loading: true,
    loadingMore: false
  },

  onLoad() {
    this.setData({ categories: api.getCategories() })
    this.loadList(true)
  },

  onShow() {
    const app = getApp()
    // 发布 / 下架成功后回到首页，需要刷新列表
    if (app.globalData.refreshList) {
      app.globalData.refreshList = false
      this.loadList(true)
    }
  },

  onPullDownRefresh() {
    this.loadList(true, function () {
      wx.stopPullDownRefresh()
      wx.showToast({ title: '已刷新', icon: 'none', duration: 800 })
    })
  },

  onReachBottom() {
    if (this.data.hasMore && !this.data.loading && !this.data.loadingMore) {
      this.loadList(false)
    }
  },

  /**
   * @param {boolean} reset 是否重置到第一页
   * @param {Function} done 结束回调（下拉刷新需要停止动画）
   */
  loadList(reset, done) {
    const self = this
    if (reset) {
      this.setData({ loading: true, page: 1 })
    } else {
      this.setData({ loadingMore: true })
    }

    const page = reset ? 1 : this.data.page + 1

    api
      .getItems({
        keyword: this.data.keyword,
        category: this.data.activeCategory,
        page: page,
        size: PAGE_SIZE
      })
      .then(function (res) {
        self.setData({
          list: reset ? res.list : self.data.list.concat(res.list),
          page: page,
          total: res.total,
          hasMore: res.hasMore,
          loading: false,
          loadingMore: false
        })
        if (done) done()
      })
      .catch(function (err) {
        self.setData({ loading: false, loadingMore: false })
        if (done) done()
        wx.showToast({ title: err.message || '加载失败', icon: 'none' })
      })
  },

  onKeywordInput(e) {
    this.setData({ keyword: e.detail.value })
  },

  onSearch() {
    this.loadList(true)
  },

  onClearKeyword() {
    const self = this
    this.setData({ keyword: '' }, function () {
      self.loadList(true)
    })
  },

  onCategoryTap(e) {
    const key = e.currentTarget.dataset.key
    if (key === this.data.activeCategory) return
    this.setData({ activeCategory: key })
    this.loadList(true)
  },

  goDetail(e) {
    wx.navigateTo({ url: '/pages/detail/detail?id=' + e.currentTarget.dataset.id })
  },

  goPublish() {
    wx.switchTab({ url: '/pages/publish/publish' })
  },

  onShareAppMessage() {
    return {
      title: '校园淘 · 广商二手交易，毕业清仓都在这里',
      path: '/pages/index/index'
    }
  }
})
