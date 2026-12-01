const api = require('../../utils/api')

Page({
  data: {
    needLogin: false,
    categories: [],
    conditions: [],
    categoryIndex: -1,
    conditionIndex: 2,
    images: [],
    form: {
      title: '',
      price: '',
      originalPrice: '',
      desc: '',
      place: '',
      category: '',
      condition: '9成新'
    },
    descLength: 0,
    submitting: false
  },

  onLoad() {
    this.setData({
      categories: api.getCategories().filter(function (item) {
        return item.key !== 'all'
      }),
      conditions: api.getConditions()
    })
  },

  onShow() {
    // 未登录时展示登录引导，而不是直接白屏（BUG-001 回归点）
    const user = getApp().globalData.userInfo
    this.setData({ needLogin: !user })
  },

  login() {
    const self = this
    wx.showLoading({ title: '登录中', mask: true })
    api
      .login()
      .then(function (user) {
        getApp().setUser(user)
        wx.hideLoading()
        self.setData({ needLogin: false })
        wx.showToast({ title: '登录成功', icon: 'none' })
      })
      .catch(function () {
        wx.hideLoading()
        wx.showToast({ title: '登录失败，请重试', icon: 'none' })
      })
  },

  onInput(e) {
    const field = e.currentTarget.dataset.field
    const value = e.detail.value
    const patch = {}
    patch['form.' + field] = value
    if (field === 'desc') {
      patch.descLength = value.length
    }
    this.setData(patch)
  },

  onCategoryChange(e) {
    const index = Number(e.detail.value)
    this.setData({
      categoryIndex: index,
      'form.category': this.data.categories[index].key
    })
  },

  onConditionChange(e) {
    const index = Number(e.detail.value)
    this.setData({
      conditionIndex: index,
      'form.condition': this.data.conditions[index]
    })
  },

  chooseImage() {
    const self = this
    const rest = 9 - this.data.images.length
    if (rest <= 0) {
      wx.showToast({ title: '最多上传 9 张图片', icon: 'none' })
      return
    }
    wx.chooseMedia({
      count: rest,
      mediaType: ['image'],
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: function (res) {
        const paths = res.tempFiles.map(function (file) {
          return file.tempFilePath
        })
        self.setData({ images: self.data.images.concat(paths).slice(0, 9) })
      }
    })
  },

  previewImage(e) {
    const index = Number(e.currentTarget.dataset.index)
    wx.previewImage({ current: this.data.images[index], urls: this.data.images })
  },

  deleteImage(e) {
    const index = Number(e.currentTarget.dataset.index)
    const images = this.data.images.slice()
    images.splice(index, 1)
    this.setData({ images: images })
  },

  resetForm() {
    this.setData({
      form: {
        title: '',
        price: '',
        originalPrice: '',
        desc: '',
        place: '',
        category: '',
        condition: '9成新'
      },
      categoryIndex: -1,
      conditionIndex: 2,
      images: [],
      descLength: 0
    })
  },

  submit() {
    if (this.data.submitting) return

    if (this.data.needLogin) {
      wx.showToast({ title: '请先登录', icon: 'none' })
      return
    }

    const form = this.data.form
    const payload = {
      title: form.title,
      price: form.price,
      originalPrice: form.originalPrice,
      category: form.category,
      condition: form.condition,
      desc: form.desc,
      place: form.place,
      images: this.data.images
    }

    const message = api.validateItem(payload)
    if (message) {
      wx.showToast({ title: message, icon: 'none' })
      return
    }

    const self = this
    this.setData({ submitting: true })

    api
      .publishItem(payload)
      .then(function () {
        wx.showToast({ title: '发布成功', icon: 'success' })
        self.setData({ submitting: false })
        self.resetForm()
        getApp().globalData.refreshList = true
        setTimeout(function () {
          wx.switchTab({ url: '/pages/index/index' })
        }, 800)
      })
      .catch(function (err) {
        self.setData({ submitting: false })
        wx.showToast({ title: err.message || '发布失败，请重试', icon: 'none' })
      })
  }
})
