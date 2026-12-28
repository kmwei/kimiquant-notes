# Python 日线持仓示例

Python 3.10+，仅使用标准库。在本目录运行 python ma-hold.py 或 python breakout-exit.py sample.csv。其余三个脚本用法相同。每个同名 CSV 是可复核的样例输出。输入按日期升序，每行包含 date,open,high,low,close,volume，日期使用 YYYY-MM-DD。收盘计算次日目标，次日开盘模拟切换仓位。无委托、费用或收益计算，仅供学习。

- [双均线连续多天金叉，如何避免重复买入](https://www.kimiquant.cn/problems/python-ma-hold?utm_source=github&utm_medium=readme&utm_campaign=daily_rules)
- [20 日突破为什么一直没有买入信号](https://www.kimiquant.cn/problems/python-breakout-exit?utm_source=github&utm_medium=readme&utm_campaign=daily_rules)
- [20 日动量在零附近来回变化，如何减少反复交易](https://www.kimiquant.cn/problems/python-momentum-buffer?utm_source=github&utm_medium=readme&utm_campaign=daily_rules)
- [放量上涨怎么计算前五日均量，为什么结果不一致](https://www.kimiquant.cn/problems/python-volume-trend?utm_source=github&utm_medium=readme&utm_campaign=daily_rules)
- [移动止损用最高价还是收盘价，怎样避免引用未来数据](https://www.kimiquant.cn/problems/python-trailing-close?utm_source=github&utm_medium=readme&utm_campaign=daily_rules)