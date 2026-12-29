"""用模拟字典检查 QMT 行情快照的返回结构，不连接客户端。"""


def inspect_quotes(codes, quotes):
    """按请求顺序逐项检查。保留零值，报价是否有效需另行核实。"""
    if quotes is None:
        quotes = {}
    for code in codes:
        if code not in quotes:
            yield code, "缺少代码", None
            continue
        row = quotes[code]
        if not row:
            yield code, "空快照", None
        elif row.get("lastPrice") is None:
            yield code, "缺少最新价", None
        else:
            yield code, "最新价", row["lastPrice"]


if __name__ == "__main__":
    requested = ["A", "B", "C", "D", "E"]
    snapshots = {
        "B": {},
        "C": {"time": "10:05:00"},
        "D": {"lastPrice": 0},
        "E": {"lastPrice": 12.50},
    }
    for symbol, status, value in inspect_quotes(requested, snapshots):
        print(symbol, status, "" if value is None else value)
