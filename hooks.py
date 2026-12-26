# -*- coding: utf-8 -*-
"""Системный клавиатурный хук и печать слов для T9 Keyboard."""
import ctypes
import ctypes.wintypes as wt

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_HOTKEY = 0x0312
MOD_ALT, MOD_CONTROL = 0x0001, 0x0002
VK_BACK, VK_TAB, VK_RETURN, VK_ESCAPE, VK_SPACE = 8, 9, 13, 27, 32
KEYEVENTF_UNICODE, KEYEVENTF_KEYUP = 0x0004, 0x0002


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", wt.DWORD), ("scanCode", wt.DWORD), ("flags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_longlong, ctypes.c_int, wt.WPARAM,
                              ctypes.POINTER(KBDLLHOOKSTRUCT))


def type_word(word):
    """Печатает слово посимвольно в то приложение, где сейчас фокус."""
    for ch in word:
        user32.keybd_event(0, ord(ch), KEYEVENTF_UNICODE, 0)
        user32.keybd_event(0, ord(ch), KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0)
    user32.keybd_event(0, ord(" "), KEYEVENTF_UNICODE, 0)
    user32.keybd_event(0, ord(" "), KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0)


def hook_thread(app):
    state, events = app.state, app.events
    state.thread_id = kernel32.GetCurrentThreadId()

    def proc(nCode, wParam, lParam):
        if nCode >= 0 and wParam == WM_KEYDOWN:
            vk = lParam.contents.vkCode
            if state.active:
                if 0x31 <= vk <= 0x39:          # цифры 1-9 — набор T9
                    events.put(("digit", chr(vk)))
                    return 1
                if vk in (VK_RETURN, VK_SPACE) and state.digits:
                    events.put(("commit", None))
                    return 1
                if vk == VK_TAB and state.digits:
                    events.put(("next", None))
                    return 1
                if vk == VK_BACK and state.digits:
                    events.put(("back", None))
                    return 1
                if vk == VK_ESCAPE:
                    state.active = False
                    events.put(("toggle", False))
                    return 1
        return user32.CallNextHookEx(None, nCode, wParam, lParam)

    proc_ref = HOOKPROC(proc)
    try:
        hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, proc_ref, kernel32.GetModuleHandleW(None), 0)
    except Exception as exc:
        events.put(("error", "Хук клавиатуры не установился: {}".format(exc)))
        return
    if not hook:
        events.put(("error", "Не удалось установить клавиатурный хук. Перезапустите программу."))
        return
    if not user32.RegisterHotKey(None, 1, MOD_CONTROL | MOD_ALT, ord("T")):
        events.put(("error", "Горячая клавиша Ctrl+Alt+T занята другой программой. Закройте её и перезапустите T9."))
    user32.RegisterHotKey(None, 2, MOD_CONTROL | MOD_ALT, ord("Q"))
    msg = wt.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        if msg.message == WM_HOTKEY:
            if msg.wParam == 1:
                state.active = not state.active
                events.put(("toggle", state.active))
            else:
                events.put(("quit", None))
                user32.PostQuitMessage(0)
    user32.UnhookWindowsHookEx(hook)
