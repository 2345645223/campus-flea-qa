/**
 * 纯函数工具：价格、时间、文本展示格式化
 */

function pad(n) {
  return n < 10 ? '0' + n : '' + n
}

/** 价格展示：整数不带小数，小数最多两位且去掉末尾 0 */
function formatPrice(value) {
  const num = Number(value)
  if (isNaN(num)) return '0'
  if (Number.isInteger(num)) return String(num)
  return num.toFixed(2).replace(/0+$/, '').replace(/\.$/, '')
}

/** 列表相对时间：刚刚 / x分钟前 / x小时前 / x天前 / MM-DD */
function formatTime(ts) {
  const diff = Date.now() - Number(ts || 0)
  if (diff < 0) return '刚刚'
  if (diff < 60 * 1000) return '刚刚'
  if (diff < 60 * 60 * 1000) return Math.floor(diff / (60 * 1000)) + '分钟前'
  if (diff < 24 * 60 * 60 * 1000) return Math.floor(diff / (60 * 60 * 1000)) + '小时前'
  if (diff < 7 * 24 * 60 * 60 * 1000) return Math.floor(diff / (24 * 60 * 60 * 1000)) + '天前'
  const d = new Date(Number(ts))
  return pad(d.getMonth() + 1) + '-' + pad(d.getDate())
}

/** 详情页绝对时间：2026-10-30 19:34 */
function formatDateTime(ts) {
  const d = new Date(Number(ts || 0))
  return (
    d.getFullYear() +
    '-' +
    pad(d.getMonth() + 1) +
    '-' +
    pad(d.getDate()) +
    ' ' +
    pad(d.getHours()) +
    ':' +
    pad(d.getMinutes())
  )
}

/** 给列表项补齐展示字段，模板里不做计算 */
function decorateItem(item) {
  if (!item) return null
  return Object.assign({}, item, {
    priceText: formatPrice(item.price),
    originalPriceText: formatPrice(item.originalPrice),
    timeText: formatTime(item.publishTime),
    dateText: formatDateTime(item.publishTime),
    images: item.images || []
  })
}

/** 手机号 / 微信号脱敏，用于详情页展示 */
function maskContact(text) {
  const str = String(text || '')
  if (str.length <= 4) return str
  return str.slice(0, 2) + '****' + str.slice(-2)
}

module.exports = {
  formatPrice,
  formatTime,
  formatDateTime,
  decorateItem,
  maskContact
}
