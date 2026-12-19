"""离线复盘同一标的的买入委托。假设快照已包含成交量，余单均有效且最终全部成交。"""

def projected_position(position, open_buys):
    """每笔委托仅输入一次，格式为 (原始数量, 累计成交数量)。"""
    total = position
    for quantity, filled in open_buys:
        if not 0 <= filled <= quantity:
            raise ValueError("请检查委托量与累计成交量")
        total += quantity - filled
    return total


if __name__ == "__main__":
    target = 500
    cases = [
        ("未成交", 300, [(200, 0)], 500),
        ("部分成交", 380, [(200, 80)], 500),
        ("重复提交", 300, [(200, 0), (200, 0)], 700),
    ]
    for label, current, orders, expected in cases:
        projected = projected_position(current, orders)
        assert projected == expected
        print(f"{label}  预计持仓 {projected} 股  偏离目标 {projected-target:+d} 股")
