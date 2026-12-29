# get_full_tick · QMT API

用途：读取最新盘口快照。

## 使用前检查

先确认券商客户端版本、证券代码格式及接口权限，再核对返回值和日志。

## 只读查询示例

以下代码在对应客户端策略环境运行，仅查询数据。QMT 账户查询需先在初始化中设置账户。

```python
def handlebar(C):
    if C.is_last_bar():
        print(C.get_full_tick(["000001.SZ"]))
```

## 返回结果里少了一只股票怎么办？

在仓库根目录运行 `python examples/quote_check.py`。这个[离线示例](../../examples/quote_check.py)只用 Python 标准库。它逐个检查请求的代码，避免第一只股票缺失时中断整批处理。

| 模拟输入 | 应看到的结果 | 下一步 |
| --- | --- | --- |
| 返回中没有请求的代码 | 缺少代码 | 对比完整市场后缀 |
| 代码对应空字典 | 空快照 | 核对交易时段与数据权限 |
| 有时间字段但没有价格 | 缺少最新价 | 打印实际字段名 |
| 最新价为 0 | 显示 0 | 单独核实报价有效性，不把零当作字段缺失 |

[查看实时行情排查步骤](https://www.kimiquant.cn/qmt/get-full-tick?utm_source=github&utm_medium=api&utm_campaign=quote_check) · [历史回测取数说明](https://www.kimiquant.cn/problems/qmt-full-tick-backtest)

## 本地检查示例

以下示例仅检查当前 Python 环境是否暴露接口，不调用交易函数。可在客户端策略环境中将命名空间传给 `describe`；ContextInfo 方法可同时传入上下文。部分内置接口无法通过 inspect 读取签名。

```python
import inspect

def describe(namespace, context=None):
    target = getattr(context, "get_full_tick", None) if context is not None else None
    if target is None:
        target = namespace.get("get_full_tick")
    if target is None:
        return "当前环境未发现接口，请核对客户端与版本"
    try:
        return str(inspect.signature(target))
    except (TypeError, ValueError):
        return "接口存在，参数请查看客户端手册"

if __name__ == "__main__":
    print(describe(globals()))
```

[完整接口说明与参数](https://www.kimiquant.cn/qmt/get-full-tick?utm_source=github&utm_medium=referral&utm_campaign=api_qmt) · [返回速查](README.md)
