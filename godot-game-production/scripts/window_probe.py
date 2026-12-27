"""Observe only the standalone Godot child window created by this run, in physical pixels."""
import sys
if sys.platform != 'win32':
    raise SystemExit("Windows is required to collect native window samples")
from ctypes import WINFUNCTYPE, byref, c_long, c_void_p, windll, sizeof
from ctypes.wintypes import BOOL, DWORD, HWND, LPARAM, POINT, RECT
from pathlib import Path
import argparse,json,subprocess,time
from window_pacing import _check_options
user=windll.user32
user.SetProcessDpiAwarenessContext(c_void_p(-4))
user.GetAncestor.restype=HWND
user.GetWindow.restype=HWND
user.GetForegroundWindow.restype=HWND
user.WindowFromPoint.restype=HWND
user.MonitorFromWindow.restype=c_void_p
user.MonitorFromPoint.restype=c_void_p
user.GetWindowLongW.restype=c_long
enum=WINFUNCTYPE(BOOL,HWND,LPARAM)
def snapshot(pid):
    found=[]
    @enum
    def visit(h,_):
        proc=DWORD()
        hw=HWND(h)
        if user.GetWindowThreadProcessId(hw,byref(proc)) and proc.value==pid and user.IsWindowVisible(hw):
            r=RECT()
            p=POINT()
            if not user.GetClientRect(hw,byref(r)) or not user.ClientToScreen(hw,byref(p)):return True
            mon=user.MonitorFromWindow(hw,0)
            visible=bool(mon and all(user.MonitorFromPoint(POINT(x,y),0)==mon for x in (p.x,p.x+r.right-1) for y in (p.y,p.y+r.bottom-1)))
            cloak=DWORD()
            ok=windll.dwmapi.DwmGetWindowAttribute(hw,14,byref(cloak),sizeof(cloak))
            hits=sum(user.WindowFromPoint(POINT(p.x+int(r.right*fx),p.y+int(r.bottom*fy)))==h for fx,fy in [(0.5,0.5),(.05,.05),(.95,.05),(.95,.95),(.05,.95)])
            found.append(dict(hwnd=h,root=user.GetAncestor(hw,2)==h,owned=bool(user.GetWindow(hw,4)),
                  child=bool(user.GetWindowLongW(hw,-16)&0x40000000),iconic=bool(user.IsIconic(hw)),
                  cloaked=bool(cloak.value) if ok==0 else None,foreground=user.GetForegroundWindow()==h,
                  inside=visible,points=hits,x=p.x,y=p.y,width=r.right,height=r.bottom))
        return True
    user.EnumWindows(visit,0)
    return max(found,key=lambda f:f['width']*f['height'],default=None)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("mode",choices=("play","live"))
    parser.add_argument("command",nargs=argparse.REMAINDER)
    opt=parser.parse_args()
    cmd=opt.command
    if not cmd or Path(cmd[0]).name.lower().endswith("_console.exe"):
        parser.error("run the Godot executable directly")
    try:
        _check_options(cmd)
    except ValueError as error:
        parser.error(str(error))
    with opt.output.open("x", encoding="utf-8") as dest:
        samples=[]
        start=time.perf_counter()
        with subprocess.Popen(cmd,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
            while proc.poll() is None:
                elapsed=time.perf_counter()-start
                window=snapshot(proc.pid)
                samples.append([round(elapsed,5),window,time.time()])
                time.sleep(.125)
        json.dump(dict(pid=proc.pid, command=cmd, mode=opt.mode,
                       returncode=proc.returncode,seconds=time.perf_counter()-start,
                       samples=samples),dest)
        return proc.returncode


if __name__=='__main__':
    raise SystemExit(main())
