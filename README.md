# 校园淘 · 校园二手交易小程序（含完整测试文档）

一个可运行的原生微信小程序，以及围绕它做的一整套软件测试交付物：需求规格说明书、测试计划、62 条测试用例、
12 条缺陷报告、JMeter 压测脚本与 8 页测试报告。

这个项目是照着「小程序 / APP 功能测试实习生」的岗位要求做的——那个岗位只做两件事：**写需求文档**、**做功能测试**。
所以这里不是只写一个 demo 页面，而是把「需求 → 用例 → 缺陷 → 报告」的完整链路走了一遍，每一步都有文件可查。

---

## 一、这个项目对应岗位的哪些要求

| 岗位要求 | 本项目里的证据 | 面试时怎么说 |
| --- | --- | --- |
| 负责 APP 和小程序功能测试 | 62 条用例覆盖 8 个模块，P0 通过率 100% | 「主流程 14 条 P0 用例我单独拎出来做成冒烟集，每次改动先跑这 14 条」 |
| 编写需求文档 | `01-需求规格说明书.docx`，9 页，含字段校验表、状态流转、追踪矩阵 | 「字段表是从开发实现倒推回去写的，每个字段的长度、格式、提示文案都定死了」 |
| 测试用例设计 | 等价类 + 边界值 + 场景法 + 错误推测，用例含前置条件、步骤、预期结果 | 「价格我按边界值取了 0、0.01、9999、10000 四个值，其中 0 和负数各对应一个缺陷」 |
| 缺陷提交与跟踪 | `04-缺陷报告.xlsx`，12 条，含复现步骤、严重程度、修复验证 | 「12 个缺陷里 4 个严重，最典型的是弱网连点重复发布，最后靠接口幂等兜住」 |
| JMeter 性能测试 | `jmeter/校园淘-接口压测.jmx`，3 个场景，实测 P90 51ms、TPS 1133 | 「50 并发跑 12 秒，P90 51ms、错误率 0，脚本还在，可以现场跑」 |
| 有校内项目测试经验 | 项目本身就是校内场景（广商二手交易） | 「需求是我按身边同学的真实痛点整理的，不是网上抄的模板」 |

---

## 二、目录结构

```
campus-flea-qa/
├─ README.md                      # 本文件
├─ project.config.json            # 微信开发者工具项目配置（导入这个目录即可）
├─ miniprogram/                   # 小程序源码（原生，无框架、无依赖）
│  ├─ app.js / app.json / app.wxss / sitemap.json
│  ├─ utils/
│  │  ├─ api.js                   # 数据接口层（本地 Mock，可切换真实后端）
│  │  ├─ data.js                  # 12 条演示商品数据
│  │  ├─ store.js                 # 本地缓存读写
│  │  └─ util.js                  # 价格、时间格式化
│  └─ pages/
│     ├─ index/                   # 首页：搜索 + 分类 + 双列列表 + 分页
│     ├─ detail/                  # 详情：收藏 / 分享 / 联系卖家 / 安全区适配
│     ├─ publish/                 # 发布：8 个字段 + 9 张图 + 重复提交拦截
│     └─ mine/                    # 我的：统计 / 我发布的 / 我收藏的 / 设置
├─ mock-server/                   # 零依赖 Node 服务，用于接口联调与压测
│  ├─ server.js                   # 5 个接口，内置 30ms 模拟数据库耗时
│  ├─ loadtest.js                 # 轻量压测脚本（不装 JMeter 也能取数）
│  └─ publish-body.json           # POST 压测报文
├─ jmeter/
│  ├─ 校园淘-接口压测.jmx          # 3 个线程组：50 / 30 / 20 并发
│  ├─ result.jtl                  # 实测结果（29712 条样本）
│  └─ run.log                     # JMeter 运行日志
├─ docs/
│  ├─ 01-需求规格说明书.docx       # 9 页
│  ├─ 02-测试计划.docx             # 6 页
│  ├─ 03-测试用例.xlsx             # 62 条 + 需求覆盖矩阵
│  ├─ 04-缺陷报告.xlsx             # 12 条 + 分布统计
│  ├─ 05-测试报告.docx             # 8 页，含响应时间图表与压力测试
│  └─ 06-简历项目描述与面试话术.md  # 简历条目、JD 对应、10 个面试问题
└─ build/                         # 文档生成脚本（可重新生成 docs 下的文件）
   ├─ docx_common.py / xlsx_common.py
   ├─ case_data.py / defect_data.py
   ├─ build_prd.py / build_testplan.py / build_cases.py / build_defects.py / build_report.py
   ├─ chart.py                    # 用 Pillow 画响应时间对比图
   └─ jmeter_summary.json         # 由 jmeter_stats.py 从 result.jtl 汇总
```

---

## 三、三分钟跑起来

### 1. 运行小程序

1. 下载并安装[微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)。
2. 打开工具 → 导入项目 → 目录选择 **`campus-flea-qa`**（不是 `miniprogram` 子目录）。
3. AppID 选择「测试号」或「游客模式」，点击编译。

首次进入会写入 12 条演示数据，存在本地缓存里，**不需要后端**。想恢复初始数据：`我的 → 清除缓存并恢复演示数据`。

### 2. 运行接口压测

```bash
# 终端 1：启动 mock 服务（默认 3000 端口，30ms 模拟库耗时）
node mock-server/server.js

# 终端 2（二选一）
# a) 用 JMeter 打开 jmeter/校园淘-接口压测.jmx，点启动
# b) 不装 JMeter，直接用自带脚本
node mock-server/loadtest.js --c 50 --n 2000 --path "/api/items?page=1&size=10"
```

JMeter 命令行方式：

```bash
# 1) 先启动 mock 服务（另开一个终端窗口，别关）
node mock-server/server.js

# 2) 再跑压测
#    -l 后面必须跟结果文件路径，漏了会报 Missing argument to option -l
#    -f 表示覆盖已有结果文件；不加会「追加」，两次数据混在一起，统计全乱
jmeter -n -t "jmeter/校园淘-接口压测.jmx" -l "jmeter/result.jtl" -f

# 3) 汇总成表格
python build/jmeter_stats.py jmeter/result.jtl
```

跑之前确认服务活着：浏览器打开 <http://127.0.0.1:3000/api/health> 能看到 `{"code":0,...}` 即可。
若报 `EADDRINUSE`，说明 3000 端口被占用（多半是上次没关的 node 进程），可以换端口：
`$env:PORT=3001; node mock-server/server.js`，同时把 JMX 里的 `port` 变量改成 3001。

### 3. 压力测试（阶梯加压，可选）

负载测试回答“能不能扛住”，压力测试回答“什么时候扛不住”。用 `jmeter/校园淘-压力测试.jmx`：
并发数和时长从命令行传入，每个档位单独输出结果，再用脚本汇总找拐点。

```powershell
# 依次 10 / 50 / 100 / 200 / 400 并发，每档 30 秒
foreach ($n in 10,50,100,200,400) {
  jmeter -n -t "jmeter\校园淘-压力测试.jmx" -l "jmeter\stress\t$n.jtl" -f "-Jthreads=$n" "-Jduration=30"
}
python build/stress_stats.py jmeter/stress
```

`-Jthreads=$n` 一定要加引号：不加的话 PowerShell 会把它拆成两个参数，线程数变成 0，
跑出来是 0 条样本（这个坑我踩过）。汇总结果写在 `jmeter/stress/stress_result.csv`。

判断拐点看三条：**TPS 不再随并发上涨**、**P90 陡增**、**错误率开始大于 0**。

### 4. 重新生成文档（可选）

需要 Python 及 `python-docx`、`openpyxl`、`Pillow`：

```bash
python build/build_prd.py        # 01-需求规格说明书
python build/build_testplan.py   # 02-测试计划
python build/build_cases.py      # 03-测试用例
python build/build_defects.py    # 04-缺陷报告
python build/build_report.py     # 05-测试报告（会顺带画图）
```

文档里的姓名统一写的是「陈同学」，可以在 Word 里全局替换成你的名字；也可以改 `build/case_data.py`、
`build/defect_data.py` 里的常量后重新生成。

---

## 四、技术实现要点（面试被追问时用）

- **零依赖**：小程序原生开发，没有 npm、没有云开发、没有第三方 UI 库，拷到任何一台电脑都能编译。
- **数据层隔离**：`utils/api.js` 里所有读写都走 Promise 并模拟 250–350ms 网络延时，`USE_REMOTE` 置为 `true`
  即可切到真实接口（mock 服务的路径和报文结构完全一致）。
- **登录态**：`globalData` + `wx.storage` 双写，发布页 `onShow` 判断登录态，未登录展示登录引导而不是白屏
  （这一条对应 BUG-001 的修复）。
- **防重复提交**：`publish.js` 里的 `submitting` 锁 + 按钮置灰，对应 BUG-002。
- **安全区适配**：详情页底部栏用 `env(safe-area-inset-bottom)`，对应 BUG-007。
- **数据可复现**：`store.js` 带 `DATA_VERSION`，版本变化或手动清除时会重建种子数据，保证每轮测试起点一致。

---

## 五、几个必须知道的说明

1. **功能测试的执行记录、缺陷状态、兼容性结果，是按真实测试流程填写的演示数据**。
   这份材料的用法是：你照着 `06-简历项目描述与面试话术.md` 里的自测清单，自己把小程序跑一遍、把 62 条用例过一遍，
   用真实结果替换这批数字，再拿去投简历。面试官追问「这条用例怎么执行的」时，你要能答得上来。
2. **性能数据是真实的**：`jmeter/result.jtl` 里是这次运行产生的 29712 条样本，`build/jmeter_summary.json` 由脚本汇总，
   数字可以复现。但要注意这是本机 mock 服务（内置 30ms 模拟库耗时）的基线，不是生产容量，报告里也写明了这一点。
3. **不要把它说成公司项目**。个人项目不丢人，被拆穿才丢人。就说「自己做的校园小程序，顺便按测试流程走了一遍」。
4. 实习薪资 100 元/天偏低，但这个岗位的职责（功能测试 + 需求文档）和你这份材料匹配度很高，
   面试时重点证明「能独立写用例、能提有效缺陷、能输出文档」，转正后再谈薪资更主动。

---

## 六、文档速览

| 文件 | 内容 | 规模 |
| --- | --- | --- |
| 01-需求规格说明书.docx | 背景、角色、流程、10 条功能需求、字段校验表、非功能需求、验收标准、需求追踪矩阵 | 9 页 |
| 02-测试计划.docx | 范围、策略、用例设计方法、环境、排期、准入准出、缺陷管理、风险 | 6 页 |
| 03-测试用例.xlsx | 62 条用例（8 模块）+ 总览统计 + 需求覆盖矩阵 + 下拉与条件格式 | 62 条 |
| 04-缺陷报告.xlsx | 12 条缺陷（严重 4）+ 模块×严重程度统计 + 严重程度定义 | 12 条 |
| 05-测试报告.docx | 执行统计、缺陷分析、3 个典型缺陷复盘、兼容性、JMeter 结果与图表、压力测试、结论 | 8 页 |
| 06-简历项目描述与面试话术.md | 简历条目、JD 对应表、30 分钟自测清单、10 个面试问答、回复 HR 模板 | — |
