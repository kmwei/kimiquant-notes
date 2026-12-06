# -*- coding: utf-8 -*-
"""QMT Windows 自动启动与登录辅助脚本。使用前请阅读 README.md。"""

from __future__ import print_function

import argparse
import ctypes
import datetime
import json
import os
import subprocess
import sys
import time
from ctypes import wintypes


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, 'QMT自动启动登录.json')
LOG_PATH = os.path.join(SCRIPT_DIR, 'QMT自动启动登录.log')
TASK_NAME = 'QMT自动启动登录'
DEFAULT_EXE = ''  # 在本机配置文件中填写 QMT 客户端路径
DEFAULT_ACCOUNT = ''

DEFAULT_CONFIG = {
    'enabled': True,
    'qmt_exe': DEFAULT_EXE,
    'account': DEFAULT_ACCOUNT,
    'password': '',
    'login_mode': 'start_only',          # autofill=填密登录；start_only=只启动，靠 QMT 自动登录
    'wait_login_seconds': 90,
    'schedule_on_logon': True,         # 开机/用户登录后跑一次
    'logon_delay_seconds': 40,         # 等桌面起来再点登录框
    'schedule_time': '09:10',
    'weekdays_only': True,
    # 相对登录窗口的点击位置（国金模拟端 2.1.19 实测）
    'password_click': [0.50, 0.64],
    'login_click': [0.38, 0.78],
}

LOGIN_TITLE_KEYS = ('登录', '登陆', 'login')
MAIN_TITLE_KEYS = ('策略交易', '模型交易', '国金证券QMT', '迅投QMT', 'QMT交易端')
LOGIN_BUTTON_NAMES = ('登录', '登陆', '确定', '登 录')

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


def _now():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def log(message):
    line = '[%s] %s' % (_now(), message)
    print(line)
    try:
        with open(LOG_PATH, 'a', encoding='utf-8') as fp:
            fp.write(line + '\n')
    except Exception:
        pass


def load_config():
    if not os.path.isfile(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)
        log('已生成配置文件：%s' % CONFIG_PATH)
        return dict(DEFAULT_CONFIG)
    with open(CONFIG_PATH, 'r', encoding='utf-8') as fp:
        data = json.load(fp)
    cfg = dict(DEFAULT_CONFIG)
    cfg.update(data or {})
    return cfg


def save_config(cfg):
    with open(CONFIG_PATH, 'w', encoding='utf-8') as fp:
        json.dump(cfg, fp, ensure_ascii=False, indent=2)


def _norm_path(path):
    return os.path.normcase(os.path.normpath(os.path.abspath(path or '')))


def _query_process_path(pid):
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return ''
    try:
        buf = ctypes.create_unicode_buffer(32768)
        size = wintypes.DWORD(len(buf))
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return buf.value
    finally:
        kernel32.CloseHandle(handle)
    return ''


def _enum_top_windows():
    items = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def _cb(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        title = ''
        if length:
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            title = buf.value or ''
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        items.append({
            'hwnd': hwnd,
            'title': title,
            'pid': pid.value,
            'path': _query_process_path(pid.value),
            'width': max(0, rect.right - rect.left),
            'height': max(0, rect.bottom - rect.top),
        })
        return True

    user32.EnumWindows(_cb, 0)
    return items


def _same_exe_windows(exe_path):
    target = _norm_path(exe_path)
    out = []
    for item in _enum_top_windows():
        if item['path'] and _norm_path(item['path']) == target:
            out.append(item)
    return out


def _is_login_window(item):
    title = item.get('title') or ''
    low = title.lower()
    if any(key in title or key in low for key in LOGIN_TITLE_KEYS):
        return True
    if item['width'] and item['height'] and item['width'] <= 900 and item['height'] <= 700:
        if any(key in title for key in ('QMT', '国金', '迅投', '交易端')):
            return True
    return False


def _is_main_window(item):
    title = item.get('title') or ''
    if any(key in title for key in MAIN_TITLE_KEYS):
        return True
    return item.get('width', 0) >= 900 and item.get('height', 0) >= 600 and not _is_login_window(item)


def find_qmt_windows(exe_path):
    wins = _same_exe_windows(exe_path)
    login = [w for w in wins if _is_login_window(w)]
    main = [w for w in wins if _is_main_window(w) and w not in login]
    return wins, login, main


def qmt_process_running(exe_path):
    target = _norm_path(exe_path)
    try:
        import win32process
        for pid in win32process.EnumProcesses():
            path = _query_process_path(pid)
            if path and _norm_path(path) == target:
                return True
    except Exception:
        pass
    return bool(_same_exe_windows(exe_path))


def start_qmt(exe_path):
    if not os.path.isfile(exe_path):
        raise IOError('找不到 QMT 程序：%s' % exe_path)
    workdir = os.path.dirname(exe_path)
    log('启动 QMT：%s' % exe_path)
    subprocess.Popen([exe_path], cwd=workdir, close_fds=True)
    return True


def _get_uia():
    try:
        import comtypes.client
        comtypes.client.GetModule('UIAutomationCore.dll')
        from comtypes.gen.UIAutomationClient import IUIAutomation
        return comtypes.client.CreateObject('{ff48dba4-60ef-4201-aa87-54103eef594e}', interface=IUIAutomation)
    except Exception:
        return None


def _iter_uia_collection(col):
    if col is None:
        return
    try:
        count = int(col.Length)
    except Exception:
        return
    for i in range(count):
        try:
            yield col.GetElement(i)
        except Exception:
            continue


def _set_edit_value(uia, element, text):
    try:
        pattern = element.GetCurrentPattern(10002)  # ValuePattern
        if pattern is not None:
            pattern.SetValue(text)
            return True
    except Exception:
        pass
    try:
        element.SetFocus()
        time.sleep(0.15)
        _send_text(text, select_all=True)
        return True
    except Exception:
        return False


def _invoke(element):
    try:
        pattern = element.GetCurrentPattern(10000)  # InvokePattern
        if pattern is not None:
            pattern.Invoke()
            return True
    except Exception:
        pass
    return False


def uia_fill_login(hwnd, account, password):
    uia = _get_uia()
    if uia is None:
        return False
    try:
        root = uia.ElementFromHandle(int(hwnd))
    except Exception:
        return False
    if root is None:
        return False
    try:
        probe = root.FindAll(4, uia.CreateTrueCondition())
        if probe is None or int(getattr(probe, 'Length', 0) or 0) == 0:
            return False
    except Exception:
        return False

    cond_edit = uia.CreatePropertyCondition(30003, 50004)  # Edit
    cond_btn = uia.CreatePropertyCondition(30003, 50000)   # Button
    edits = list(_iter_uia_collection(root.FindAll(4, cond_edit)))
    buttons = list(_iter_uia_collection(root.FindAll(4, cond_btn)))

    password_edit = None
    account_edit = None
    for edit in edits:
        try:
            is_pwd = bool(edit.CurrentIsPassword)
            name = (edit.CurrentName or '') + ' ' + (edit.CurrentAutomationId or '')
        except Exception:
            continue
        if is_pwd or '密码' in name:
            password_edit = edit
        elif account_edit is None:
            account_edit = edit

    if password_edit is None and edits:
        password_edit = edits[-1]
        if account_edit is None and len(edits) >= 2:
            account_edit = edits[0]

    filled = False
    if account and account_edit is not None:
        filled = _set_edit_value(uia, account_edit, account) or filled
        time.sleep(0.1)
    if password and password_edit is not None:
        filled = _set_edit_value(uia, password_edit, password) or filled

    clicked = False
    for btn in buttons:
        try:
            name = (btn.CurrentName or '').replace(' ', '')
        except Exception:
            continue
        if any(key.replace(' ', '') in name for key in LOGIN_BUTTON_NAMES):
            clicked = _invoke(btn)
            if clicked:
                break

    if filled and not clicked:
        _send_enter()
        clicked = True
    return filled or clicked


class _MOUSEINPUT(ctypes.Structure):
    _fields_ = (
        ('dx', wintypes.LONG),
        ('dy', wintypes.LONG),
        ('mouseData', wintypes.DWORD),
        ('dwFlags', wintypes.DWORD),
        ('time', wintypes.DWORD),
        ('dwExtraInfo', ctypes.c_void_p),
    )


class _KEYBDINPUT(ctypes.Structure):
    _fields_ = (
        ('wVk', wintypes.WORD),
        ('wScan', wintypes.WORD),
        ('dwFlags', wintypes.DWORD),
        ('time', wintypes.DWORD),
        ('dwExtraInfo', ctypes.c_void_p),
    )


class _INPUT_UNION(ctypes.Union):
    _fields_ = (('mi', _MOUSEINPUT), ('ki', _KEYBDINPUT))


class _INPUT(ctypes.Structure):
    _fields_ = (
        ('type', wintypes.DWORD),
        ('union', _INPUT_UNION),
    )


KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP = 0x0002
INPUT_KEYBOARD = 1
INPUT_MOUSE = 0
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_ABSOLUTE = 0x8000
VK_RETURN = 0x0D
VK_CONTROL = 0x11
VK_A = 0x41


def _send_input(inputs):
    n = len(inputs)
    arr = (_INPUT * n)(*inputs)
    user32.SendInput(n, arr, ctypes.sizeof(_INPUT))


def _key_input(vk=0, scan=0, flags=0):
    inp = _INPUT()
    inp.type = INPUT_KEYBOARD
    inp.union.ki = _KEYBDINPUT(vk, scan, flags, 0, None)
    return inp


def _send_vk(vk):
    _send_input([_key_input(vk=vk), _key_input(vk=vk, flags=KEYEVENTF_KEYUP)])


def _send_enter():
    _send_vk(VK_RETURN)


def _send_text(text, select_all=False):
    if select_all:
        _send_input([
            _key_input(vk=VK_CONTROL),
            _key_input(vk=VK_A),
            _key_input(vk=VK_A, flags=KEYEVENTF_KEYUP),
            _key_input(vk=VK_CONTROL, flags=KEYEVENTF_KEYUP),
        ])
        time.sleep(0.05)
    # 数字/字母用虚拟键，Qt 对 UNICODE SendInput 经常吃不到
    for ch in text:
        if '0' <= ch <= '9' or 'A' <= ch.upper() <= 'Z':
            vk = ord(ch.upper())
            user32.keybd_event(vk, 0, 0, 0)
            user32.keybd_event(vk, 0, 2, 0)
        else:
            code = ord(ch)
            _send_input([
                _key_input(scan=code, flags=KEYEVENTF_UNICODE),
                _key_input(scan=code, flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP),
            ])
        time.sleep(0.03)


def _foreground(hwnd):
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    # Alt 空按一下，解除 Windows 对 SetForegroundWindow 的限制
    user32.keybd_event(0x12, 0, 0, 0)
    user32.keybd_event(0x12, 0, 2, 0)
    current_tid = kernel32.GetCurrentThreadId()
    other_tid = user32.GetWindowThreadProcessId(hwnd, None)
    user32.AttachThreadInput(current_tid, other_tid, True)
    try:
        user32.BringWindowToTop(hwnd)
        user32.SetForegroundWindow(hwnd)
    finally:
        user32.AttachThreadInput(current_tid, other_tid, False)
    time.sleep(0.2)
    return user32.GetForegroundWindow() == hwnd


def _window_point(hwnd, xr, yr):
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    x = int(rect.left + (rect.right - rect.left) * float(xr))
    y = int(rect.top + (rect.bottom - rect.top) * float(yr))
    return x, y


def _click_screen(x, y):
    sx = max(1, user32.GetSystemMetrics(0))
    sy = max(1, user32.GetSystemMetrics(1))
    ax = int(int(x) * 65535 / sx)
    ay = int(int(y) * 65535 / sy)
    user32.SetCursorPos(int(x), int(y))
    time.sleep(0.05)
    move = _INPUT()
    move.type = INPUT_MOUSE
    move.union.mi = _MOUSEINPUT(ax, ay, 0, MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE, 0, None)
    down = _INPUT()
    down.type = INPUT_MOUSE
    down.union.mi = _MOUSEINPUT(ax, ay, 0, MOUSEEVENTF_LEFTDOWN | MOUSEEVENTF_ABSOLUTE, 0, None)
    up = _INPUT()
    up.type = INPUT_MOUSE
    up.union.mi = _MOUSEINPUT(ax, ay, 0, MOUSEEVENTF_LEFTUP | MOUSEEVENTF_ABSOLUTE, 0, None)
    _send_input([move, down, up])


def click_fill_login(hwnd, password, password_click, login_click):
    if not _foreground(hwnd):
        log('未能把登录窗口置于前台，将仍尝试点击填密')
    log('3 秒后开始点密码框，期间请不要动鼠标')
    time.sleep(3.0)
    if not _foreground(hwnd):
        log('二次前置登录窗口失败，继续点击')
    time.sleep(0.25)
    px, py = _window_point(hwnd, password_click[0], password_click[1])
    log('点击密码框 (%d,%d)' % (px, py))
    _click_screen(px, py)
    time.sleep(0.15)
    _click_screen(px, py)
    time.sleep(0.2)
    _send_text(password, select_all=True)
    time.sleep(0.15)
    lx, ly = _window_point(hwnd, login_click[0], login_click[1])
    log('点击登录按钮 (%d,%d)' % (lx, ly))
    _click_screen(lx, ly)
    return True


def fill_and_login(login_win, account, password, cfg):
    hwnd = login_win['hwnd']
    log('发现登录窗口：title=%s size=%sx%s' % (
        login_win.get('title') or '(无标题)', login_win.get('width'), login_win.get('height')))
    _foreground(hwnd)
    time.sleep(0.4)
    if uia_fill_login(hwnd, account, password):
        log('已通过界面自动化填密并提交登录')
        return True
    pwd_click = cfg.get('password_click') or [0.50, 0.64]
    login_click = cfg.get('login_click') or [0.38, 0.78]
    log('Qt 登录框无子控件，改为点击密码框后填密')
    return click_fill_login(hwnd, password, pwd_click, login_click)


def wait_for_login_or_main(exe_path, timeout, stay_on_login=False):
    deadline = time.time() + timeout
    last_log = 0.0
    while time.time() < deadline:
        wins, login, main = find_qmt_windows(exe_path)
        if main and not login:
            return 'main', main[0], wins
        if login and not stay_on_login:
            return 'login', login[0], wins
        if stay_on_login and login and time.time() - last_log > 5:
            log('已提交登录，仍在等待主界面…')
            last_log = time.time()
        elif (not login) and time.time() - last_log > 5:
            log('等待 QMT 窗口出现… 已发现 %d 个相关窗口' % len(wins))
            last_log = time.time()
        time.sleep(0.5)
    wins, login, main = find_qmt_windows(exe_path)
    if main and not login:
        return 'main', main[0], wins
    if login:
        return 'login', login[0], wins
    return 'timeout', None, wins


def enable_qmt_autologin(exe_path):
    root = os.path.dirname(os.path.dirname(exe_path))
    users_dir = os.path.join(root, 'userdata', 'users')
    if not os.path.isdir(users_dir):
        raise IOError('找不到 userdata/users：%s' % users_dir)
    changed = []
    for name in os.listdir(users_dir):
        cfg_path = os.path.join(users_dir, name, 'Config.xml')
        if not os.path.isfile(cfg_path):
            continue
        with open(cfg_path, 'r', encoding='utf-8') as fp:
            text = fp.read()
        if 'autoLoginSetting' not in text:
            continue
        if 'auto_login="1"' in text:
            log('已是自动登录：%s' % cfg_path)
            continue
        backup = cfg_path + '.bak_autologin'
        if not os.path.isfile(backup):
            with open(backup, 'w', encoding='utf-8') as fp:
                fp.write(text)
        new_text = text.replace('auto_login="0"', 'auto_login="1"')
        if new_text == text:
            log('未改到 auto_login 属性：%s' % cfg_path)
            continue
        with open(cfg_path, 'w', encoding='utf-8') as fp:
            fp.write(new_text)
        changed.append(cfg_path)
        log('已打开 QMT 自带自动登录：%s' % cfg_path)
    if not changed:
        log('没有可改的 Config.xml。请在登录框手动勾选「记住密码 + 自动登录」一次。')
    return changed


def _python_exe():
    return sys.executable or 'python.exe'


def _task_command():
    py = _python_exe()
    script = os.path.abspath(__file__)
    return '"%s" "%s"' % (py, script)


def _startup_shortcut_path():
    startup = os.path.join(
        os.environ.get('APPDATA', ''),
        r'Microsoft\Windows\Start Menu\Programs\Startup')
    return os.path.join(startup, TASK_NAME + '.lnk')


def install_task(cfg):
    delay_sec = int(cfg.get('logon_delay_seconds') or 40)
    shortcut = _startup_shortcut_path()
    startup_dir = os.path.dirname(shortcut)
    if not os.path.isdir(startup_dir):
        raise IOError('找不到开机启动目录：%s' % startup_dir)
    shell = None
    try:
        import win32com.client
        shell = win32com.client.Dispatch('WScript.Shell')
    except Exception:
        shell = None
    if shell is None:
        raise RuntimeError('无法创建快捷方式，请确认本机已安装 pywin32')
    sc = shell.CreateShortcut(shortcut)
    sc.TargetPath = _python_exe()
    sc.Arguments = '"%s" --from-logon' % os.path.abspath(__file__)
    sc.WorkingDirectory = SCRIPT_DIR
    sc.WindowStyle = 7
    sc.Description = '开机后自动启动 QMT 并登录'
    sc.Save()
    log('已放入开机启动：%s（进入桌面后约 %d 秒启动一次）' % (shortcut, delay_sec))


def uninstall_task():
    shortcut = _startup_shortcut_path()
    if os.path.isfile(shortcut):
        os.remove(shortcut)
        log('已删除开机启动快捷方式：%s' % shortcut)
    else:
        log('未找到开机启动快捷方式')
    subprocess.call(['schtasks', '/Delete', '/TN', TASK_NAME, '/F'])
    log('如有同名计划任务已尝试删除')


def run_login(cfg, dry_run=False):
    if not cfg.get('enabled', True):
        log('配置 enabled=false，跳过')
        return 0
    exe_path = os.path.abspath(cfg.get('qmt_exe') or DEFAULT_EXE)
    account = str(cfg.get('account') or '').strip()
    password = str(cfg.get('password') or '')
    mode = str(cfg.get('login_mode') or 'autofill').strip().lower()
    timeout = float(cfg.get('wait_login_seconds') or 90)

    if not os.path.isfile(exe_path):
        log('QMT 路径不存在：%s' % exe_path)
        return 2

    wins, login, main = find_qmt_windows(exe_path)
    if main and not login:
        log('QMT 已经在运行且看不到登录框，无需重复登录')
        return 0

    if not wins and not qmt_process_running(exe_path):
        start_qmt(exe_path)
        time.sleep(2.0)
    elif not wins:
        log('QMT 进程已在，等待登录窗口或主界面')

    state, win, _wins = wait_for_login_or_main(exe_path, timeout)
    if state == 'main':
        log('QMT 已进入主界面，登录完成')
        return 0
    if state != 'login':
        log('等待超时：未发现登录窗口或主界面。请确认 qmt_exe 路径，或先手动开一次客户端。')
        return 3

    if mode == 'start_only':
        log('login_mode=start_only，不自动填密。若停在登录框，请勾选 QMT「自动登录」或改回 autofill 并填写 password。')
        return 0

    if not password:
        log('登录框还在，但 json 里 password 为空。请填写后重跑，或在 QMT 登录框勾选「记住密码 + 自动登录」。')
        return 4

    if dry_run:
        log('dry-run：已找到登录窗口，不真正填密')
        return 0

    fill_and_login(win, account, password, cfg)
    state, win, _wins = wait_for_login_or_main(exe_path, min(timeout, 45), stay_on_login=True)
    if state == 'main':
        log('登录成功，QMT 主界面已出现')
        return 0
    if state == 'login':
        log('仍停在登录框。请核对密码，或看是否弹出验证码/风险确认。')
        return 5
    log('已提交登录，主界面尚未出现；QMT 可能仍在加载，请看客户端。')
    return 0


def _wait_until_schedule_time(cfg):
    raw = str(cfg.get('schedule_time') or '').strip().replace('：', ':')
    if not raw:
        return
    parts = raw.split(':')
    if len(parts) < 2:
        log('schedule_time 无效：%s，立即启动' % raw)
        return
    try:
        hour, minute = int(parts[0]), int(parts[1])
    except ValueError:
        log('schedule_time 无效：%s，立即启动' % raw)
        return
    now = datetime.datetime.now()
    if cfg.get('weekdays_only', True) and now.weekday() >= 5:
        log('周末跳过定时启动')
        raise SystemExit(0)
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if now >= target:
        log('已过计划时间 %s，立即启动 QMT' % raw)
        return
    wait = (target - now).total_seconds()
    log('等到 %s 再启动 QMT（还需 %.0f 秒）' % (raw, wait))
    time.sleep(wait)


def parse_args():
    parser = argparse.ArgumentParser(description='自动启动 QMT 并填密登录')
    parser.add_argument('--install-task', action='store_true', help='加入开机启动')
    parser.add_argument('--uninstall-task', action='store_true', help='取消开机启动')
    parser.add_argument('--from-logon', action='store_true', help='开机启动入口，先等待桌面再登录')
    parser.add_argument('--enable-qmt-autologin', action='store_true',
                        help='把 QMT Config.xml 的 auto_login 改为 1')
    parser.add_argument('--dry-run', action='store_true', help='只探测窗口，不填密')
    return parser.parse_args()


def main():
    cfg = load_config()
    args = parse_args()
    if args.install_task:
        install_task(cfg)
        return 0
    if args.uninstall_task:
        uninstall_task()
        return 0
    if args.enable_qmt_autologin:
        enable_qmt_autologin(os.path.abspath(cfg.get('qmt_exe') or DEFAULT_EXE))
        return 0
    if args.from_logon:
        delay_sec = int(cfg.get('logon_delay_seconds') or 40)
        log('开机启动：等待桌面 %d 秒后再启动 QMT' % delay_sec)
        time.sleep(max(0, delay_sec))
        _wait_until_schedule_time(cfg)
    return run_login(cfg, dry_run=args.dry_run)


if __name__ == '__main__':
    try:
        sys.exit(main() or 0)
    except Exception as exc:
        log('失败：%s' % exc)
        sys.exit(1)
