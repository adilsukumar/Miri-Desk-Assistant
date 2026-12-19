"""Optional Windows app-category check. No window text, screenshots or activity log."""
import ctypes, os
from ctypes import wintypes

def classify(image, work, relax):
    name=image.casefold().split('\\')[-1].removesuffix('.exe')
    def entries(s):return {v.strip().casefold().removesuffix('.exe') for v in s[:512].split(',') if v.strip()}
    a,b=entries(work),entries(relax)
    if name in a and name not in b:return 'work'
    if name in b and name not in a:return 'rest'
    return 'unknown'

def sample(work,relax):
    if os.name!='nt':return 'unknown'
    user=ctypes.WinDLL('user32')
    kernel=ctypes.WinDLL('kernel32')
    user.GetForegroundWindow.restype=wintypes.HWND
    user.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
    kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.QueryFullProcessImageNameW.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.LPWSTR,ctypes.POINTER(wintypes.DWORD)]
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    pid=wintypes.DWORD()
    handle=user.GetForegroundWindow()
    if not handle:return 'unknown'
    user.GetWindowThreadProcessId(handle,ctypes.byref(pid))
    p=kernel.OpenProcess(0x1000,False,pid.value)
    if not p:return 'unknown'
    try:
        n=wintypes.DWORD(4096)
        buf=ctypes.create_unicode_buffer(n.value)
        if kernel.QueryFullProcessImageNameW(p,0,buf,ctypes.byref(n)):
            return classify(buf.value,work,relax)
        return 'unknown'
    finally:kernel.CloseHandle(p)
