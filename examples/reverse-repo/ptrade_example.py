def initialize(context):
    g.repo = '131810.SZ'   # 或 204001.SS
    g.done = None
    run_daily(context, after_close_repo, time='15:00')

def after_close_repo(context):
    d = context.current_dt.strftime('%Y%m%d')
    if g.done == d:
        return
    if not is_trade():
        return
    hm = context.current_dt.strftime('%H%M')
    if hm < '1500':
        log.info('未到时段 %s', hm)
        return
    # 10 张 = 1000 元。正数是买股票，逆回购文档要求 amount 为负
    oid = order(g.repo, -10)
    log.info('repo order %s', oid)
    g.done = d
