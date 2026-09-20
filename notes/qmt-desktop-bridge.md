# 只有大 QMT 时，让已有的 xtquant 策略继续跑

外部 Python 用惯了 `xtquant` / miniQMT，券商端却只给了大 QMT（只有自带编辑器）—— 这时缺的不是 QMT，而是那条把 QMT 内置函数暴露给外部进程的通道。

## 先把机制理清

`get_full_tick`、`passorder`、`get_trade_detail_data` 这些函数只存在于 QMT 的内置 Python 里。miniQMT 的价值，就是迅投把同一批函数通过 `xtquant` 包交给了外部进程。

所以补法只有一条：让某个进程**在 QMT 里**跑起来，把这些函数包成本机接口，外部再按 xtquant 的写法去调。

```
外部 Python  →  兼容层  →  本机 HTTP（只监听 127.0.0.1）  →  QMT 内运行的入口脚本  →  QMT 注入的内置函数
```

装完之后 `import xtquant` 还能用，是因为这个包名被解析到了兼容入口，并不是真的装上了迅投的包。

## 两条路线怎么选

| 路线 | 形态 | 适合 |
| --- | --- | --- |
| [KimiQuant 桌面安装版](https://www.kimiquant.cn/desktop) | Windows 双击安装，界面里选 Python / QMT / 账号 | 想少配置，要一键回滚原 `xtquant` |
| [cfquant](https://github.com/95ge/cfquant)（MIT） | 开源，自己部署入口脚本 | 想要更完整的 xtquant 兼容面，愿意自己折腾 |

## 会直接报错的四处

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 端口能访问，一调用就报「QMT 函数不可用」 | 桥的干活部分必须在 QMT 里跑；HTTP 进程活着 ≠ 策略在跑 | 看 `/health` 的 `handlebar_alive`（最近一次行情回调距今 < 120 秒）。非交易时段没有回调，该字段自然为 false |
| 装完仍连不上 / import 到旧的 | 策略 `.py` 同目录有 `xtquant` 文件夹，脚本目录排在 `sys.path` 最前 | 改名 `xtquant.bak`，策略正文不用动 |
| QMT 侧脚本 SyntaxError，位置看着正常 | 文件头声明的编码与实际存储不一致，第一个非 ASCII 字节就炸 | QMT 侧脚本保持纯 ASCII，错误码用英文、中文在客户端翻译 |
| 策略在跑但数据全空 | 兼容层对未覆盖的参数静默返回空 | 用会显式抛 `NotImplementedError` 的实现，别用静默兜底的 |

## 一条不打算含糊的边界

兼容层不承诺与原版 1:1。以 [qmt-bridge](https://github.com/kmwei/qmt-bridge) 的 `get_market_data_ex` 为例，遇到未实现的参数会直接抛 `NotImplementedError`，而不是返回空字典。静默兜底的兼容层更危险 —— 策略看着在跑，拿到的却是空数据，这类错误在盘中最难发现。

## 相关

- [大 QMT 怎么用成 miniQMT：开源 cfquant](cfquant-miniqmt-bridge.md)
- [miniQMT 申请被收紧之后](miniqmt-application-tightened.md)
- [轻量本机 HTTP 桥](https://www.kimiquant.cn/problems/qmt-local-http-bridge)
