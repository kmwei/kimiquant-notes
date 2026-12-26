# after_init · QMT API

用途：初始化完成后回调。

## 使用前检查

先核对回调触发时机与运行周期；回测和实盘的触发条件可能不同。

## 调用形式参考

```python
after_init(ContextInfo)
```

以当前客户端版本的参数定义为准。

## 本地检查示例

以下示例仅检查当前 Python 环境是否暴露接口，不调用交易函数。可在客户端策略环境中将命名空间传给 `describe`；ContextInfo 方法可同时传入上下文。部分内置接口无法通过 inspect 读取签名。

```python
import inspect

def describe(namespace, context=None):
    target = getattr(context, "after_init", None) if context is not None else None
    if target is None:
        target = namespace.get("after_init")
    if target is None:
        return "当前环境未发现接口，请核对客户端与版本"
    try:
        return str(inspect.signature(target))
    except (TypeError, ValueError):
        return "接口存在，参数请查看客户端手册"

if __name__ == "__main__":
    print(describe(globals()))
```

[完整接口说明与参数](https://www.kimiquant.cn/qmt/after-init?utm_source=github&utm_medium=referral&utm_campaign=api_qmt) · [返回速查](README.md)
