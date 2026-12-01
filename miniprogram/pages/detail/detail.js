const api = require('../../utils/api')

Page({
  data: {
    item: null,
    categoryName: '',
    isFav: false,
    notFound: false,
    loading: true,
    // 联系卖家弹层（自绘，不依赖 wx.showModal）
    showContact: false,
    contactName: '',
    contactWechat: '',
    contactPlace: ''
  },

  onLoad(options) {
    this.id = options.id
    this.loadDetail()
  },

  loadDetail() {
    const self = this
    api
      .getItem(this.id)
      .then(function (item) {
        self.setData({
          item: item,
          categoryName: api.getCategoryName(item.category),
          isFav: api.isFavorite(item.id),
          loading: false
        })
        // 浏览数只在页面首次加载时 +1
        const views = api.addView(item.id)
        if (views) {
          self.setData({ 'item.views': views })
        }
      })
      .catch(function () {
        self.setData({ loading: false, notFound: true })
      })
  },

  toggleFav() {
    const self = this
    api.toggleFavorite(this.data.item.id).then(function (fav) {
      self.setData({ isFav: fav })
      wx.showToast({ title: fav ? '已加入收藏' : '已取消收藏', icon: 'none' })
    })
  },

  contact() {
    console.log('[detail] tap contact')
    const item = this.data.item || {}
    const seller = item.seller || {}
    const wechat = seller.wechat

    if (!wechat) {
      wx.showToast({ title: '卖家未填写微信号', icon: 'none' })
      return
    }

    this.setData({
      showContact: true,
      contactName: seller.name || '同学',
      contactWechat: wechat,
      contactPlace: item.place || '校内面交'
    })
  },

  copyWechat() {
    const self = this
    wx.setClipboardData({
      data: this.data.contactWechat,
      success: function () {
        self.setData({ showContact: false })
      }
    })
  },

  closeContact() {
    this.setData({ showContact: false })
  },

  // 阻止点击弹层内容时冒泡到遮罩
  noop() {},

  previewCover() {
    const item = this.data.item
    if (!item.images || !item.images.length) return
    wx.previewImage({ current: item.images[0], urls: item.images })
  },

  backHome() {
    wx.switchTab({ url: '/pages/index/index' })
  },

  onShareAppMessage() {
    const item = this.data.item || {}
    return {
      title: item.title ? item.title + '  ¥' + item.priceText : '校园淘 · 校园二手交易',
      path: '/pages/detail/detail?id=' + this.id
    }
  }
})
