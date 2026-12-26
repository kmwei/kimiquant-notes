# get_history · PTrade API

用途：查询历史行情。

## 使用前检查

检查数据权限、复权方式、时间范围和返回字段；历史数据应按当时可得时间使用。

## 只读查询示例

以下代码在对应客户端策略环境运行，仅查询数据。QMT 账户查询需先在初始化中设置账户。

```python
def handle_data(context, data):
    bars = get_history(5, frequency="1d", field="close",
                       security_list=["600000.SS"], include=False)
    print(bars)
```

## 本地检查示例

以下示例仅检查当前 Python 环境是否暴露接口，不调用交易函数。可在客户端策略环境中将命名空间传给 `describe`；ContextInfo 方法可同时传入上下文。部分内置接口无法通过 inspect 读取签名。

```python
import inspect

def describe(namespace, context=None):
    target = getattr(context, "get_history", None) if context is not None else None
    if target is None:
        target = namespace.get("get_history")
    if target is None:
        return "当前环境未发现接口，请核对客户端与版本"
    try:
        return str(inspect.signature(target))
    except (TypeError, ValueError):
        return "接口存在，参数请查看客户端手册"

if __name__ == "__main__":
    print(describe(globals()))
```

[完整接口说明与参数](https://www.kimiquant.cn/ptrade/get-history?utm_source=github&utm_medium=referral&utm_campaign=api_ptrade) · [返回速查](README.md)
