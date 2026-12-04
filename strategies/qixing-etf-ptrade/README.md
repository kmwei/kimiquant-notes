# 七星 ETF 动量轮动（PTrade）

本目录开源七星 ETF 轮动 PTrade v1.7 源码，使用固定 ETF 池，根据近期动量和过滤条件选出目标 ETF。源码是 2026.11.11 发布的原始快照，未修改策略逻辑和参数。

## 策略怎么运作

1. 对固定池内 ETF 取最近 25 个交易日收盘价，并加入当前价，对价格取对数后做加权线性拟合，以年化趋势乘拟合优度得到动量分数。
2. 排除分数不在 0 到 100 之间的 ETF，再检查短期动量、最近价格跌幅、成交量和溢价等条件。净值无法获取时，源码会跳过溢价过滤。
3. 默认选分数最高的一只。没有合格目标时，尝试使用防御 ETF 511880；它停牌或临近涨跌停时不会被选用。
4. 11:00 检查持仓保护条件，14:00 卖出目标外持仓，14:01 按目标市值买入或调仓。触发条件和执行仍取决于行情、账户和委托回报。

## 使用前检查

- 在支持对应接口的 PTrade 环境中使用 Python 策略文件，先核对证券代码后缀、行情数据、权限和委托结果。不同券商版本可能存在差异。
- 源码默认使用账户总资产的 100% 计算目标仓位，并可能把固定池内未归属的现有持仓识别为本策略持仓。同账户的手工仓和其他策略可能受到影响。
- 回测中的溢价检查依赖研究目录下的净值 CSV，默认文件名为「银行轮动_etf_pool_净值_2026.csv」。本仓库不含该数据，缺失时对应过滤可能被跳过，请核对日志和回测结果。
- 参数 `stop_loss = 0.95` 没有参与下单判断。11:00 的保护规则使用上一交易日高点和当前价格，达到条件时尝试卖出。
- 策略会调用交易接口。源码经过语法检查，尚未在对应券商客户端完成实盘运行或收益验证。

## 文件

- [qixing_etf_ptrade.py](qixing_etf_ptrade.py) 为源码快照，SHA-256 是 `45369013413965820d31788013ad1dbf9741a932f73f4d2a74e2ea90bce82034`。
- [官网策略详情与历史回测截图](https://www.kimiquant.cn/notes/qixing-etf?utm_source=github&utm_medium=repository&utm_campaign=qixing_ptrade)
- [QMT 与 PTrade 策略目录](https://www.kimiquant.cn/notes/?utm_source=github&utm_medium=repository&utm_campaign=qixing_ptrade)
- [聚宽信号同步到 QMT](https://www.kimiquant.cn/tools/signal-gateway?utm_source=github&utm_medium=repository&utm_campaign=qixing_ptrade)

源码以仓库根目录的 [MIT License](../../LICENSE) 发布。仅供研究学习，不构成投资建议，历史回测结果不能代表未来表现。
