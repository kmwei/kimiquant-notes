# KimiQuant 开发笔记｜QMT 与 PTrade Python 示例

[5 套可直接运行的 Python 持仓示例](examples/daily-rules/) · [下载与逐日核对教程](https://www.kimiquant.cn/free-strategies?utm_source=github&utm_medium=readme&utm_campaign=daily_rules)

面向 QMT / PTrade 量化开发的踩坑笔记与选型索引。仓库只放原创短文和可跑示例，**不镜像官方手册**。

[全部工具与文档](https://www.kimiquant.cn/tools/?utm_source=github&utm_medium=readme&utm_campaign=notes) · [券商软件下载](https://www.kimiquant.cn/download?utm_source=github&utm_medium=readme&utm_campaign=notes) · [QMT 回测教程](https://www.kimiquant.cn/notes/qmt-backtest-data-guide) · [PTrade 回测教程](https://www.kimiquant.cn/notes/ptrade-backtest-guide)

> 查函数签名请用 [API 快速查询](https://www.kimiquant.cn/tools/api)；本仓库负责「按现象找答案」，主站负责「按函数查用法」。

## 从报错找到最小示例 / Troubleshooting

Chinese-language API notes and runnable Python examples for QMT and PTrade. Start with the [offline examples](examples/daily-rules/) to inspect daily signals without a brokerage connection.

| 现象 | 第一步 |
| --- | --- |
| No module named xtquant | [打印实际使用的解释器路径](https://www.kimiquant.cn/miniqmt-install?utm_source=github&utm_medium=readme&utm_campaign=notes) |
| get_history 返回空表或 KeyError | [把请求缩小到一个标的、一个字段](https://www.kimiquant.cn/ptrade-history-empty?utm_source=github&utm_medium=readme&utm_campaign=notes) |
| 两个版本在不同时间发出信号 | [下载 CSV 对齐行情时间和委托记录](https://www.kimiquant.cn/strategy-replay-guide?utm_source=github&utm_medium=readme&utm_campaign=notes) |
| get_full_tick 中只有部分股票有数据 | [离线复现缺键、空快照和价格为零](examples/quote_check.py) · [QMT 接口示例](api/qmt/get_full_tick.md) |
| 持仓量大于可卖数量 | [查询持仓和可用量](https://www.kimiquant.cn/qmt/get-trade-detail-data?utm_source=github&utm_medium=readme&utm_campaign=notes) |
| 撤单请求发出后又收到成交回报 | [按委托号核对成交和撤销量](https://www.kimiquant.cn/notes/cancel?utm_source=github&utm_medium=readme&utm_campaign=notes) |

## API 接口速查

- [QMT 50 个常用接口](api/qmt/README.md) · 行情、委托、回调和财务数据
- [PTrade 50 个常用接口](api/ptrade/README.md) · 历史行情、订单、持仓和定时任务

每页附用途、检查示例和完整文档链接。部分示例还会读取行情或账户数据，运行前请核对券商版本。

---

## QMT 与 PTrade 量化策略开发

**为什么目标持仓 500 股，最后却变成 700 股？** 第一笔买入 200 股还在途时，第二次检查仍可能读到原来的 300 股。若再次提交 200 股并且两笔都成交，持仓就会超过目标。

运行 [Python 委托排查示例](examples/order_check.py)，用模拟数据对比未成交、部分成交和重复提交三种情况。只需 Python 3，无需券商账户。更多排查步骤见 [PTrade 委托与成交核对教程](https://www.kimiquant.cn/problems/ptrade-order-target-duplicate?utm_source=github&utm_medium=referral&utm_campaign=order_check)。

| 想研究的问题 | 免费阅读 |
| --- | --- |
| 双向挂单只成交一边，第二天如何恢复？ | [PTrade 底仓做 T 与委托缓存](https://www.kimiquant.cn/notes/paired-t-ptrade?utm_source=github&utm_medium=referral&utm_campaign=order_check) |
| 如何把放量筛选和盘中回撤确认分开？ | [QMT 均线上拐与隔日低吸](https://www.kimiquant.cn/notes/gxp-ma-volume-overnight-qmt?utm_source=github&utm_medium=referral&utm_campaign=order_check) |

[按平台浏览量化策略库](https://www.kimiquant.cn/notes/?utm_source=github&utm_medium=referral&utm_campaign=order_check) · [查看知识星球会员权益与附件获取方式](https://www.kimiquant.cn/follow?utm_source=github&utm_medium=referral&utm_campaign=order_check)

官网免费展示策略规则和代码片段，完整源码按平台单独购买。星球会员可下载对应帖子提供的附件，加入前请核对所需版本。

## 策略代码目录与开源示例

查找 QMT 策略 GitHub 示例或了解自动交易流程？可以先阅读 [QMT自动交易教程](https://www.kimiquant.cn/qmt-auto-trading)、[QMT策略源码目录](https://www.kimiquant.cn/qmt-strategy-code)和 [QMT下单接口说明](https://www.kimiquant.cn/qmt/passorder)。仓库中的示例和网站付费策略分别标注，使用前请核对适用平台与代码范围。

开源策略源码目录：[strategies/](strategies/)。下面的网站策略名单用于浏览介绍页；仓库中可下载的示例以实际文件为准。

| 策略 | 平台 | 说明 |
| --- | --- | --- |
| [七星 ETF 动量轮动](https://www.kimiquant.cn/notes/qixing-etf) | QMT / PTrade | 固定 ETF 池、25 日动量评分与单只持仓；完整源码通过官网单独购买或知识星球会员附件获取 |
| [新股与可转债申购源码](strategies/ipo-ptrade/) | PTrade | 原始打新策略，按子市场调用申购接口；含运行条件与重复调用说明；[网站说明](https://www.kimiquant.cn/notes/ipo) |
| [国债逆回购接口示例源码](examples/reverse-repo/) | QMT / PTrade | 两个平台的接口调用示例；不是完整自动交易策略；[网站说明](https://www.kimiquant.cn/notes/reverse-repo) |

## 网站策略名单

按主题整理 50 个策略介绍页。同一策略在多个分类出现时只列一次，独立的平台版本分别保留。完整付费源码请通过网站或对应的知识星球附件获取。

[按平台筛选](https://www.kimiquant.cn/notes/?utm_source=github&utm_medium=readme&utm_campaign=catalog) · [低位三连阳四个版本对照](https://www.kimiquant.cn/notes/low3-version-guide) · [四种 ETF 轮动规则对照](https://www.kimiquant.cn/notes/etf-rotation-comparison)

### 打板与短线接力

- [连板分歧（QMT）](https://www.kimiquant.cn/notes/lianban-fenqi-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog) · 仅供回测研究
- [连板分歧（PTrade）](https://www.kimiquant.cn/notes/lianban-fenqi-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog) · 仅供回测研究，09:31 会对组合内全部可卖持仓发出清仓委托，请勿接入实盘
- [一进二低开高开弱转强（QMT）](https://www.kimiquant.cn/notes/first-to-second-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [开盘极速打板（PTrade）](https://www.kimiquant.cn/notes/open-board-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [回封打板（QMT原版）](https://www.kimiquant.cn/notes/rebreak-limit-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [低位3连阳·首板高开（QMT）](https://www.kimiquant.cn/notes/low3-sbgk?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [低位3连阳首板接力（QMT）](https://www.kimiquant.cn/notes/low3-sbgk-qmt-relay?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [低位3连阳首板接力（PTrade）](https://www.kimiquant.cn/notes/low3-sbgk-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [低位三连阳+首板高开（PTrade）](https://www.kimiquant.cn/notes/low3-firstboard-high-open-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [N型弱转强 7种模式打板（PTrade）](https://www.kimiquant.cn/notes/n-weak-to-strong?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [隔日低吸及卖出（PTrade）](https://www.kimiquant.cn/notes/ptrade-overnight-low-buy-sell?utm_source=github&utm_medium=readme&utm_campaign=catalog)

### ETF轮动

- [低波动ETF轮动与EPO权重优化（QMT）](https://www.kimiquant.cn/notes/lowvol-etf-epo-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [七星ETF动量轮动](https://www.kimiquant.cn/notes/qixing-etf?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [五福ETF轮动（五福闹新春）](https://www.kimiquant.cn/notes/wufu-etf?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [ETF周频动量轮动（QMT）](https://www.kimiquant.cn/notes/weekly-momentum-etf-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [ETF双池动量轮动](https://www.kimiquant.cn/notes/etf-dual-pool?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [三马策略（QMT）](https://www.kimiquant.cn/notes/sanma-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [三马策略（PTrade）](https://www.kimiquant.cn/notes/sanma-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)

### 小市值与选股

- [红利低波股票（PTrade）](https://www.kimiquant.cn/notes/dividend-lowvol-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [红利低波股票（QMT）](https://www.kimiquant.cn/notes/dividend-lowvol-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [PTrade每日调仓小市值与ETF回退](https://www.kimiquant.cn/notes/smallcap-etf-risk-parity-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [小市值与ETF双模块轮动（PTrade）](https://www.kimiquant.cn/notes/smallcap-etf-rotation-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [多因子选股与动态风控（QMT）](https://www.kimiquant.cn/notes/multi-factor-risk-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [均线上拐放量隔日低吸（QMT）](https://www.kimiquant.cn/notes/gxp-ma-volume-overnight-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [大小外轮动（PTrade）](https://www.kimiquant.cn/notes/style-rotation-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [中小板指数小市值轮动（PTrade）](https://www.kimiquant.cn/notes/sme-smallcap-555-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [20～50亿小市值五日调仓（PTrade）](https://www.kimiquant.cn/notes/smallcap-20-50-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [均线上穿小市值（PTrade）](https://www.kimiquant.cn/notes/ma-crossover-smallcap-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [小市值策略](https://www.kimiquant.cn/notes/smallcap?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [涨停基因小市值](https://www.kimiquant.cn/notes/limit-gene?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [低PB高ROE季度选股（PT）](https://www.kimiquant.cn/notes/pb-roe-quarterly-pt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [红利股指数增强（PTrade）](https://www.kimiquant.cn/notes/dividend-enhancement-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [牵牛线火箭选股（PTrade）](https://www.kimiquant.cn/notes/rocket-two-day-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [缠论四买双周期（PTrade）](https://www.kimiquant.cn/notes/chan-four-buy-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)

### 尾盘选股

- [14131尾盘交易选股（QMT分支01）](https://www.kimiquant.cn/notes/14131-tail-selection-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [15131尾盘交易与选股（QMT分支02）](https://www.kimiquant.cn/notes/15131-tail-branch02-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [尾盘选股文件买入](https://www.kimiquant.cn/notes/tail-file-buy?utm_source=github&utm_medium=readme&utm_campaign=catalog)

### 日内做T与网格

- [小买小卖日内回转（QMT）](https://www.kimiquant.cn/notes/intraday-turn-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [底仓双向做T与多笔委托恢复（PTrade）](https://www.kimiquant.cn/notes/paired-t-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [成交额中线策略（PTrade）](https://www.kimiquant.cn/notes/turnover-mid-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [固定价差回转](https://www.kimiquant.cn/notes/spread-reversal?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [非对称拐点网格（QMT）](https://www.kimiquant.cn/notes/asymmetric-inflection-grid-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [KDJ股池买卖（PTrade）](https://www.kimiquant.cn/notes/kdj-pool-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)

### 持仓管理与卖出

- [持仓止盈止损追踪（PTrade）](https://www.kimiquant.cn/notes/hold-exit-monitor-ptrade?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [批量卖出策略（QMT）](https://www.kimiquant.cn/notes/batch-sell-qmt?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [分时均价线卖出](https://www.kimiquant.cn/notes/vwap-minute-exit?utm_source=github&utm_medium=readme&utm_campaign=catalog)

### 交易工具与其他

- [定时撤挂单与盘口触发（QMT）](https://www.kimiquant.cn/notes/qmt-timed-orderbook?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [分时均线突破](https://www.kimiquant.cn/notes/vwap-minute-breakout?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [MACD 5分钟柱变化](https://www.kimiquant.cn/notes/macd-5m?utm_source=github&utm_medium=readme&utm_campaign=catalog)
- [准点对时高频申赎ETF](https://www.kimiquant.cn/notes/etf-timed-creation?utm_source=github&utm_medium=readme&utm_campaign=catalog)

## 免费工具

| 工具 | 平台 | 说明 |
| --- | --- | --- |
| [QMT 自动启动和登录源码](tools/qmt-auto-login/) | Windows / QMT | 启动客户端、检测登录窗口，支持开机启动和可选自动填密 |

更多策略代码与使用说明：[KimiQuant 官网](https://www.kimiquant.cn/notes/)。

## 先看这几篇

最常被问到、也最容易踩的六个点：

| 主题 | 笔记 | 主站页 |
| --- | --- | --- |
| QMT 拿不到实时行情 | [notes/qmt-no-realtime-tick.md](notes/qmt-no-realtime-tick.md) | [问题页](https://www.kimiquant.cn/problems/qmt-no-realtime-tick) |
| QMT 如何取盘口 | [notes/qmt-how-to-get-quote.md](notes/qmt-how-to-get-quote.md) | [问题页](https://www.kimiquant.cn/problems/qmt-how-to-get-quote) |
| `run_time` 回测不跑 | [notes/qmt-runtime-backtest.md](notes/qmt-runtime-backtest.md) | [问题页](https://www.kimiquant.cn/problems/qmt-runtime-backtest) |
| QMT 委托回调怎么写 | [notes/qmt-order-callback.md](notes/qmt-order-callback.md) | [问题页](https://www.kimiquant.cn/problems/qmt-order-callback) |
| 后缀 `.SS` / `.SH` 搞混 | [notes/ss-vs-sh.md](notes/ss-vs-sh.md) | [问题页](https://www.kimiquant.cn/problems/ss-vs-sh) |
| PTrade 9:30 下单失败 | [notes/ptrade-930-order-fail.md](notes/ptrade-930-order-fail.md) | [问题页](https://www.kimiquant.cn/problems/ptrade-930-order-fail) |

---

## 按现象查问题

### 行情与数据

| 现象 | 主站页 |
| --- | --- |
| 拿不到实时行情 / `get_full_tick` 返回空 | [qmt-no-realtime-tick](https://www.kimiquant.cn/problems/qmt-no-realtime-tick) |
| 不知道怎么取盘口 | [qmt-how-to-get-quote](https://www.kimiquant.cn/problems/qmt-how-to-get-quote) |
| `get_market_data_ex` 和 `get_market_data` 差在哪 | [qmt-get-market-data-ex](https://www.kimiquant.cn/problems/qmt-get-market-data-ex) |
| `get_full_tick` 在回测里不能用 | [qmt-full-tick-backtest](https://www.kimiquant.cn/problems/qmt-full-tick-backtest) |
| 后缀 `.SS` / `.SH` 用错 | [ss-vs-sh](https://www.kimiquant.cn/problems/ss-vs-sh) |
| 财务数据取到空值 / `NaN` | [notes/qmt-finance-data-null.md](notes/qmt-finance-data-null.md) |

### 下单与委托

| 现象 | 主站页 |
| --- | --- |
| `passorder` 参数不知道填什么 | [qmt-passorder-params](https://www.kimiquant.cn/problems/qmt-passorder-params) |
| 下单函数返回了但没成交 / 废单 | [notes/qmt-order-not-filled.md](notes/qmt-order-not-filled.md) · [主站](https://www.kimiquant.cn/problems/qmt-passorder-not-filled) |
| 不知道委托成没成、回调怎么写 | [qmt-order-callback](https://www.kimiquant.cn/problems/qmt-order-callback) |
| PTrade 9:30 下单失败 | [ptrade-930-order-fail](https://www.kimiquant.cn/problems/ptrade-930-order-fail) |
| 撤单撤不掉 / `cancel` 返回 `False` | [notes/qmt-cancel-not-working.md](notes/qmt-cancel-not-working.md) · [主站](https://www.kimiquant.cn/notes/cancel) |
| 撤单函数怎么用 | [ptrade-cancel-order](https://www.kimiquant.cn/problems/ptrade-cancel-order) |
| 手续费 / 滑点设置不生效 | [ptrade-set-commission-trade](https://www.kimiquant.cn/problems/ptrade-set-commission-trade) |

### 持仓与资金

| 现象 | 主站页 |
| --- | --- |
| 查不到持仓 / 数量和券商对不上 | [notes/qmt-how-to-get-position.md](notes/qmt-how-to-get-position.md) · [主站](https://www.kimiquant.cn/problems/qmt-how-to-get-position) |
| 取可用资金 | [ptrade-get-cash](https://www.kimiquant.cn/problems/ptrade-get-cash) |
| PTrade 没有 `get_trade_detail_data` | [ptrade-no-get-trade-detail-data](https://www.kimiquant.cn/problems/ptrade-no-get-trade-detail-data) |
| `get_snapshot` 大约 3 秒一帧 | [ptrade-snapshot-3s](https://www.kimiquant.cn/problems/ptrade-snapshot-3s) |
| 两套字段对不上（`m_` vs `amount`） | [position-cash](https://www.kimiquant.cn/notes/position-cash) |

### 回测与实盘

| 现象 | 主站页 |
| --- | --- |
| 回测能跑、实盘结果不一样 | [qmt-backtest-vs-live](https://www.kimiquant.cn/problems/qmt-backtest-vs-live) |
| `run_time` 回测里没有日志 | [qmt-runtime-backtest](https://www.kimiquant.cn/problems/qmt-runtime-backtest) |
| `handlebar` 和 `run_time` 该选哪个 | [qmt-handlebar-vs-runtime](https://www.kimiquant.cn/problems/qmt-handlebar-vs-runtime) |

### 排错

| 现象 | 主站页 |
| --- | --- |
| 各类报错，按现象对页 | [notes/qmt-common-errors.md](notes/qmt-common-errors.md) · [主站](https://www.kimiquant.cn/problems/qmt-common-errors) |
| 通用 AI 写出来的 QMT 代码跑不了 | [ai-qmt-code](https://www.kimiquant.cn/problems/ai-qmt-code) |

### 从聚宽 / 通达信迁移

| 现象 | 主站页 |
| --- | --- |
| 策略想继续在聚宽跑，只把单子接到本机 | [notes/jq-follow-qmt.md](notes/jq-follow-qmt.md) · [主站](https://www.kimiquant.cn/problems/jq-follow-qmt) |
| 聚宽转 QMT：生命周期、后缀、定时对不上 | [jq-to-qmt](https://www.kimiquant.cn/problems/jq-to-qmt) |
| 聚宽转 PTrade：后缀、持仓、财务对不上 | [jq-to-ptrade](https://www.kimiquant.cn/problems/jq-to-ptrade) |
| 通达信选股公式放到 QMT 里自动跑 | [tdx-to-qmt](https://www.kimiquant.cn/notes/tdx-to-qmt) |

### 选型与权限

| 问题 | 主站页 |
| --- | --- |
| QMT 和 PTrade 有什么区别 | [notes/qmt-vs-ptrade.md](notes/qmt-vs-ptrade.md) · [主站](https://www.kimiquant.cn/problems/qmt-vs-ptrade) |
| PTrade 在不同券商有什么差异 | [ptrade-broker-diff](https://www.kimiquant.cn/problems/ptrade-broker-diff) |
| 只有大 QMT，外部 Python 怎么调函数 | [qmt-local-http-bridge](https://www.kimiquant.cn/problems/qmt-local-http-bridge) |
| 大 QMT 怎么用成 miniQMT（开源 cfquant） | [notes/cfquant-miniqmt-bridge.md](notes/cfquant-miniqmt-bridge.md) · [主站](https://www.kimiquant.cn/notes/cfquant-miniqmt-bridge) |
| miniQMT 收紧，怎么验证自己还能不能用 | [notes/miniqmt-application-tightened.md](notes/miniqmt-application-tightened.md) · [主站](https://www.kimiquant.cn/problems/qmt-local-http-bridge) |
| 已有 xtquant 策略，券商只给大 QMT（机制 + 四处报错） | [notes/qmt-desktop-bridge.md](notes/qmt-desktop-bridge.md) · [主站](https://www.kimiquant.cn/desktop) |

---

## 接口对照速查

| 主题 | 主站页 |
| --- | --- |
| 历史 K 线：`get_market_data_ex` vs `get_history` | [history-bars](https://www.kimiquant.cn/notes/history-bars) |
| 定时任务对照：`run_time` / `schedule_run` / `run_daily` | [timers](https://www.kimiquant.cn/notes/timers) |
| 日志和「只跑一次」：日期戳 / `C.done` | [run-once](https://www.kimiquant.cn/notes/run-once) |
| 撤单：先查单号再撤 | [cancel](https://www.kimiquant.cn/notes/cancel) |
| 逆回购下单接口 | [reverse-repo](https://www.kimiquant.cn/notes/reverse-repo) |
| 可转债基础信息怎么取 | [convertible-bond](https://www.kimiquant.cn/notes/convertible-bond) |
| 新股申购：两套接口怎么接 | [ipo](https://www.kimiquant.cn/notes/ipo) |

---

## 自动化与盯盘

| 主题 | 主站页 |
| --- | --- |
| 让 QMT 每天自动选股买入 | [qmt-daily-select-buy](https://www.kimiquant.cn/notes/qmt-daily-select-buy) |
| 持仓和异常怎么盯（微信提醒） | [qmt-monitor-wechat](https://www.kimiquant.cn/notes/qmt-monitor-wechat) |
| 聚宽模拟盘信号接到本机 QMT | [notes/jq-signal-qmt.md](notes/jq-signal-qmt.md) · [主站](https://www.kimiquant.cn/notes/jq-signal-qmt) |
| 信号同步的延迟优化与实测 | [notes/jq-signal-latency.md](notes/jq-signal-latency.md) · [主站](https://www.kimiquant.cn/notes/jq-signal-latency) |
| 信号桥的「至多一次」：三种像丢单的取舍 | [notes/qmt-signal-at-most-once.md](notes/qmt-signal-at-most-once.md) |

---

## 策略笔记

同一策略通常有 QMT / PTrade 两版，字段和生命周期不一样，对照着看。

| 策略 | 主站页 |
| --- | --- |
| 小市值（市值排序与空仓月） | [小市值策略](https://www.kimiquant.cn/notes/smallcap) · [不同版本的选股规则](https://www.kimiquant.cn/notes/smallcap-strategy-comparison) |
| ETF 轮动 | [七星固定池](https://www.kimiquant.cn/notes/qixing-etf) · [五福动态池](https://www.kimiquant.cn/notes/wufu-etf) |
| 七星 ETF 动量轮动 | [qixing-etf](https://www.kimiquant.cn/notes/qixing-etf) |
| 五福 ETF 轮动（动态池与防御） | [wufu-etf](https://www.kimiquant.cn/notes/wufu-etf) |
| 准点对时高频申赎 ETF（毫秒窗口） | [etf-timed-creation](https://www.kimiquant.cn/notes/etf-timed-creation) |
| 涨停基因小市值（涨停密度与周调仓） | [limit-gene](https://www.kimiquant.cn/notes/limit-gene) |
| 低位 3 连阳 · 首板高开 | [low3-sbgk](https://www.kimiquant.cn/notes/low3-sbgk) |
| 固定价差回转（成交后反向挂一档） | [spread-reversal](https://www.kimiquant.cn/notes/spread-reversal) |

---

## 本机 HTTP 桥

券商只给大 QMT、没有 miniQMT / XtQuantServer 时，可以在大 QMT 里起一个**只听 `127.0.0.1`** 的本机 HTTP，让外部 Python 查行情、对持仓。

完整可跑示例见 [qmt-local-http-bridge/](qmt-local-http-bridge/)；说明与踩坑（`init` 里直接启动事件循环会卡住 `handlebar`）见[问题页](https://www.kimiquant.cn/problems/qmt-local-http-bridge)。

---

## 知乎 / 掘金改写稿

`zhihu/` 目录放可直接改写的短稿，文末保留主站链接。以主站页面为准。

| 稿 | 主题 |
| --- | --- |
| [01-ss-vs-sh](zhihu/01-ss-vs-sh.md) | 上交所尾缀 `.SS` / `.SH` 搞混 |
| [02-qmt-no-realtime-tick](zhihu/02-qmt-no-realtime-tick.md) | 拿不到实时行情 |
| [03-qmt-how-to-get-quote](zhihu/03-qmt-how-to-get-quote.md) | 怎么取盘口 |
| [04-qmt-runtime-backtest](zhihu/04-qmt-runtime-backtest.md) | `run_time` 回测不跑 |
| [05-qmt-order-callback](zhihu/05-qmt-order-callback.md) | 委托回调怎么写 |
| [06-ptrade-930-order-fail](zhihu/06-ptrade-930-order-fail.md) | PTrade 开盘下单失败 |
| [07-qmt-how-to-get-position](zhihu/07-qmt-how-to-get-position.md) | 持仓查不到 / 数量对不上 |
| [08-qmt-vs-ptrade](zhihu/08-qmt-vs-ptrade.md) | QMT 与 PTrade 的四处差别 |
| [09-qmt-common-errors](zhihu/09-qmt-common-errors.md) | 报错按现象查 |
| [10-qmt-local-http-bridge](zhihu/10-qmt-local-http-bridge.md) | 没有 miniQMT 时的三条路 |
| [11-qmt-cancel-not-working](zhihu/11-qmt-cancel-not-working.md) | `cancel` 返回 `True` 不等于撤成了 |
| [12-qmt-order-not-filled](zhihu/12-qmt-order-not-filled.md) | 先分清「没有委托」和「委托没成交」 |
| [13-qmt-finance-data-null](zhihu/13-qmt-finance-data-null.md) | 财务取到空值：字段不存在 vs 值确实为空 |
| [14-qmt-signal-at-most-once](zhihu/14-qmt-signal-at-most-once.md) | 信号桥「至多一次」的三种取舍 |
| [15-miniqmt-application-tightened](zhihu/15-miniqmt-application-tightened.md) | miniQMT 收紧：自己验证的三步 |

## License

[MIT](LICENSE) © 2026 Kimi量化

---

## 关于

- 本仓库内容以主站页面为准，笔记是精简版。
- 委托「提交成功」不等于成交；示例代码只用于本机研究与对账，不构成投资建议，也不代操盘。
- 账号、密码、令牌请留在本机，不要提交到仓库。
- 策略代写 / 开通咨询走公众号「Kimi量化」：https://www.kimiquant.cn/follow

主站：**https://www.kimiquant.cn** · 问题索引：https://www.kimiquant.cn/problems/ · API 查询：https://www.kimiquant.cn/tools/api
