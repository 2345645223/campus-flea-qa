/**
 * 零依赖并发压测脚本（JMeter 的轻量替代，用于本机快速取数）
 *
 * 用法：
 *   node mock-server/loadtest.js --c 50 --n 2000 --path "/api/items?page=1&size=10"
 *
 * 参数：
 *   --c         并发数（默认 50）
 *   --n         总请求数（默认 1000）
 *   --path      请求路径（默认 /api/items?page=1&size=10）
 *   --method    请求方法（默认 GET）
 *   --body      POST 报文（注意命令行引号转义）
 *   --body-file 从文件读取 POST 报文（推荐，避免命令行转义问题）
 *   --host      主机（默认 127.0.0.1）
 *   --port      端口（默认 3000）
 *   --json      以 JSON 输出结果
 */
const http = require('http')
const fs = require('fs')

const argv = process.argv.slice(2)

function arg(name, fallback) {
  const index = argv.indexOf('--' + name)
  return index > -1 && argv[index + 1] !== undefined ? argv[index + 1] : fallback
}

const CONCURRENCY = Number(arg('c', 50))
const TOTAL = Number(arg('n', 1000))
const HOST = arg('host', '127.0.0.1')
const PORT = Number(arg('port', 3000))
const PATH = arg('path', '/api/items?page=1&size=10')
const METHOD = arg('method', 'GET')
const BODY_FILE = arg('body-file', '')
const BODY = BODY_FILE ? fs.readFileSync(BODY_FILE, 'utf8') : arg('body', '')
const AS_JSON = argv.indexOf('--json') > -1

const agent = new http.Agent({ keepAlive: true, maxSockets: CONCURRENCY })

function once() {
  return new Promise(function (resolve) {
    const started = process.hrtime.bigint()
    const options = {
      host: HOST,
      port: PORT,
      path: PATH,
      method: METHOD,
      agent: agent,
      headers: {}
    }
    if (BODY) {
      options.headers['Content-Type'] = 'application/json'
      options.headers['Content-Length'] = Buffer.byteLength(BODY)
    }

    const req = http.request(options, function (res) {
      res.resume()
      res.on('end', function () {
        resolve({
          ms: Number(process.hrtime.bigint() - started) / 1e6,
          status: res.statusCode
        })
      })
    })

    req.on('error', function () {
      resolve({ ms: Number(process.hrtime.bigint() - started) / 1e6, status: 0 })
    })

    req.setTimeout(10000, function () {
      req.destroy()
    })

    if (BODY) req.write(BODY)
    req.end()
  })
}

function percentile(sorted, p) {
  if (!sorted.length) return 0
  const index = Math.min(sorted.length - 1, Math.ceil((p / 100) * sorted.length) - 1)
  return sorted[Math.max(0, index)]
}

async function main() {
  let issued = 0
  const results = []
  const startedAt = Date.now()

  async function worker() {
    while (true) {
      const index = issued
      issued += 1
      if (index >= TOTAL) return
      const result = await once()
      results.push(result)
    }
  }

  const workers = []
  for (let i = 0; i < CONCURRENCY; i += 1) workers.push(worker())
  await Promise.all(workers)

  const elapsed = (Date.now() - startedAt) / 1000
  const latencies = results.map(function (r) {
    return r.ms
  })
  const sorted = latencies.slice().sort(function (a, b) {
    return a - b
  })
  const sum = latencies.reduce(function (acc, value) {
    return acc + value
  }, 0)
  const errors = results.filter(function (r) {
    return r.status !== 200
  }).length

  const summary = {
    path: PATH,
    method: METHOD,
    concurrency: CONCURRENCY,
    total: TOTAL,
    elapsedSec: Number(elapsed.toFixed(2)),
    tps: Number((TOTAL / elapsed).toFixed(1)),
    avgMs: Number((sum / TOTAL).toFixed(1)),
    minMs: Number(sorted[0].toFixed(1)),
    p50Ms: Number(percentile(sorted, 50).toFixed(1)),
    p90Ms: Number(percentile(sorted, 90).toFixed(1)),
    p95Ms: Number(percentile(sorted, 95).toFixed(1)),
    p99Ms: Number(percentile(sorted, 99).toFixed(1)),
    maxMs: Number(sorted[sorted.length - 1].toFixed(1)),
    errorCount: errors,
    errorRate: Number(((errors / TOTAL) * 100).toFixed(2)) + '%'
  }

  if (AS_JSON) {
    console.log(JSON.stringify(summary, null, 2))
    return
  }

  console.log('')
  console.log('压测场景：' + METHOD + ' ' + PATH)
  console.log('并发 ' + CONCURRENCY + ' / 总请求 ' + TOTAL + ' / 耗时 ' + summary.elapsedSec + 's / TPS ' + summary.tps)
  console.log('-' .repeat(56))
  console.log('平均  ' + summary.avgMs + ' ms')
  console.log('最小  ' + summary.minMs + ' ms')
  console.log('P50   ' + summary.p50Ms + ' ms')
  console.log('P90   ' + summary.p90Ms + ' ms')
  console.log('P95   ' + summary.p95Ms + ' ms')
  console.log('P99   ' + summary.p99Ms + ' ms')
  console.log('最大  ' + summary.maxMs + ' ms')
  console.log('错误  ' + summary.errorCount + ' 个（错误率 ' + summary.errorRate + '）')
  console.log('-'.repeat(56))
}

main()
