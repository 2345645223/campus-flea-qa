/**
 * 数据接口层（Mock 实现）
 *
 * 说明：为便于答辩 / 演示时零依赖运行，本层直接读写本地缓存并模拟 200~400ms 网络延时。
 * 若接入真实后端，只需把 USE_REMOTE 置为 true，并实现 _request 中的 wx.request 分支，
 * mock-server 目录下的 Node 服务已经按同样的路径与报文结构实现，可直接联调。
 */
const store = require('./store')
const seed = require('./data')
const util = require('./util')

const USE_REMOTE = false
const BASE_URL = 'http://127.0.0.1:3000'
const CONF = {
  // 模拟网络延时（ms），弱网测试时可临时调大到 2000
  delay: 280,
  pageSize: 10
}

function wait(ms) {
  return new Promise(function (resolve) {
    setTimeout(resolve, ms)
  })
}

function bizError(message, code) {
  const err = new Error(message)
  err.code = code || 400
  return err
}

function request(options) {
  // 真实后端分支，默认不启用
  return new Promise(function (resolve, reject) {
    wx.request({
      url: BASE_URL + options.url,
      method: options.method || 'GET',
      data: options.data || {},
      success: function (res) {
        if (res.statusCode === 200 && res.data && res.data.code === 0) {
          resolve(res.data.data)
        } else {
          reject(bizError((res.data && res.data.msg) || '服务异常', res.statusCode))
        }
      },
      fail: function () {
        reject(bizError('网络异常，请稍后重试', 500))
      }
    })
  })
}

function visibleItems() {
  return store.getItems().filter(function (item) {
    return item.status !== 'deleted'
  })
}

function matchKeyword(item, keyword) {
  const kw = keyword.toLowerCase()
  return (
    String(item.title || '').toLowerCase().indexOf(kw) > -1 ||
    String(item.desc || '').toLowerCase().indexOf(kw) > -1
  )
}

/**
 * 商品列表：支持关键词、分类、分页
 * @returns {Promise<{list, total, page, hasMore}>}
 */
function getItems(params) {
  const query = params || {}
  const keyword = String(query.keyword || '').trim()
  const category = query.category || 'all'
  const page = Number(query.page || 1)
  const size = Number(query.size || CONF.pageSize)

  if (USE_REMOTE) {
    return request({
      url: '/api/items',
      data: { keyword: keyword, category: category, page: page, size: size }
    })
  }

  return wait(CONF.delay).then(function () {
    let list = visibleItems()

    if (category !== 'all') {
      list = list.filter(function (item) {
        return item.category === category
      })
    }

    if (keyword) {
      list = list.filter(function (item) {
        return matchKeyword(item, keyword)
      })
    }

    list.sort(function (a, b) {
      return b.publishTime - a.publishTime
    })

    const total = list.length
    const start = (page - 1) * size
    const pageList = list.slice(start, start + size).map(util.decorateItem)

    return {
      list: pageList,
      total: total,
      page: page,
      hasMore: start + size < total
    }
  })
}

/** 商品详情；不存在或已删除时 reject */
function getItem(id) {
  if (USE_REMOTE) {
    return request({ url: '/api/items/' + id })
  }

  return wait(CONF.delay).then(function () {
    const target = store.getItems().filter(function (item) {
      return String(item.id) === String(id) && item.status !== 'deleted'
    })[0]
    if (!target) {
      throw bizError('商品不存在或已下架', 404)
    }
    return util.decorateItem(target)
  })
}

/**
 * 发布商品：前端 + 接口层双重校验，接口层校验为最终兜底
 * 校验规则与需求文档 5.1 字段表保持一致
 */
function validateItem(payload) {
  const title = String(payload.title || '').trim()
  const price = Number(payload.price)
  const originalPrice = Number(payload.originalPrice)
  const desc = String(payload.desc || '').trim()

  if (!title) return '请填写商品标题'
  if (title.length < 2) return '标题至少 2 个字'
  if (title.length > 30) return '标题最多 30 个字'
  if (!payload.category) return '请选择商品分类'
  if (payload.price === '' || payload.price === null || payload.price === undefined) return '请填写价格'
  if (isNaN(price)) return '价格必须是数字'
  if (price <= 0) return '价格必须大于 0'
  if (price > 9999) return '价格不能超过 9999'
  if (!/^\d+(\.\d{1,2})?$/.test(String(payload.price).trim())) return '价格最多保留两位小数'
  if (payload.originalPrice !== '' && payload.originalPrice !== null && payload.originalPrice !== undefined) {
    if (isNaN(originalPrice) || originalPrice <= 0) return '原价必须是大于 0 的数字'
    if (originalPrice < price) return '原价不能低于售价'
  }
  if (desc.length > 200) return '描述最多 200 个字'
  if ((payload.images || []).length > 9) return '最多上传 9 张图片'
  return ''
}

function publishItem(payload) {
  if (USE_REMOTE) {
    return request({ url: '/api/items', method: 'POST', data: payload })
  }

  return wait(CONF.delay).then(function () {
    const message = validateItem(payload)
    if (message) {
      throw bizError(message, 400)
    }

    const user = store.getUser() || { name: '游客', avatar: '🙂', college: '未登录', wechat: '' }
    const item = {
      id: 'u' + Date.now(),
      title: String(payload.title).trim(),
      price: Number(payload.price),
      originalPrice: payload.originalPrice === '' ? 0 : Number(payload.originalPrice),
      category: payload.category,
      condition: payload.condition || '9成新',
      desc: String(payload.desc || '').trim(),
      emoji: '🛍️',
      bg: '#eef2f0',
      images: payload.images || [],
      seller: {
        name: user.name,
        avatar: user.avatar,
        college: user.college,
        wechat: user.wechat
      },
      place: payload.place || '校内面交',
      campus: '广州商学院',
      publishTime: Date.now(),
      views: 0,
      status: 'on',
      mine: true
    }

    const items = store.getItems()
    items.unshift(item)
    store.saveItems(items)
    return util.decorateItem(item)
  })
}

/** 下架自己的商品 */
function offShelf(id) {
  return wait(CONF.delay).then(function () {
    const items = store.getItems()
    const target = items.filter(function (item) {
      return String(item.id) === String(id)
    })[0]
    if (!target) throw bizError('商品不存在', 404)
    target.status = 'off'
    store.saveItems(items)
    return true
  })
}

/** 删除自己的商品（逻辑删除，保留数据便于追溯） */
function removeItem(id) {
  return wait(CONF.delay).then(function () {
    const items = store.getItems()
    const target = items.filter(function (item) {
      return String(item.id) === String(id)
    })[0]
    if (!target) throw bizError('商品不存在', 404)
    target.status = 'deleted'
    store.saveItems(items)
    return true
  })
}

/** 收藏 / 取消收藏，返回收藏后的状态 */
function toggleFavorite(id) {
  return wait(120).then(function () {
    const ids = store.getFavIds()
    const index = ids.indexOf(String(id))
    if (index > -1) {
      ids.splice(index, 1)
      store.saveFavIds(ids)
      return false
    }
    ids.unshift(String(id))
    store.saveFavIds(ids)
    return true
  })
}

function isFavorite(id) {
  return store.getFavIds().indexOf(String(id)) > -1
}

function getFavorites() {
  return wait(CONF.delay).then(function () {
    const ids = store.getFavIds()
    const items = store.getItems()
    return ids
      .map(function (id) {
        return items.filter(function (item) {
          return String(item.id) === id
        })[0]
      })
      .filter(function (item) {
        return item && item.status !== 'deleted'
      })
      .map(util.decorateItem)
  })
}

function getMyItems() {
  return wait(CONF.delay).then(function () {
    return store
      .getItems()
      .filter(function (item) {
        return item.mine && item.status !== 'deleted'
      })
      .map(util.decorateItem)
  })
}

function getStats() {
  const items = store.getItems()
  const mine = items.filter(function (item) {
    return item.mine && item.status !== 'deleted'
  })
  const views = mine.reduce(function (sum, item) {
    return sum + Number(item.views || 0)
  }, 0)
  return {
    published: mine.length,
    favorites: store.getFavIds().length,
    views: views
  }
}

/** 模拟微信登录：真实项目应走 wx.login + code2session */
function login() {
  return wait(CONF.delay).then(function () {
    const user = {
      id: 'u' + Date.now(),
      name: '陈同学',
      avatar: '🧑',
      college: '信息工程学院',
      wechat: 'chen_2019',
      campus: '广州商学院'
    }
    store.saveUser(user)
    return user
  })
}

function logout() {
  store.clearUser()
  return Promise.resolve(true)
}

/** 浏览数 +1，仅在页面 onLoad 调用一次，避免 onShow 重复计数 */
function addView(id) {
  const items = store.getItems()
  const target = items.filter(function (item) {
    return String(item.id) === String(id)
  })[0]
  if (target && target.status !== 'deleted') {
    target.views = Number(target.views || 0) + 1
    store.saveItems(items)
    return target.views
  }
  return 0
}

function getCategories() {
  return seed.categories
}

function getConditions() {
  return seed.conditions
}

function getCategoryName(key) {
  const target = seed.categories.filter(function (item) {
    return item.key === key
  })[0]
  return target ? target.name : ''
}

/** 清空本地数据并重建种子数据 */
function resetData() {
  return new Promise(function (resolve) {
    store.init(true)
    resolve(true)
  })
}

module.exports = {
  CONF,
  validateItem,
  getItems,
  getItem,
  publishItem,
  offShelf,
  removeItem,
  toggleFavorite,
  isFavorite,
  getFavorites,
  getMyItems,
  getStats,
  login,
  logout,
  addView,
  getCategories,
  getConditions,
  getCategoryName,
  resetData
}
