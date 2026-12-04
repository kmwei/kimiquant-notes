# -*- coding: utf-8 -*-
"""
七星 ETF 轮动
七星 ETF v1.7，资金占用 100%。

调度：
  - profit_protection_check_times（默认 11:00）利润保护清仓
  - 14:00 卖出不在目标池的 ETF
  - 14:01 按动量排名买入/调仓（默认持 1 只）
  - 15:01/15:02 记录与持仓汇总

回测溢价率：研究平台 CSV（默认 银行轮动_etf_pool_净值_2026.csv）
语法：Python 3.5
"""
import datetime
import math
import numpy as np
import pandas as pd
from datetime import timedelta
from enum import Enum


def initialize(context):
    set_params(context)
    set_backtest()
    set_etf_params(context)
    _dbg('[初始化] 七星ETF轮动 initialize {0}'.format(context.current_dt))
    _load_etf_nav_csv()
    setup_schedule(context)


def set_params(context):
    g.hs300 = "000300.XBHS"
    g.debug_log = False
    # 与原组合中「策略3」槽位对齐：仅启用 ETF 轮动，资金 100%
    g.portfolio_value_proportion = [0, 0, 1.0, 0]
    g.starting_cash = context.portfolio.portfolio_value
    g.stock_strategy = {}
    g.strategy_holdings = {1: [], 2: [], 3: [], 4: []}
    g.strategy_starting_cash = {1: 0, 2: 0, 3: g.starting_cash, 4: 0}
    g.strategy_value_data = {}
    g.strategy_value = {1: 0, 2: 0, 3: g.starting_cash, 4: 0}
    g.no_buy_stocks = {}


def set_etf_params(context):
    """策略3 ETF轮动 参数（七星 ETF v1.7）"""
    g.etf_pool_3 = [
        "518880.XSHG", "159980.XSHE", "159985.XSHE", "501018.XSHG", "161226.XSHE",
        "159981.XSHE", "513100.XSHG", "159509.XSHE", "513290.XSHG", "513500.XSHG",
        "159529.XSHE", "513400.XSHG", "513520.XSHG", "513030.XSHG", "513080.XSHG",
        "513310.XSHG", "513730.XSHG", "159792.XSHE", "513130.XSHG", "513050.XSHG",
        "159920.XSHE", "513690.XSHG", "510300.XSHG", "510500.XSHG", "510050.XSHG",
        "510210.XSHG", "159915.XSHE", "588080.XSHG", "512100.XSHG", "563360.XSHG",
        "563300.XSHG", "512890.XSHG", "159967.XSHE", "512040.XSHG", "159201.XSHE",
        "511380.XSHG", "511010.XSHG", "511220.XSHG",
    ]
    g.lookback_days = 25
    g.holdings_num = 1
    g.defensive_etf = "511880.XSHG"
    g.min_money = 5000
    g.stop_loss = 0.95
    g.loss = 0.97
    g.min_score_threshold = 0
    g.max_score_threshold = 100.0
    g.enable_volume_check = True
    g.volume_lookback = 5
    g.volume_threshold = 2
    g.volume_return_limit = 1
    g.use_short_momentum_filter = True
    g.short_lookback_days = 10
    g.short_momentum_threshold = 0.0
    g.enable_profit_protection = True
    g.profit_protection_lookback = 1
    g.profit_protection_threshold = 0.05
    g.profit_protection_check_times = ['11:00']
    g.enable_premium_filter = True
    g.premium_threshold = 0.20
    g.etf_nav_csv_file = '银行轮动_etf_pool_净值_2026.csv'
    g._etf_nav_by_code = None
    g.rankings_cache = {'date': None, 'data': None}
    g.m_days = g.lookback_days
    g.m_score = g.min_score_threshold
    g.rsrs_beta_cache = {}
    g.rsrs_beta_date = None
    try:
        set_universe(list(g.etf_pool_3) + [g.defensive_etf])
    except Exception:
        pass


def set_backtest():
    set_benchmark(g.hs300)
    set_limit_mode('UNLIMITED')
    set_fixed_slippage(fixedslippage=0.001)
    set_commission(commission_ratio=0.0002, min_commission=5.0, type="ETF")


def _dbg(msg):
    """过程/诊断日志；g.debug_log=False 时不输出"""
    if getattr(g, 'debug_log', False):
        print(msg)


# ptrade获取盘中行情
def get_current_data_ptrade(stock):
    current_data = {}
    if is_trade():
        # 实盘交易
        ret = get_snapshot(stock)
        current_data['high_limit'] = ret[stock]['up_px'] # 涨停价
        current_data['low_limit'] = ret[stock]['down_px'] # 跌停
        current_data['day_open'] = ret[stock]['open_px']  # 当天开盘价
        current_data['last_price'] = ret[stock]['last_px']  # 最新价
        current_data['price_source'] = 'snapshot_last_px'

    else:
        # 回测环境
        his = get_history(1, frequency='1d', field=['high_limit', 'low_limit', 'open'], security_list=[stock], fq='pre', include=True) # 获取当天涨停跌停开盘价，不算未来函数
        his2 = get_history(1, frequency='1m', field=['price'], security_list=[stock], fq='pre', include=True)
        
        # 检查数据是否为空
        if his.empty or 'high_limit' not in his.columns:
            print('⚠️ 获取{0}历史数据失败，使用默认值'.format(stock))
            current_data['high_limit'] = 0
            current_data['low_limit'] = 0
            current_data['day_open'] = 0
        else:
            current_data['high_limit'] = his['high_limit'][-1] # 涨停价
            current_data['low_limit'] = his['low_limit'][-1] # 跌停
            current_data['day_open'] = his['open'][-1]  # 当天开盘价
        
        # 检查分钟数据是否为空（无兜底：取不到则 last_price 不可用）
        if his2.empty or 'price' not in his2.columns:
            _dbg('⚠️ 获取{0}分钟数据失败，当日价不可用'.format(stock))
            current_data['last_price'] = None
            current_data['price_source'] = 'minute_unavailable'
        else:
            px = his2['price'][-1]
            try:
                px = float(px)
            except (TypeError, ValueError):
                px = 0
            if px <= 0:
                _dbg('⚠️ 获取{0}分钟数据无效，当日价不可用'.format(stock))
                current_data['last_price'] = None
                current_data['price_source'] = 'minute_unavailable'
            else:
                current_data['last_price'] = px
                current_data['price_source'] = '1m_last_bar'
        # 回测日线收盘价（仅用于日志对比，不参与动量计算）
        try:
            if not his.empty and 'close' in his.columns:
                current_data['day_close'] = float(his['close'][-1])
            else:
                his_c = get_history(1, frequency='1d', field=['close'], security_list=[stock], fq='pre', include=True)
                current_data['day_close'] = float(his_c['close'][-1]) if his_c is not None and not his_c.empty else 0
        except Exception:
            current_data['day_close'] = 0
    return current_data

class EXCHANGE(Enum):
    XSHG = 'XSHG'  # 上海证券交易所（全称）/ SS（简写）
    XSHE = 'XSHE'  # 深圳证券交易所（全称）/ SZ（简写）

    # 关键修正：将 _SUFFIX_MAP 定义为类的静态属性（用 @staticmethod 包裹）
    @staticmethod
    def _get_suffix_map():
        return {
            'SS': 'XSHG',
            'SZ': 'XSHE',
            'XSHG': 'XSHG',
            'XSHE': 'XSHE'
        }

    @classmethod
    def get_exchange(cls, prefix):
        if prefix in ['sh', '50', '51', '60', '688', '900', '751038']:
            return 'XSHG'
        elif prefix in ['sz', '00', '000', '001', '002', '200', '300',
                        '399', '159', '150', '16', '184801', '201872']:
            return 'XSHE'
        else:
            return None

    @staticmethod
    def normalize_code(symbol, pre_close=None):
        
        #归一化证券代码（修复 TypeError，支持 SS/SZ/XSHG/XSHE 后缀）
        
        if not isinstance(symbol, str):
            return symbol

        symbol = symbol.strip().upper()

        # 处理所有合法后缀（简写+全称）
        if '.' in symbol:
            code_part, suffix = symbol.rsplit('.', 1)  # 拆分代码和后缀（只拆最后一个.）
            # 关键修正：通过静态方法获取后缀映射表（确保是字典类型）
            suffix_map = EXCHANGE._get_suffix_map()
            if suffix in suffix_map:  # 现在判断的是字典的键，不会报错
                full_suffix = suffix_map[suffix]
                # 验证代码部分是否为6位数字（增强鲁棒性）
                if len(code_part) == 6 and code_part.isdigit():
                    return '{0}.{1}'.format(code_part, full_suffix)
                else:
                    print('后缀合法但代码部分无效: {0}（代码需为6位数字）'.format(symbol))
                    return symbol
            else:
                print('不支持的后缀类型: {0}（仅支持 SS/SZ/XSHG/XSHE）'.format(suffix))
                return symbol

        # 处理带前缀（SZ/SH）的情况
        if symbol.startswith('SZ') and len(symbol) == 8:
            return '{0}.XSHE'.format(symbol[2:8])
        elif symbol.startswith('SH') and len(symbol) == 8:
            return '{0}.XSHG'.format(symbol[2:8])

        # 推断交易所
        exchange = None
        if symbol.startswith(('00', '300', '399', '159', '150', '16', '184801', '201872')):
            exchange = 'XSHE'
        elif symbol.startswith(('50', '51', '60', '688', '900', '751038')):
            exchange = 'XSHG'
        elif symbol.startswith('00'):
            if pre_close is not None and pre_close > 2000:
                exchange = 'XSHG'
            else:
                exchange = 'XSHE'

        # 根据长度和前缀再次尝试
        if not exchange and len(symbol) == 6:
            prefix = symbol[:3]
            exchange = EXCHANGE.get_exchange(prefix)

        # 返回结果
        if exchange:
            return '{0}.{1}'.format(symbol, exchange)
        else:
            print('无法识别的证券代码格式: {0}'.format(symbol))
            return symbol


def norm_code(symbol):
    """统一证券代码后缀为 XSHG/XSHE"""
    if not symbol:
        return symbol
    return EXCHANGE.normalize_code(str(symbol))


def code_in_positions(stock):
    positions = get_positions()
    nc = norm_code(stock)
    for k in positions:
        if norm_code(k) == nc:
            return True
    return False


def _pos_amount(pos):
    if pos is None:
        return 0
    if isinstance(pos, dict):
        v = pos.get('amount') or pos.get('total_amount') or 0
    else:
        v = getattr(pos, 'amount', 0) or getattr(pos, 'total_amount', 0)
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def _pos_sellable(pos):
    """可卖数量（T+1 优先 enable_amount / closeable_amount）"""
    if pos is None:
        return 0
    if isinstance(pos, dict):
        v = (pos.get('enable_amount') or pos.get('closeable_amount') or
             pos.get('sellable_amount') or pos.get('amount') or 0)
    else:
        v = (getattr(pos, 'enable_amount', 0) or getattr(pos, 'closeable_amount', 0) or
             getattr(pos, 'sellable_amount', 0) or getattr(pos, 'amount', 0) or
             getattr(pos, 'total_amount', 0))
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def _order_placed(order_id):
    return order_id is not None and order_id != ''


def _remove_strategy_holding(stock):
    stock = norm_code(stock)
    for strategy_id in [1, 2, 3, 4]:
        for s in g.strategy_holdings[strategy_id][:]:
            if norm_code(s) == stock:
                g.strategy_holdings[strategy_id].remove(s)
                if stock in g.stock_strategy:
                    del g.stock_strategy[stock]
                return strategy_id
    if stock in g.stock_strategy:
        del g.stock_strategy[stock]
    return None


def _clean_strategy_holdings(strategy_id):
    """移除 strategy_holdings 中已无实际持仓的代码（PTrade 卖出后键可能仍在但数量为0）"""
    cleaned = []
    for s in g.strategy_holdings[strategy_id]:
        nc = norm_code(s)
        pos, _ = get_position_by_code(nc)
        if pos is not None and _pos_amount(pos) > 0:
            cleaned.append(nc)
        elif nc in g.stock_strategy and g.stock_strategy[nc] == strategy_id:
            del g.stock_strategy[nc]
    g.strategy_holdings[strategy_id] = cleaned


def get_position_by_code(stock):
    positions = get_positions()
    nc = norm_code(stock)
    if nc in positions:
        return positions[nc], nc
    for k, v in positions.items():
        if norm_code(k) == nc:
            return v, nc
    return None, nc


def _xsz_active_positions():
    """过滤可卖数量>0 的持仓（PTrade 当日卖出后 amount 可能仍为 0 但键仍在）"""
    positions = get_positions()
    if not positions:
        return {}
    active = {}
    if isinstance(positions, dict):
        items = positions.items()
    else:
        items = []
        for pos in positions:
            code = getattr(pos, 'sid', None) or getattr(pos, 'stock_code', None)
            if code:
                items.append((code, pos))
    for stock, pos in items:
        amount = 0
        if isinstance(pos, dict):
            amount = pos.get('amount') or pos.get('total_amount') or pos.get('closeable_amount') or 0
        else:
            amount = getattr(pos, 'amount', 0) or getattr(pos, 'total_amount', 0) or getattr(pos, 'closeable_amount', 0)
        try:
            amount = int(amount)
        except (TypeError, ValueError):
            amount = 0
        if amount > 0:
            active[norm_code(stock)] = pos
    return active



def sync_strategy_mapping(context):
    """统一代码后缀；把池内 ETF 持仓认领到策略3"""
    new_map = {}
    for k, v in g.stock_strategy.items():
        new_map[norm_code(k)] = v
    g.stock_strategy = new_map

    for sid in g.strategy_holdings:
        seen = set()
        normalized = []
        for s in g.strategy_holdings[sid]:
            nc = norm_code(s)
            if nc not in seen:
                normalized.append(nc)
                seen.add(nc)
        g.strategy_holdings[sid] = normalized

    for sid in [1, 2, 3, 4]:
        for s in g.strategy_holdings[sid]:
            if s not in g.stock_strategy:
                g.stock_strategy[s] = sid

    active = _xsz_active_positions()
    if not active:
        return
    etf_set = set(norm_code(e) for e in g.etf_pool_3)
    etf_set.add(norm_code(g.defensive_etf))
    for nc in active:
        if nc in g.stock_strategy:
            continue
        if nc in etf_set:
            g.stock_strategy[nc] = 3
            if nc not in g.strategy_holdings[3]:
                g.strategy_holdings[3].append(nc)


def _portfolio_total_value(context):
    return getattr(context.portfolio, 'portfolio_value', getattr(context.portfolio, 'total_value', 0))


def _get_etf_nav_csv_path():
    """研究平台 ETF 净值 CSV 路径（与连板自定义股池等策略约定一致）"""
    fname = getattr(g, 'etf_nav_csv_file', '银行轮动_etf_pool_净值_2026.csv')
    try:
        rp = get_research_path()
        if rp and not rp.endswith('/'):
            rp += '/'
        return rp + fname
    except Exception:
        return fname


def _load_etf_nav_csv():
    """从研究平台 CSV 加载 ETF 单位净值：date, etf_code, fund_code, nav"""
    g._etf_nav_by_code = {}
    path = _get_etf_nav_csv_path()
    try:
        df = pd.read_csv(path, encoding='utf-8-sig')
    except Exception as e:
        print('[ETF净值CSV] 加载失败: {0} ({1})'.format(path, e))
        return
    need = ['date', 'etf_code', 'nav']
    for col in need:
        if col not in df.columns:
            print('[ETF净值CSV] 缺少列 {0}: {1}'.format(col, path))
            return
    count = 0
    for _, row in df.iterrows():
        etf = norm_code(str(row['etf_code']))
        if not etf:
            continue
        date_str = str(row['date'])[:10]
        try:
            nav = float(row['nav'])
        except (TypeError, ValueError):
            continue
        if nav <= 0:
            continue
        g._etf_nav_by_code.setdefault(etf, {})[date_str] = nav
        count += 1
    _dbg('[ETF净值CSV] 已加载 {0} 条, {1} 只: {2}'.format(
        count, len(g._etf_nav_by_code), path))


def _lookup_etf_nav_from_csv(etf, trade_date, max_back_days=5):
    """按交易日查 CSV 净值，缺失时向前最多回溯 max_back_days 个自然日"""
    nav_map = getattr(g, '_etf_nav_by_code', None)
    if not nav_map:
        return None
    etf = norm_code(etf)
    bucket = nav_map.get(etf)
    if not bucket:
        fund = etf.split('.')[0] if etf else ''
        for k, v in nav_map.items():
            if k.split('.')[0] == fund:
                bucket = v
                break
    if not bucket:
        return None
    if isinstance(trade_date, datetime.datetime):
        trade_date = trade_date.date()
    elif isinstance(trade_date, str):
        trade_date = datetime.datetime.strptime(trade_date[:10], '%Y-%m-%d').date()
    for i in range(max_back_days + 1):
        ds = (trade_date - timedelta(days=i)).strftime('%Y-%m-%d')
        if ds in bucket:
            return bucket[ds]
    return None


def ptrade_snapshot_iopv(etf):
    try:
        if not is_trade():
            return None
        snap = get_snapshot(etf)
        if not snap or etf not in snap:
            return None
        row = snap[etf]
        if isinstance(row, dict) and row.get('iopv') is not None:
            v = float(row['iopv'])
            if v > 0:
                return v
    except Exception:
        pass
    return None


def ptrade_get_etf_nav_pre(etf):
    """T-1 单位净值（仅实盘 get_etf_info；回测不调用）"""
    if not is_trade():
        return None
    try:
        info = get_etf_info(norm_code(etf))
        if info:
            key = norm_code(etf)
            if key not in info:
                for k in info:
                    if norm_code(k) == key:
                        key = k
                        break
            if key in info and isinstance(info[key], dict):
                v = info[key].get('nav_pre')
                if v is not None and float(v) > 0:
                    return float(v)
    except Exception:
        pass
    return None


def _get_prev_trade_date(context):
    try:
        end_str = context.current_dt.strftime('%Y-%m-%d %H:%M')
        tds = get_trade_days(start_date='2000-01-01', end_date=end_str)
        if tds and len(tds) >= 2:
            d = tds[-2]
            if isinstance(d, datetime.datetime):
                return d.date()
            if isinstance(d, str):
                return datetime.datetime.strptime(d[:10], '%Y-%m-%d').date()
            return d
    except Exception:
        pass
    pd = context.previous_date
    if isinstance(pd, datetime.datetime):
        return pd.date()
    return pd


def _get_close_on_trade_date(etf, trade_date):
    etf = norm_code(etf)
    try:
        h = get_history(60, '1d', ['close'], etf, fq='pre', include=False)
        if h is None or h.empty:
            return None
        td = trade_date
        if isinstance(td, datetime.datetime):
            td = td.date()
        for i in range(len(h) - 1, -1, -1):
            idx = h.index[i]
            idate = idx.date() if hasattr(idx, 'date') else datetime.datetime.strptime(str(idx)[:10], '%Y-%m-%d').date()
            if idate == td:
                return float(h['close'].iloc[i])
        return float(h['close'].iloc[-1])
    except Exception:
        return None


def _lookup_fund_net_value_172(etf, end_date, max_back_days=5):
    """查找单位净值；回测/CSV 优先，实盘再试 IOPV / get_etf_info"""
    etf = norm_code(etf)
    if not is_trade():
        nav = _lookup_etf_nav_from_csv(etf, end_date, max_back_days)
        if nav and nav > 0:
            return nav
        return None
    nav = ptrade_snapshot_iopv(etf)
    if nav and nav > 0:
        return nav
    nav = ptrade_get_etf_nav_pre(etf)
    if nav and nav > 0:
        return nav
    nav = _lookup_etf_nav_from_csv(etf, end_date, max_back_days)
    if nav and nav > 0:
        return nav
    return None


def get_premium_rate_172(etf, context, check_date=None):
    """
    对齐聚宽 get_premium_rate_172：用 check_date（默认 T-1）收盘价 vs 单位净值。
    返回 (premium_rate, price, net_value)，无净值时 (None, None, None) 表示跳过过滤。
    回测读研究平台净值 CSV；实盘优先 IOPV / get_etf_info。
    """
    if not g.enable_premium_filter:
        return None, None, None
    etf = norm_code(etf)
    try:
        if check_date is None:
            check_date = _get_prev_trade_date(context)
        if isinstance(check_date, datetime.datetime):
            check_date = check_date.date()

        price = _get_close_on_trade_date(etf, check_date)
        if price is None or price <= 0:
            return None, None, None

        net_value = _lookup_fund_net_value_172(etf, check_date)
        if net_value is None or net_value <= 0:
            return None, None, None

        premium_rate = (price - net_value) / net_value
        return premium_rate, price, net_value
    except Exception:
        return None, None, None


def get_annualized_returns_172(price_series, lookback_days):
    recent = price_series[-(lookback_days + 1):]
    y = np.log(recent)
    x = np.arange(len(y))
    weights = np.linspace(1, 2, len(y))
    slope, _ = np.polyfit(x, y, 1, w=weights)
    return math.exp(slope * 250) - 1


def _sum_today_minute_volume(context, df_vol):
    """从 1 分钟线累加「当日 9:30~当前」成交量（对齐聚宽 get_price start_date=today）"""
    if df_vol is None or df_vol.empty:
        return 0
    vol_col = 'volume'
    if vol_col not in df_vol.columns:
        return 0
    today = context.current_dt.date()
    total = 0
    try:
        for i in range(len(df_vol)):
            idx = df_vol.index[i]
            if hasattr(idx, 'date'):
                idate = idx.date()
            else:
                idate = datetime.datetime.strptime(str(idx)[:10], '%Y-%m-%d').date()
            if idate != today:
                continue
            v = df_vol[vol_col].iloc[i]
            try:
                if v is None or (isinstance(v, float) and np.isnan(v)):
                    continue
                total += float(v)
            except (TypeError, ValueError):
                continue
        return total
    except Exception:
        try:
            return float(df_vol[vol_col].sum())
        except Exception:
            return 0


def get_volume_ratio_172(context, security, lookback=None, threshold=None):
    """
    对齐聚宽：当日累计量(1m)/近N日均量，ratio > volume_threshold 时返回 ratio。
    PTrade 回测无 get_price(today~now)，用 get_history(1m, include=True) 再筛当日 bar。
    聚宽不做 240/elapsed 盘中折算；14:00 也是 raw 累计量/均量。
    """
    lookback = lookback or g.volume_lookback
    threshold = threshold or g.volume_threshold
    try:
        hist = get_history(lookback, '1d', field=['volume'], security_list=security, fq='pre', include=False)
        if hist is None or hist.empty or len(hist) < lookback:
            return None
        avg_vol = hist['volume'].mean()
        if avg_vol <= 0:
            return None
        try:
            df_vol = get_history(240, '1m', field=['volume'], security_list=security, fq='pre', include=True)
        except TypeError:
            df_vol = get_history(240, '1m', ['volume'], security, fq='pre', include=True)
        if df_vol is None or df_vol.empty:
            return None
        current_vol = _sum_today_minute_volume(context, df_vol)
        if current_vol <= 0:
            return None
        ratio = current_vol / avg_vol
        if ratio > threshold:
            return ratio
        return None
    except Exception:
        return None


def check_profit_protection_172(security, context, lookback=None, threshold=None):
    if not g.enable_profit_protection:
        return False
    lookback = lookback or g.profit_protection_lookback
    threshold = threshold or g.profit_protection_threshold
    try:
        hist = get_history(lookback, '1d', field=['high'], security_list=security, fq='pre', include=False)
        if hist is None or hist.empty or len(hist) < lookback:
            return False
        max_high = hist['high'].max()
        price = get_current_data_ptrade(security)['last_price']
        return price <= max_high * (1 - threshold)
    except Exception:
        return False


def profit_protection_check_172(context, data=None):
    if not g.enable_profit_protection:
        return
    for sec in g.strategy_holdings[3][:]:
        pos, _ = get_position_by_code(sec)
        if pos is None:
            continue
        amount = getattr(pos, 'amount', getattr(pos, 'total_amount', 0))
        if amount > 0 and check_profit_protection_172(sec, context):
            smart_order_target_value_172(sec, 0, context)


def calculate_momentum_metrics_172(context, etf):
    try:
        lookback = max(g.lookback_days, g.short_lookback_days) + 20
        prices_df = get_history(lookback, '1d', field=['close', 'high'], security_list=etf, fq='pre', include=False)
        if prices_df is None or prices_df.empty or len(prices_df) < g.lookback_days:
            return None
        prev_close = float(prices_df['close'].iloc[-1])
        prev_date = prices_df.index[-1]
        if hasattr(prev_date, 'date'):
            prev_date = prev_date.date()
        else:
            prev_date = str(prev_date)[:10]
        cd = get_current_data_ptrade(etf)
        current_price = cd.get('last_price')
        price_source = cd.get('price_source', 'unknown')
        if current_price is None or current_price <= 0 or price_source == 'minute_unavailable':
            print('[ETF动量] 剔除 {0}: 分钟线不可用'.format(format_stock_code(etf)))
            return None
        day_close = cd.get('day_close')
        price_series = np.append(prices_df['close'].values, current_price)
        if check_profit_protection_172(etf, context):
            return None
        if g.enable_premium_filter:
            premium, _, _ = get_premium_rate_172(etf, context)
            if premium is not None and premium > g.premium_threshold:
                return None
        if g.enable_volume_check:
            vol_ratio = get_volume_ratio_172(context, etf)
            if vol_ratio is not None:
                ann = get_annualized_returns_172(price_series, g.lookback_days)
                if ann > g.volume_return_limit:
                    return None
        if len(price_series) >= g.short_lookback_days + 1:
            short_ret = price_series[-1] / price_series[-(g.short_lookback_days + 1)] - 1
            short_ann = (1 + short_ret) ** (250.0 / g.short_lookback_days) - 1
        else:
            short_ann = 0
        if g.use_short_momentum_filter and short_ann < g.short_momentum_threshold:
            return None
        recent_y = np.log(price_series[-(g.lookback_days + 1):])
        x = np.arange(len(recent_y))
        weights = np.linspace(1, 2, len(recent_y))
        slope, intercept = np.polyfit(x, recent_y, 1, w=weights)
        ann_ret = math.exp(slope * 250) - 1
        ss_res = np.sum(weights * (recent_y - (slope * x + intercept)) ** 2)
        ss_tot = np.sum(weights * (recent_y - np.mean(recent_y)) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot != 0 else 0
        score = ann_ret * r2
        if len(price_series) >= 4:
            day1 = price_series[-1] / price_series[-2]
            day2 = price_series[-2] / price_series[-3]
            day3 = price_series[-3] / price_series[-4]
            if min(day1, day2, day3) < g.loss:
                return None
        return {
            'etf': etf,
            'score': score,
            'annualized_returns': ann_ret,
            'r_squared': r2,
            'current_price': current_price,
            'short_annualized': short_ann,
            'prev_close': prev_close,
            'prev_date': prev_date,
            'price_source': price_source,
            'day_close': day_close,
        }
    except Exception:
        return None


def get_ranked_etfs_172(context):
    etf_metrics = []
    for etf in g.etf_pool_3:
        try:
            halt = get_stock_status([etf], 'HALT')
            if halt.get(etf):
                continue
        except Exception:
            pass
        metrics = calculate_momentum_metrics_172(context, etf)
        if metrics and g.min_score_threshold < metrics['score'] < g.max_score_threshold:
            etf_metrics.append(metrics)
    etf_metrics.sort(key=lambda x: x['score'], reverse=True)
    return etf_metrics


def get_cached_rankings(context):
    today = context.current_dt.date()
    fresh = g.rankings_cache.get('date') != today
    if fresh:
        ranked = get_ranked_etfs_172(context)
        g.rankings_cache = {'date': today, 'data': ranked, 'computed_at': context.current_dt}
    return g.rankings_cache['data']


def _format_etf_price_detail(m):
    """格式化单只 ETF 动量计算使用的价格"""
    parts = []
    if m.get('prev_close') is not None:
        parts.append('T-1close={0:.3f}({1})'.format(m['prev_close'], m.get('prev_date', '')))
    parts.append('当日价={0:.3f}({1})'.format(
        m.get('current_price', 0), m.get('price_source', '?')))
    dc = m.get('day_close')
    if dc is not None and dc > 0:
        parts.append('日线close={0:.3f}'.format(dc))
    return ' | '.join(parts)


def _log_etf_momentum_trade(context, ranked, target_etfs=None, fresh=False):
    """
    14:00 调仓动量排名及价格明细（始终输出，便于与聚宽对比）。
    收盘 make_record 重算排名仅作参考，不参与 14:01 买卖。
    """
    cache_at = g.rankings_cache.get('computed_at', context.current_dt)
    if fresh:
        print('[ETF动量] ===== 14:00调仓计算 {0} ====='.format(context.current_dt))
    else:
        print('[ETF动量] ===== 14:00调仓(缓存@{0}) {1} ====='.format(cache_at, context.current_dt))
    print('[ETF动量] 序列: 前{0}日close(fq=pre,include=False) + 当日last_price'.format(g.lookback_days))
    if not ranked:
        print('[ETF动量] 排名为空')
    else:
        for i, m in enumerate(ranked[:5]):
            print('[ETF动量] 排名{0}: {1} 得分={2:.4f} | {3}'.format(
                i + 1, m['etf'], m['score'], _format_etf_price_detail(m)))
    if target_etfs is not None:
        print('[ETF动量] 调仓目标: {0} | 当前持仓: {1}'.format(
            target_etfs, g.strategy_holdings[3]))


def _debug_etf_momentum_detail(context, etf):
    """逐步打印单只 ETF 动量/过滤原因，便于与聚宽 14:00 对比"""
    etf = norm_code(etf)
    out = []
    try:
        lookback = max(g.lookback_days, g.short_lookback_days) + 20
        prices_df = get_history(lookback, '1d', field=['close', 'high'], security_list=etf, fq='pre', include=False)
        if prices_df is None or prices_df.empty or len(prices_df) < g.lookback_days:
            out.append('  -> 剔除: 日线不足')
            return out
        cd = get_current_data_ptrade(etf)
        last_px = cd.get('last_price')
        if last_px is None or last_px <= 0 or cd.get('price_source') == 'minute_unavailable':
            out.append('  -> 剔除: 分钟线不可用')
            return out
        out.append('  last_price={0:.3f}({1})'.format(last_px, cd.get('price_source', '?')))
        price_series = np.append(prices_df['close'].values, last_px)
        if check_profit_protection_172(etf, context):
            out.append('  -> 剔除: 利润保护')
            return out
        premium, _, nav = get_premium_rate_172(etf, context)
        if g.enable_premium_filter and premium is not None and premium > g.premium_threshold:
            out.append('  -> 剔除: 溢价率 {0:.2%} > {1:.0%}'.format(
                premium, g.premium_threshold))
            return out
        if premium is not None:
            out.append('  溢价率={0:.2%} T-1净值={1}'.format(premium, nav))
        vol_ratio = get_volume_ratio_172(context, etf)
        ann = get_annualized_returns_172(price_series, g.lookback_days)
        if vol_ratio is not None:
            out.append('  量比={0:.2f}(阈>{1}) ann={2:.2f}(阈>{3})'.format(
                vol_ratio, g.volume_threshold, ann, g.volume_return_limit))
            if g.enable_volume_check and ann > g.volume_return_limit:
                out.append('  -> 剔除: 放量且动量>{0}'.format(g.volume_return_limit))
                return out
        else:
            out.append('  量比=未触发(<= {0}) ann={1:.2f}'.format(g.volume_threshold, ann))
        if len(price_series) >= g.short_lookback_days + 1:
            short_ret = price_series[-1] / price_series[-(g.short_lookback_days + 1)] - 1
            short_ann = (1 + short_ret) ** (250.0 / g.short_lookback_days) - 1
        else:
            short_ann = 0
        if g.use_short_momentum_filter and short_ann < g.short_momentum_threshold:
            out.append('  -> 剔除: 短动量 {0:.4f}'.format(short_ann))
            return out
        recent_y = np.log(price_series[-(g.lookback_days + 1):])
        x = np.arange(len(recent_y))
        weights = np.linspace(1, 2, len(recent_y))
        slope, intercept = np.polyfit(x, recent_y, 1, w=weights)
        ann_ret = math.exp(slope * 250) - 1
        ss_res = np.sum(weights * (recent_y - (slope * x + intercept)) ** 2)
        ss_tot = np.sum(weights * (recent_y - np.mean(recent_y)) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot != 0 else 0
        score = ann_ret * r2
        if len(price_series) >= 4:
            day1 = price_series[-1] / price_series[-2]
            day2 = price_series[-2] / price_series[-3]
            day3 = price_series[-3] / price_series[-4]
            if min(day1, day2, day3) < g.loss:
                out.append('  -> 剔除: 近3日跌幅 day_ratios={0:.3f},{1:.3f},{2:.3f}'.format(
                    day1, day2, day3))
                return out
        out.append('  score={0:.4f} ann={1:.4f} r2={2:.4f} short_ann={3:.4f}'.format(
            score, ann_ret, r2, short_ann))
        if not (g.min_score_threshold < score < g.max_score_threshold):
            out.append('  -> 剔除: 得分不在 ({0},{1})'.format(
                g.min_score_threshold, g.max_score_threshold))
    except Exception as e:
        out.append('  -> 异常: {0}'.format(e))
    return out


def _log_etf_rank_debug(context, ranked, phase, target_etfs=None):
    if not getattr(g, 'debug_log', False):
        return
    print('[ETF诊断] ===== {0} {1} ====='.format(phase, context.current_dt))
    if not ranked:
        print('[ETF诊断] 排名为空')
    else:
        for i, m in enumerate(ranked[:5]):
            print('[ETF诊断] Top{0}: {1} score={2:.4f} px={3}'.format(
                i + 1, m['etf'], m['score'], m.get('current_price', '')))
    watch = set()
    for s in g.strategy_holdings[3]:
        watch.add(norm_code(s))
    for m in ranked[:3]:
        watch.add(norm_code(m['etf']))
    for etf in sorted(watch):
        print('[ETF诊断] --- {0} ---'.format(etf))
        for ln in _debug_etf_momentum_detail(context, etf):
            print(ln)
    if target_etfs is not None:
        print('[ETF诊断] 14:00目标: {0} | 当前strategy3持仓: {1}'.format(
            target_etfs, g.strategy_holdings[3]))


def check_defensive_etf_available_172(context):
    etf = g.defensive_etf
    try:
        halt = get_stock_status([etf], 'HALT')
        if halt.get(etf):
            return False
    except Exception:
        pass
    cd = get_current_data_ptrade(etf)
    if cd['last_price'] >= cd['high_limit'] * 0.99:
        return False
    if cd['last_price'] <= cd['low_limit'] * 1.01:
        return False
    return True


def smart_order_target_value_172(security, target_value, context):
    security = norm_code(security)
    cd = get_current_data_ptrade(security)
    price = cd.get('last_price', 0)
    if price <= 0:
        return False
    try:
        halt = get_stock_status([security], 'HALT')
        if halt.get(security):
            return False
    except Exception:
        pass

    target_amount = int(target_value / price)
    target_amount = (target_amount // 100) * 100
    if target_amount <= 0 and target_value > 0:
        target_amount = 100

    positions = get_positions()
    cur_amount = 0
    pos, _ = get_position_by_code(security)
    if pos is not None:
        cur_amount = int(getattr(pos, 'amount', getattr(pos, 'total_amount', 0)))
    diff = target_amount - cur_amount

    if diff > 0 and price >= cd['high_limit'] * 0.99:
        return False
    if diff < 0 and price <= cd['low_limit'] * 1.01:
        return False
    if 0 < abs(diff) * price < g.min_money and target_value > 0:
        return False

    if diff == 0:
        return True

    if target_value == 0 and diff < 0:
        sellable = _pos_sellable(pos)
        if sellable <= 0:
            if _pos_amount(pos) <= 0:
                _remove_strategy_holding(security)
            return False

    try:
        if target_value == 0:
            pos, _ = get_position_by_code(security)
            if pos is not None:
                cost_basis = getattr(pos, 'cost_basis', 0)
                amount = _pos_amount(pos)
                price = cd.get('last_price', 0)
                if amount > 0 and cost_basis > 0 and price > 0:
                    try:
                        g.strategy_value[3] += (price - cost_basis) * amount
                    except (TypeError, ValueError):
                        pass
            order_id = order_target_value(security, 0)
            if not _order_placed(order_id):
                return False
            _remove_strategy_holding(security)
            return True
        order_id = order_target_value(security, target_value)
        if not _order_placed(order_id):
            return False
        if security not in g.strategy_holdings[3]:
            g.strategy_holdings[3].append(security)
        g.stock_strategy[security] = 3
        return True
    except Exception as e:
        print('ETF目标下单失败 {0}: {1}'.format(security, e))
        return False


def strategy_3_sell(context, data=None):
    _dbg('[定时] strategy_3_sell 开始 {0}'.format(context.current_dt))
    sync_strategy_mapping(context)
    today = context.current_dt.date()
    fresh = g.rankings_cache.get('date') != today
    ranked = get_cached_rankings(context)
    target_etfs = []
    for m in ranked[:g.holdings_num]:
        if m['score'] >= g.min_score_threshold:
            target_etfs.append(norm_code(m['etf']))
    if not target_etfs and check_defensive_etf_available_172(context):
        target_etfs = [norm_code(g.defensive_etf)]
    target_set = set(target_etfs)
    g.target_etfs_list = list(target_etfs)
    _log_etf_momentum_trade(context, ranked, target_etfs, fresh=fresh)
    _log_etf_rank_debug(context, ranked, 'strategy_3_sell', target_etfs)

    for s in g.strategy_holdings[3][:]:
        pos, nc = get_position_by_code(s)
        if pos is None:
            continue
        if nc not in target_set:
            print('ETF轮动卖出: {0}'.format(format_stock_code(s)))
            smart_order_target_value_172(s, 0, context)


def _xsz_clean_etf_holdings():
    """移除 strategy_holdings[3] 中已无实际持仓的代码，避免 pending_sell 误挡买入"""
    _clean_strategy_holdings(3)


def strategy_3_buy(context, data=None):
    _dbg('[定时] strategy_3_buy 开始 {0}'.format(context.current_dt))
    sync_strategy_mapping(context)
    _xsz_clean_etf_holdings()
    # 对齐聚宽：与 sell 共用当日 rankings_cache（14:00 已算好）
    ranked = get_cached_rankings(context)
    target_etfs = []
    for m in ranked:
        if len(target_etfs) >= g.holdings_num:
            break
        target_etfs.append(norm_code(m['etf']))
    if not target_etfs and check_defensive_etf_available_172(context):
        target_etfs = [norm_code(g.defensive_etf)]
    if not target_etfs:
        _dbg('[ETF] 买入跳过: 动量排名为空且无可用防御ETF')
        return

    target_set = set(target_etfs)
    pending_sell = [s for s in g.strategy_holdings[3] if norm_code(s) not in target_set]
    if pending_sell:
        _dbg('[ETF] 买入跳过: 仍有待卖 {0}，目标 {1}'.format(
            pending_sell, target_etfs))
        return

    total_val = _portfolio_total_value(context) * g.portfolio_value_proportion[2]
    val_per = total_val / len(target_etfs)
    for etf in target_etfs:
        etf = norm_code(etf)
        current_val = 0
        pos, _ = get_position_by_code(etf)
        if pos is not None:
            amt = getattr(pos, 'amount', getattr(pos, 'total_amount', 0))
            px = getattr(pos, 'last_sale_price', get_current_data_ptrade(etf)['last_price'])
            current_val = amt * px
        if abs(current_val - val_per) > val_per * 0.05 or current_val == 0:
            print('ETF轮动买入/调仓: {0} 目标市值 {1:.2f}'.format(format_stock_code(etf), val_per))
            smart_order_target_value_172(etf, val_per, context)



def format_stock_code(stock_code):
    if isinstance(stock_code, str):
        nc = norm_code(stock_code) if '.' in stock_code else stock_code
        code_part = nc.split('.')[0] if '.' in nc else nc
        try:
            names = get_stock_name([nc]) or {}
            nm = names.get(nc) or names.get(stock_code) or ''
            if nm:
                return '{0} {1}'.format(code_part, nm)
        except Exception:
            pass
        return '{0}'.format(code_part)
    return str(stock_code)


def before_trading_start(context, data):
    _dbg('[盘前] before_trading_start {0}'.format(context.current_dt))


def setup_schedule(context):
    print('[INIT] 七星ETF轮动定时任务')
    for check_time in g.profit_protection_check_times:
        run_daily(context, profit_protection_check_172, check_time)
    run_daily(context, strategy_3_sell, '14:00')
    run_daily(context, strategy_3_buy, '14:01')
    run_daily(context, make_record, '15:01')
    run_daily(context, print_summary, '15:02')
    print('[INIT] 定时任务设置完成')


def after_code_changed(context):
    for check_time in g.profit_protection_check_times:
        run_daily(context, profit_protection_check_172, check_time)
    run_daily(context, strategy_3_sell, '14:00')
    run_daily(context, strategy_3_buy, '14:01')
    run_daily(context, make_record, '15:01')
    run_daily(context, print_summary, '15:02')


def make_record(context):
    _dbg('[定时] make_record {0}'.format(context.current_dt))
    sync_strategy_mapping(context)
    positions = _xsz_active_positions()
    if positions:
        g.strategy_value_data = {1: 0, 2: 0, 3: 0, 4: 0}
        for stock, pos in positions.items():
            nc = norm_code(stock)
            if nc not in g.stock_strategy:
                continue
            strategy_id = g.stock_strategy[nc]
            amt = getattr(pos, 'amount', getattr(pos, 'total_amount', 0))
            cost_basis = getattr(pos, 'cost_basis', getattr(pos, 'avg_cost', 0))
            last_px = getattr(pos, 'last_sale_price', get_current_data_ptrade(stock)['last_price'])
            current_value = amt * last_px
            g.strategy_value_data[strategy_id] += current_value
    _dbg('[收盘] 重算ETF动量排名（参考用）')
    ranked = get_ranked_etfs_172(context)
    g.rankings_cache = {
        'date': context.current_dt.date(),
        'data': ranked,
        'computed_at': context.current_dt,
    }
    for i, m in enumerate(ranked[:5]):
        _dbg('排名{0}: {1} 得分: {2:.4f} | {3}'.format(
            i + 1, m['etf'], m['score'], _format_etf_price_detail(m)))


def print_summary(context):
    print('\n{0}'.format('=' * 60))
    print('七星ETF轮动汇总 - {0}'.format(context.current_dt.date()))
    print('{0}'.format('=' * 60))
    total_value = context.portfolio.portfolio_value
    cash = context.portfolio.cash
    print('总资产: {0:.2f} | 可用资金: {1:.2f}'.format(total_value, cash))
    holdings = g.strategy_holdings.get(3, [])
    print('ETF持仓记录: {0}'.format(holdings))
    positions = get_positions() or {}
    for stock, position in positions.items():
        amt = getattr(position, 'amount', getattr(position, 'total_amount', 0))
        if not amt:
            continue
        cost = getattr(position, 'cost_basis', 0)
        px = getattr(position, 'last_sale_price', 0)
        mv = amt * px
        pnl = mv - cost * amt
        rate = (pnl / (cost * amt) * 100) if cost * amt > 0 else 0
        print('  {0}: {1}股 成本{2:.3f} 现价{3:.3f} 市值{4:.2f} 盈亏{5:.2f}({6:.1f}%)'.format(
            format_stock_code(stock), amt, cost, px, mv, pnl, rate))
    print('{0}\n'.format('=' * 60))


print('七星ETF轮动独立策略已加载')
