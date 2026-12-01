/**
 * 本地存储层：所有数据落在 wx.storage，卸载小程序后清空
 * key 统一前缀 cf_
 */
const seed = require('./data')

const KEY_ITEMS = 'cf_items'
const KEY_FAVS = 'cf_favs'
const KEY_USER = 'cf_user'
const KEY_VERSION = 'cf_data_version'
const DATA_VERSION = '1.0.0'

function clone(value) {
  return JSON.parse(JSON.stringify(value))
}

/** 首次启动或数据结构升级时写入种子数据 */
function init(force) {
  const storedVersion = wx.getStorageSync(KEY_VERSION)
  if (force || storedVersion !== DATA_VERSION) {
    wx.setStorageSync(KEY_ITEMS, clone(seed.items))
    wx.setStorageSync(KEY_FAVS, [])
    wx.setStorageSync(KEY_VERSION, DATA_VERSION)
  }
}

function getItems() {
  return wx.getStorageSync(KEY_ITEMS) || []
}

function saveItems(items) {
  wx.setStorageSync(KEY_ITEMS, items)
}

function getFavIds() {
  return wx.getStorageSync(KEY_FAVS) || []
}

function saveFavIds(ids) {
  wx.setStorageSync(KEY_FAVS, ids)
}

function getUser() {
  return wx.getStorageSync(KEY_USER) || null
}

function saveUser(user) {
  wx.setStorageSync(KEY_USER, user)
}

function clearUser() {
  wx.removeStorageSync(KEY_USER)
}

module.exports = {
  DATA_VERSION,
  init,
  getItems,
  saveItems,
  getFavIds,
  saveFavIds,
  getUser,
  saveUser,
  clearUser
}
