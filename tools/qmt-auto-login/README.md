# QMT 自动启动和登录辅助工具

Windows 桌面脚本：启动指定的 QMT 客户端，检测登录窗口和主界面；可选择使用客户端自带自动登录，或在登录窗口自动填入密码。它独立运行，不放在 QMT 策略编辑器中。

**网站使用说明、配置步骤和安全边界：[QMT 自动启动和登录辅助工具](https://www.kimiquant.cn/tools/qmt-auto-login)** · [更多 QMT 教程、策略代码和问题排查](https://www.kimiquant.cn/)

## 运行前准备

1. 准备 Windows、Python 3 和已安装的券商 QMT 客户端，先手动运行一次，确认能够正常登录。
2. 下载本目录的 `QMT自动启动登录.py`，在 PowerShell 进入文件所在目录，运行 `python .\QMT自动启动登录.py`。首次运行会在同目录生成 `QMT自动启动登录.json`；默认客户端路径为空，因此需要先编辑配置文件。
3. 将 `qmt_exe` 改为本机实际 QMT 可执行文件路径。JSON 中的 Windows 反斜杠需要写成 `\\`，也可以使用 `/`。
4. 默认 `login_mode` 为 `start_only`：脚本只负责启动，是否自动登录取决于 QMT 客户端设置。配置后手动运行一次，确认实际结果。

`autofill` 模式会读取配置文件中的 `account` 和 `password`，尝试使用 Windows UI Automation 填写登录窗口；识别失败时会按配置中的相对坐标点击。安装 `comtypes` 可启用 UI Automation；不同券商的界面、缩放和安全验证可能导致识别失败，脚本不保证能处理验证码或风控确认。

**密码以明文保存在本机 JSON 文件中。** 请按自己的安全要求决定是否使用自动填密，限制文件访问权限，不要上传配置或日志；也可以保留默认的 `start_only` 模式。

## 加入或取消开机启动

安装 [pywin32](https://pypi.org/project/pywin32/) 后，手动测试通过再执行：

```powershell
python .\QMT自动启动登录.py --install-task
```

该命令在当前用户的 Windows 启动目录创建快捷方式；用户进入桌面后延迟指定秒数，并按配置等待 `schedule_time`。它不是每天定时任务：如果电脑一直不注销或不重启，不会每天重新触发。`weekdays_only` 只判断周末，不识别交易所节假日。

取消开机启动：

```powershell
python .\QMT自动启动登录.py --uninstall-task
```

`--uninstall-task` 还会尝试删除名为“QMT自动启动登录”的同名计划任务，使用前请确认没有要保留的任务。`--enable-qmt-autologin` 会修改客户端用户目录下的 `Config.xml` 并创建备份；请先了解该操作。`--dry-run` 不填密码，但仍可能启动客户端和生成本地配置、日志。

## 适配范围

原脚本针对国金模拟客户端编写；登录窗口标题、控件和点击位置可能因券商版本、屏幕缩放及窗口布局不同而变化。主界面出现也不代表策略已经启动、交易连接正常或委托成交。本次开源版本仅做本机路径脱敏和默认模式调整，尚未在各券商版本完成验证。

- [浏览 QMT / PTrade 策略代码](https://www.kimiquant.cn/notes/)
- [QMT 常见问题](https://www.kimiquant.cn/problems/)
- [miniQMT 策略桥接](https://www.kimiquant.cn/miniqmt-bridge-qmt)

仅供学习和辅助操作，不构成投资建议。
