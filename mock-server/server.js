/**
 * 校园淘 Mock 服务（零依赖，仅用于联调与 JMeter 压测演示）
 *
 * 启动：node mock-server/server.js
 * 端口：PORT 环境变量，默认 3000
 * 延时：LATENCY_MS 环境变量，默认 30ms，模拟一次数据库查询耗时
 *
 * 接口：
 *   GET  /api/health
 *   GET  /api/items?keyword=&category=&page=&size=
 *   GET  /api/items/:id
 *   POST /api/items
 *   POST /api/login
 */
const http = require('http')
const { URL } = require('url')

const PORT = Number(process.env.PORT || 3000)
const LATENCY = Number(process.env.LATENCY_MS || 30)
const VERBOSE = process.argv.indexOf('--verbose') > -1

const CATEGORIES = [
  { key: 'book', name: '教材书籍', emoji: '📘', bg: '#e8f3ec' },
  { key: 'digital', name: '数码电子', emoji: '🖱️', bg: '#e9eff8' },
  { key: 'daily', name: '生活用品', emoji: '🧺', bg: '#eef2f7' },
  { key: 'sports', name: '运动户外', emoji: '🏀', bg: '#fbeee6' },
  { key: 'clothes', name: '服饰鞋包', emoji: '🧥', bg: '#eaeef3' }
]

const EXTRA_TITLES = [
  '考研英语真题 2015-2025',
  '宿舍折叠小桌 可床上用',
  '蓝牙音箱 低音不错',
  '羽毛球拍 一对 送球',
  '冬款棉被 1.5 米',
  '会计学原理 第八版',
  '电动牙刷 全新未拆',
  '四六级单词书 便携版',
  '瑜伽垫 加厚 10mm',
  'USB 扩展坞 七合一',
  '保温杯 500ml',
  '高数习题册 同济版',
  '小米充电宝 10000mAh',
  '宿舍收纳架 三层',
  '跑步鞋 42 码',
  '大学物理教材 上下册',
  '键盘鼠标套装',
  '遮光窗帘 宿舍用',
  '考研政治 肖四肖八',
  '哑铃 一对 5kg',
  '电热水壶 宿舍小功率',
  '牛仔裤 男 32 码',
  '英语听力耳机 考试用',
  '桌面台灯夹子款'
]

function buildItems() {
  const now = Date.now()
  const items = []
  const base = [
    ['雅思词汇真经 九成新 无笔记', 'book', 18, 59.8],
    ['罗技 M330 静音鼠标 带包装', 'digital', 35, 99],
    ['宿舍小冰箱 50L 自提', 'daily', 180, 499],
    ['考研数学复习全书 基础篇', 'book', 25, 68],
    ['斯伯丁 7 号篮球 室内外通用', 'sports', 45, 129],
    ['大学英语四级真题 2020-2025', 'book', 12, 39.8],
    ['折叠自行车 20 寸 送车锁', 'sports', 260, 680],
    ['护眼台灯 三档调光', 'daily', 25, 89],
    ['机械键盘 87 键 红轴', 'digital', 120, 299],
    ['秋冬夹克 男 L 码 藏青', 'clothes', 40, 199],
    ['英语听力耳机 调频款', 'digital', 15, 45],
    ['宿舍收纳箱 大号 两个', 'daily', 10, 29.9]
  ]

  for (let i = 0; i < 60; i += 1) {
    const category = CATEGORIES[i % CATEGORIES.length]
    let title
    let price
    let originalPrice

    if (i < base.length) {
      title = base[i][0]
      price = base[i][2]
      originalPrice = base[i][3]
    } else {
      title = EXTRA_TITLES[(i - base.length) % EXTRA_TITLES.length]
      price = 8 + ((i * 7) % 300)
      originalPrice = price * 3
    }

    items.push({
      id: String(1001 + i),
      title,
      price,
      originalPrice,
      category: i < base.length ? base[i][1] : category.key,
      condition: ['全新', '95新', '9成新', '8成新'][i % 4],
      desc: '校内面交，可小刀，详情私聊。',
      emoji: category.emoji,
      bg: category.bg,
      images: [],
      seller: { name: '同学' + ((i % 9) + 1), avatar: '🐧', college: '信息工程学院', wechat: 'wx_' + (1000 + i) },
      place: '图书馆一楼大厅',
      campus: '广州商学院',
      publishTime: now - i * 37 * 60 * 1000,
      views: 10 + i * 3,
      status: i % 17 === 0 ? 'off' : 'on',
      mine: false
    })
  }
  return items
}

const DB = { items: buildItems(), favs: [] }

function send(res, status, body) {
  const payload = JSON.stringify(body)
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(payload),
    'Cache-Control': 'no-store'
  })
  res.end(payload)
}

function delay(ms) {
  return new Promise(function (resolve) {
    setTimeout(resolve, ms)
  })
}

function readBody(req) {
  return new Promise(function (resolve, reject) {
    let raw = ''
    req.on('data', function (chunk) {
      raw += chunk
      if (raw.length > 1024 * 1024) {
        reject(new Error('body too large'))
        req.destroy()
      }
    })
    req.on('end', function () {
      try {
        resolve(raw ? JSON.parse(raw) : {})
      } catch (err) {
        reject(new Error('invalid json'))
      }
    })
    req.on('error', reject)
  })
}

function filterItems(params) {
  const keyword = String(params.get('keyword') || '').trim().toLowerCase()
  const category = params.get('category') || 'all'
  let list = DB.items.filter(function (item) {
    return item.status !== 'deleted'
  })

  if (category !== 'all') {
    list = list.filter(function (item) {
      return item.category === category
    })
  }

  if (keyword) {
    list = list.filter(function (item) {
      return item.title.toLowerCase().indexOf(keyword) > -1 || item.desc.toLowerCase().indexOf(keyword) > -1
    })
  }

  list.sort(function (a, b) {
    return b.publishTime - a.publishTime
  })
  return list
}

function validate(payload) {
  const title = String(payload.title || '').trim()
  const price = Number(payload.price)
  if (!title) return '请填写商品标题'
  if (title.length < 2) return '标题至少 2 个字'
  if (title.length > 30) return '标题最多 30 个字'
  if (!payload.category) return '请选择商品分类'
  if (payload.price === '' || payload.price === undefined || payload.price === null) return '请填写价格'
  if (isNaN(price) || price <= 0) return '价格必须大于 0'
  if (price > 9999) return '价格不能超过 9999'
  return ''
}

const server = http.createServer(async function (req, res) {
  const started = Date.now()
  const url = new URL(req.url, 'http://' + (req.headers.host || '127.0.0.1'))
  const pathname = url.pathname

  try {
    await delay(LATENCY)

    if (pathname === '/api/health') {
      return send(res, 200, { code: 0, msg: 'ok', data: { status: 'UP', ts: Date.now() } })
    }

    if (pathname === '/api/items' && req.method === 'GET') {
      const page = Number(url.searchParams.get('page') || 1)
      const size = Math.min(Number(url.searchParams.get('size') || 10), 50)
      const list = filterItems(url.searchParams)
      const start = (page - 1) * size
      return send(res, 200, {
        code: 0,
        msg: 'ok',
        data: {
          list: list.slice(start, start + size),
          total: list.length,
          page: page,
          hasMore: start + size < list.length
        }
      })
    }

    const detailMatch = pathname.match(/^\/api\/items\/(\w+)$/)
    if (detailMatch && req.method === 'GET') {
      const target = DB.items.filter(function (item) {
        return item.id === detailMatch[1] && item.status !== 'deleted'
      })[0]
      if (!target) return send(res, 404, { code: 404, msg: '商品不存在或已下架', data: null })
      target.views += 1
      return send(res, 200, { code: 0, msg: 'ok', data: target })
    }

    if (pathname === '/api/items' && req.method === 'POST') {
      const payload = await readBody(req)
      const message = validate(payload)
      if (message) return send(res, 400, { code: 400, msg: message, data: null })

      const item = {
        id: 'u' + Date.now(),
        title: String(payload.title).trim(),
        price: Number(payload.price),
        originalPrice: Number(payload.originalPrice || 0),
        category: payload.category,
        condition: payload.condition || '9成新',
        desc: payload.desc || '',
        emoji: '🛍️',
        bg: '#eef2f0',
        images: [],
        seller: { name: '陈同学', avatar: '🧑', college: '信息工程学院', wechat: 'chen_2019' },
        place: payload.place || '校内面交',
        campus: '广州商学院',
        publishTime: Date.now(),
        views: 0,
        status: 'on',
        mine: true
      }
      DB.items.unshift(item)
      return send(res, 200, { code: 0, msg: 'ok', data: item })
    }

    if (pathname === '/api/login' && req.method === 'POST') {
      return send(res, 200, {
        code: 0,
        msg: 'ok',
        data: { id: 'u' + Date.now(), name: '陈同学', avatar: '🧑', college: '信息工程学院', wechat: 'chen_2019' }
      })
    }

    return send(res, 404, { code: 404, msg: '接口不存在', data: null })
  } catch (err) {
    return send(res, 500, { code: 500, msg: err.message || '服务异常', data: null })
  } finally {
    if (VERBOSE) {
      console.log(req.method + ' ' + req.url + ' -> ' + (Date.now() - started) + 'ms')
    }
  }
})

server.keepAliveTimeout = 5000

server.listen(PORT, '127.0.0.1', function () {
  console.log('校园淘 mock 服务已启动：http://127.0.0.1:' + PORT)
  console.log('模拟数据库耗时：' + LATENCY + 'ms，数据条数：' + DB.items.length)
})
