# QMT API 速查

按接口查用途、排查重点和完整文档。接口以券商客户端版本为准。

| 接口 | 用途 |
| --- | --- |
| [passorder](passorder.md) | 综合下单 |
| [get_market_data_ex](get_market_data_ex.md) | 读取历史和实时 K 线 |
| [get_full_tick](get_full_tick.md) | 读取最新盘口快照 |
| [get_trade_detail_data](get_trade_detail_data.md) | 查询账户资金持仓及委托 |
| [download_history_data](download_history_data.md) | 下载本地历史行情 |
| [get_financial_data](get_financial_data.md) | 读取财务数据 |
| [get_raw_financial_data](get_raw_financial_data.md) | 读取原始财务数据 |
| [init](init.md) | 初始化策略 |
| [after_init](after_init.md) | 初始化完成后回调 |
| [handlebar](handlebar.md) | 处理逐 K 线事件 |
| [is_last_bar](is_last_bar.md) | 判断是否为最后一根 K 线 |
| [is_new_bar](is_new_bar.md) | 判断是否出现新 K 线 |
| [run_time](run_time.md) | 设置盘中定时任务 |
| [schedule_run](schedule_run.md) | 设置定时任务 |
| [cancel_schedule_run](cancel_schedule_run.md) | 取消定时任务 |
| [subscribe_quote](subscribe_quote.md) | 订阅单品种行情 |
| [subscribe_whole_quote](subscribe_whole_quote.md) | 订阅全推行情 |
| [unsubscribe_quote](unsubscribe_quote.md) | 取消行情订阅 |
| [cancel](cancel.md) | 撤销委托 |
| [order_callback](order_callback.md) | 接收委托状态回报 |
| [deal_callback](deal_callback.md) | 接收成交回报 |
| [position_callback](position_callback.md) | 接收持仓变化回报 |
| [orderError_callback](orderError_callback.md) | 接收委托错误 |
| [account_callback](account_callback.md) | 接收账户变化回报 |
| [get_sector_list](get_sector_list.md) | 查询板块目录 |
| [get_stock_list_in_sector](get_stock_list_in_sector.md) | 查询板块成分股 |
| [reset_sector_stock_list](reset_sector_stock_list.md) | 设置板块成分股 |
| [get_stock_name](get_stock_name.md) | 查询证券名称 |
| [get_open_date](get_open_date.md) | 查询上市日期 |
| [get_trading_dates](get_trading_dates.md) | 查询交易日 |
| [get_instrument_detail](get_instrument_detail.md) | 查询合约信息 |
| [get_st_status](get_st_status.md) | 查询 ST 状态 |
| [get_his_st_data](get_his_st_data.md) | 查询历史 ST 状态 |
| [get_etf_info](get_etf_info.md) | 查询 ETF 信息 |
| [get_etf_iopv](get_etf_iopv.md) | 查询 ETF 参考净值 |
| [get_main_contract](get_main_contract.md) | 查询期货主力合约 |
| [get_contract_multiplier](get_contract_multiplier.md) | 查询合约乘数 |
| [get_contract_expire_date](get_contract_expire_date.md) | 查询合约到期日 |
| [get_divid_factors](get_divid_factors.md) | 查询复权因子 |
| [get_weight_in_index](get_weight_in_index.md) | 查询指数权重 |
| [get_history_trade_detail_data](get_history_trade_detail_data.md) | 查询历史交易明细 |
| [get_ipo_data](get_ipo_data.md) | 查询新股新债信息 |
| [get_new_purchase_limit](get_new_purchase_limit.md) | 查询申购额度 |
| [get_value_by_order_id](get_value_by_order_id.md) | 按委托号查询信息 |
| [order_target_value](order_target_value.md) | 按目标市值交易 |
| [order_target_percent](order_target_percent.md) | 按目标比例交易 |
| [algo_passorder](algo_passorder.md) | 提交算法委托 |
| [smart_algo_passorder](smart_algo_passorder.md) | 提交智能算法委托 |
| [get_factor_value](get_factor_value.md) | 读取因子数据 |
| [get_factor_rank](get_factor_rank.md) | 查询因子排名 |

[网站完整手册](https://www.kimiquant.cn/qmt/?utm_source=github&utm_medium=referral&utm_campaign=api_qmt) · [API 查询](https://www.kimiquant.cn/tools/api)
