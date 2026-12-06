# -*- coding: utf-8 -*-
"""
PTrade 独立打新策略（仅新股/可转债申购）

"""

# ========== 开关 ==========
IPO_FLAG = True           # 新股+可转债申购总开关（关闭则不打新）
STOCK_IPO_FLAG = True     # 股票新股（0~3 子市场）
BOND_IPO_FLAG = True      # 可转债（4）


def _ipo_subscribe(context):
    """新股 / 可转债申购（按子市场拆分调用）。"""
    print_info = {
        0: '上证普通',
        1: '上证科创板',
        2: '深证普通',
        3: '深证创业板',
        4: '可转债',
    }
    if STOCK_IPO_FLAG:
        for i in (0, 1, 2, 3):
            try:
                ipo_stocks_order(submarket_type=i)
                log.info('[打新] %s 申购已提交' % print_info.get(i, str(i)))
            except Exception as e:
                log.warning('[打新] submarket_type=%s 异常: %s' % (i, e))
    if BOND_IPO_FLAG:
        try:
            ipo_stocks_order(submarket_type=4)
            log.info('[打新] 可转债申购已提交')
        except Exception as e:
            log.warning('[打新] 可转债申购异常: %s' % e)


def initialize(context):
    set_limit_mode('UNLIMITED')
    try:
        set_benchmark('000300.SS')
    except Exception:
        pass
    if IPO_FLAG:
        run_daily(context, _ipo_subscribe, time='10:30')
        run_daily(context, _ipo_subscribe, time='10:31')
    log.info('[打新策略] 初始化完成 | IPO=%s 股票=%s 可转债=%s'
             % (IPO_FLAG, STOCK_IPO_FLAG, BOND_IPO_FLAG))


def handle_data(context, data):
    pass
