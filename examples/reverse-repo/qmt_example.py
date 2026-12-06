#coding:gbk
def init(C):
    C.acc = '你的资金账号'
    C.done = ''

def handlebar(C):
    if not C.is_last_bar():
        return
    from datetime import datetime
    now = datetime.now()
    d = now.strftime('%Y%m%d')
    hm = now.strftime('%H%M')
    if C.done == d:
        return
    if hm < '1500' or hm > '1505':
        return
    code = '131810.SZ'   # 或 204001.SH
    lots = 10            # 张；先和柜台确认单位
    ret = passorder(24, 1101, C.acc, code, 5, -1, lots, 'repo', 2, '', C)
    print('repo', code, lots, ret)
    C.done = d
