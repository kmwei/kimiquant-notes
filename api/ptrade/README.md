# PTRADE API 速查

按接口查用途、排查重点和完整文档。接口以券商客户端版本为准。

| 接口 | 用途 |
| --- | --- |
| [initialize](initialize.md) | 初始化策略 |
| [before_trading_start](before_trading_start.md) | 处理盘前事件 |
| [handle_data](handle_data.md) | 处理策略周期事件 |
| [after_trading_end](after_trading_end.md) | 处理盘后事件 |
| [tick_data](tick_data.md) | 处理盘中行情事件 |
| [on_order_response](on_order_response.md) | 接收委托回报 |
| [on_trade_response](on_trade_response.md) | 接收成交回报 |
| [set_universe](set_universe.md) | 设置证券池 |
| [set_benchmark](set_benchmark.md) | 设置回测基准 |
| [set_commission](set_commission.md) | 设置佣金 |
| [set_fixed_slippage](set_fixed_slippage.md) | 设置固定滑点 |
| [set_slippage](set_slippage.md) | 设置滑点 |
| [set_volume_ratio](set_volume_ratio.md) | 设置成交比例 |
| [set_limit_mode](set_limit_mode.md) | 设置回测成交限制 |
| [run_daily](run_daily.md) | 设置每日任务 |
| [run_interval](run_interval.md) | 设置间隔任务 |
| [get_history](get_history.md) | 查询历史行情 |
| [get_price](get_price.md) | 按日期查询行情 |
| [get_snapshot](get_snapshot.md) | 查询行情快照 |
| [get_fundamentals](get_fundamentals.md) | 查询财务数据 |
| [get_trade_days](get_trade_days.md) | 查询交易日期范围 |
| [get_trading_day](get_trading_day.md) | 查询交易日 |
| [get_all_trades_days](get_all_trades_days.md) | 查询全部交易日 |
| [get_index_stocks](get_index_stocks.md) | 查询指数成分 |
| [get_industry_stocks](get_industry_stocks.md) | 查询行业成分 |
| [get_Ashares](get_Ashares.md) | 查询 A 股名单 |
| [get_stock_name](get_stock_name.md) | 查询证券名称 |
| [get_stock_info](get_stock_info.md) | 查询证券信息 |
| [get_stock_status](get_stock_status.md) | 查询证券状态 |
| [get_stock_exrights](get_stock_exrights.md) | 查询除权信息 |
| [get_etf_list](get_etf_list.md) | 查询 ETF 名单 |
| [get_etf_info](get_etf_info.md) | 查询 ETF 信息 |
| [get_individual_entrust](get_individual_entrust.md) | 查询逐笔委托 |
| [get_individual_transaction](get_individual_transaction.md) | 查询逐笔成交 |
| [order](order.md) | 按数量委托 |
| [order_target](order_target.md) | 按目标数量委托 |
| [order_value](order_value.md) | 按金额委托 |
| [order_target_value](order_target_value.md) | 按目标市值委托 |
| [order_market](order_market.md) | 提交市价委托 |
| [cancel_order](cancel_order.md) | 撤销委托 |
| [get_positions](get_positions.md) | 查询持仓 |
| [get_all_positions](get_all_positions.md) | 查询全部持仓 |
| [get_open_orders](get_open_orders.md) | 查询未完成委托 |
| [get_order](get_order.md) | 查询单笔委托 |
| [get_orders](get_orders.md) | 查询委托 |
| [get_trades](get_trades.md) | 查询成交 |
| [get_position](get_position.md) | 查询单个证券持仓 |
| [ipo_stocks_order](ipo_stocks_order.md) | 提交新股申购 |
| [get_trading_day_by_date](get_trading_day_by_date.md) | 按日期查询交易日 |
| [is_trade](is_trade.md) | 判断运行环境 |

[网站完整手册](https://www.kimiquant.cn/ptrade/?utm_source=github&utm_medium=referral&utm_campaign=api_ptrade) · [API 查询](https://www.kimiquant.cn/tools/api)
