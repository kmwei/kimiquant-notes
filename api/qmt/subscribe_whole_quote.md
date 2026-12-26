# subscribe_whole_quote · QMT API

用途：订阅全推行情。

## 使用前检查

检查数据权限、复权方式、时间范围和返回字段；历史数据应按当时可得时间使用。

## 调用形式参考

```python
ContextInfo.subscribe_whole_quote(code_list,callback=None)
```

以当前客户端版本的参数定义为准。

## 本地检查示例

以下示例仅检查当前 Python 环境是否暴露接口，不调用交易函数。可在客户端策略环境中将命名空间传给 `describe`；ContextInfo 方法可同时传入上下文。部分内置接口无法通过 inspect 读取签名。

```python
import inspect

def describe(namespace, context=None):
    target = getattr(context, "subscribe_whole_quote", None) if context is not None else None
    if target is None:
        target = namespace.get("subscribe_whole_quote")
    if target is None:
        return "当前环境未发现接口，请核对客户端与版本"
    try:
        return str(inspect.signature(target))
    except (TypeError, ValueError):
        return "接口存在，参数请查看客户端手册"

if __name__ == "__main__":
    print(describe(globals()))
```

[完整接口说明与参数](https://www.kimiquant.cn/qmt/?utm_source=github&utm_medium=referral&utm_campaign=api_qmt#subscribe_whole_quote) · [返回速查](README.md)
