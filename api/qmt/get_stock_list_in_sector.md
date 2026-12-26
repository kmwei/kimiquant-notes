# get_stock_list_in_sector · QMT API

用途：查询板块成分股。

## 使用前检查

先确认券商客户端版本、证券代码格式及接口权限，再核对返回值和日志。

## 调用形式参考

```python
ContextInfo.get_stock_list_in_sector(sectorname, realtime)
```

以当前客户端版本的参数定义为准。

## 本地检查示例

以下示例仅检查当前 Python 环境是否暴露接口，不调用交易函数。可在客户端策略环境中将命名空间传给 `describe`；ContextInfo 方法可同时传入上下文。部分内置接口无法通过 inspect 读取签名。

```python
import inspect

def describe(namespace, context=None):
    target = getattr(context, "get_stock_list_in_sector", None) if context is not None else None
    if target is None:
        target = namespace.get("get_stock_list_in_sector")
    if target is None:
        return "当前环境未发现接口，请核对客户端与版本"
    try:
        return str(inspect.signature(target))
    except (TypeError, ValueError):
        return "接口存在，参数请查看客户端手册"

if __name__ == "__main__":
    print(describe(globals()))
```

[完整接口说明与参数](https://www.kimiquant.cn/qmt/?utm_source=github&utm_medium=referral&utm_campaign=api_qmt#get_stock_list_in_sector) · [返回速查](README.md)
