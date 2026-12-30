import os
import sys
import platform
import subprocess
import threading
import webbrowser
import time
import socket
import json
import webview
import shutil
import tempfile
import uuid
from functools import wraps

# 确定运行时的基础路径
APP_VERSION = "1.1.0"

if getattr(sys, 'frozen', False):
    BASE_PATH = sys._MEIPASS
else:
    BASE_PATH = os.path.dirname(os.path.abspath(__file__))

# 配置文件路径（保存于用户主目录下）
CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".airserve_config.json")
OLD_CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".miniserve_config.json")


def load_config() -> dict:
    """读取本地持久化配置"""
    default_config = {
        "recent_dirs": [],
        "last_port": 8080,
        "auto_port": True
    }
    cfg_to_read = CONFIG_FILE if os.path.exists(CONFIG_FILE) else OLD_CONFIG_FILE
    if os.path.exists(cfg_to_read):
        try:
            with open(cfg_to_read, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                recent = data.get("recent_dirs")
                if isinstance(recent, list):
                    default_config["recent_dirs"] = [d for d in recent if isinstance(d, str)]
                last_port = data.get("last_port")
                if isinstance(last_port, int) and not isinstance(last_port, bool) and 1 <= last_port <= 65535:
                    default_config["last_port"] = last_port
                auto_port = data.get("auto_port")
                if isinstance(auto_port, bool):
                    default_config["auto_port"] = auto_port
        except Exception:
            pass
    return default_config


def save_config(config: dict):
    """原子写入配置到本地文件，避免中途退出导致配置损坏"""
    tmp_path = CONFIG_FILE + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, CONFIG_FILE)
    except Exception:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass


def is_port_available(port: int, host: str = "127.0.0.1") -> bool:
    """检查指定端口是否可用"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            s.bind((host, port))
            return True
    except OSError:
        return False


def find_available_port(start_port: int, max_tries: int = 50) -> int | None:
    """从 start_port 开始寻找下一个可用端口"""
    for p in range(start_port, min(65536, start_port + max_tries)):
        if is_port_available(p):
            return p
    return None


def wait_for_server(proc, port: int, timeout: float = 5.0) -> bool:
    """等待服务进程就绪：进程存活且本地端口可建立连接"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            return False
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return True
        except OSError:
            time.sleep(0.1)
    return False


def get_executable_path(base_path: str) -> str | None:
    """获取对应平台的 miniserve 可执行文件路径"""
    sys_name = platform.system()
    if sys_name == "Windows":
        executable = "miniserve-win.exe"
        exe_path = os.path.join(base_path, "bin", executable)
        return exe_path if os.path.exists(exe_path) else None
    elif sys_name == "Darwin":
        arch = platform.machine().lower()
        if arch in ["arm64", "aarch64"]:
            candidates = ["miniserve-mac-arm64", "miniserve-mac-x64", "miniserve-osx", "miniserve"]
        else:
            candidates = ["miniserve-mac-x64", "miniserve-mac-arm64", "miniserve-osx", "miniserve"]

        for cand in candidates:
            p = os.path.join(base_path, "bin", cand)
            if os.path.exists(p):
                try:
                    os.chmod(p, 0o755)
                except Exception:
                    pass
                return p
        return None
    else:
        return None


def synchronized(method):
    """用实例锁串行化同一 Api 实例上的并发调用"""
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return wrapper


class Api:
    """提供给前端 JS 调用的 API 接口"""
    def __init__(self, window_holder: dict):
        self.window_holder = window_holder
        self.server_process = None
        self.current_port = 8080
        self._lock = threading.RLock()
        self.config = load_config()

    @synchronized
    def get_config(self) -> dict:
        """获取初始化配置"""
        self.config = load_config()
        recent = [d for d in self.config.get("recent_dirs", []) if os.path.exists(d)]
        if recent != self.config.get("recent_dirs", []):
            self.config["recent_dirs"] = recent
            save_config(self.config)
        return {
            "version": APP_VERSION,
            "recent_dirs": recent,
            "last_port": self.config.get("last_port", 8080),
            "auto_port": self.config.get("auto_port", True)
        }

    def select_folder(self, initial_dir: str = "") -> str:
        """调用系统原生文件夹选择对话框"""
        window = self.window_holder.get("window")
        if not window:
            return ""
        if not initial_dir or not os.path.exists(initial_dir):
            initial_dir = os.getcwd()
        try:
            if hasattr(webview, 'FileDialog'):
                dialog_type = webview.FileDialog.FOLDER
            else:
                dialog_type = getattr(webview, 'FOLDER_DIALOG', 20)
            result = window.create_file_dialog(dialog_type, directory=initial_dir)
            if result and len(result) > 0:
                return os.path.normpath(result[0])
        except Exception as e:
            print("File dialog error:", e)
        return ""

    def save_file_dialog(self, default_name: str = "PrototypeDemo.exe") -> str:
        """调用系统原生保存文件对话框"""
        window = self.window_holder.get("window")
        if not window:
            return ""
        try:
            if hasattr(webview, 'FileDialog'):
                dialog_type = webview.FileDialog.SAVE
            else:
                dialog_type = getattr(webview, 'SAVE_DIALOG', 30)
            result = window.create_file_dialog(
                dialog_type,
                save_filename=default_name,
                file_types=('Executable (*.exe)', 'All files (*.*)')
            )
            if result:
                if isinstance(result, (list, tuple)) and len(result) > 0:
                    return os.path.normpath(result[0])
                elif isinstance(result, str):
                    return os.path.normpath(result)
        except Exception as e:
            print("Save file dialog error:", e)
        return ""

    def export_standalone_exe(self, target_dir: str, save_path: str, project_name: str, port: int) -> dict:
        """一键封包生成独立的单文件 EXE 原型演示程序"""
        if platform.system() != "Windows":
            return {"success": False, "message": "⚠️ 抱歉，生成单文件 EXE 功能依赖 Windows 底层原生编译器，目前该功能已被 Mac 系统屏蔽！请在 Windows 环境下打包。"}
            
        target_dir = os.path.normpath(target_dir.strip())
        if not os.path.exists(target_dir) or not os.path.isdir(target_dir):
            return {"success": False, "message": "静态文件目录不存在！"}

        index_file = os.path.join(target_dir, "index.html")
        if not os.path.exists(index_file):
            return {"success": False, "message": "所选目录中未包含 index.html 入口文件！"}

        if not save_path:
            return {"success": False, "message": "未指定导出保存路径！"}

        save_path = os.path.normpath(save_path.strip())
        if not save_path.lower().endswith(".exe"):
            save_path += ".exe"
        save_parent = os.path.dirname(os.path.abspath(save_path))
        if not os.path.isdir(save_parent):
            return {"success": False, "message": f"导出目录不存在:\n{save_parent}"}

        project_name = project_name.strip() or "原型演示"
        try:
            port = int(port)
        except Exception:
            port = 8080
        if not (1 <= port <= 65535):
            return {"success": False, "message": "端口号必须在 1-65535 之间！"}

        # 创建独立临时构建沙箱
        build_id = uuid.uuid4().hex[:8]
        build_tmp = os.path.join(tempfile.gettempdir(), f"miniserve_export_{build_id}")
        os.makedirs(build_tmp, exist_ok=True)

        try:
            # 1. 复制 bin 目录
            bin_target = os.path.join(build_tmp, "bin")
            os.makedirs(bin_target, exist_ok=True)
            miniserve_src = get_executable_path(BASE_PATH)
            if not miniserve_src or not os.path.exists(miniserve_src):
                return {"success": False, "message": "找不到 miniserve 内核可执行程序！"}
            shutil.copy2(miniserve_src, os.path.join(bin_target, os.path.basename(miniserve_src)))

            # 2. 复制静态文件目录为 site
            site_target = os.path.join(build_tmp, "site")
            shutil.copytree(
                target_dir,
                site_target,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns(".git", ".DS_Store", "Thumbs.db")
            )

            # 3. 复制图标
            ico_src = os.path.join(BASE_PATH, "gui", "logo.ico")
            if not os.path.exists(ico_src):
                ico_src = os.path.join(BASE_PATH, "logo.ico")
            ico_target = os.path.join(build_tmp, "logo.ico")
            if os.path.exists(ico_src):
                shutil.copy2(ico_src, ico_target)

            # 4. 把 bin 和 site 打包成资源 payload.zip
            import zipfile
            payload_zip = os.path.join(build_tmp, "payload.zip")
            with zipfile.ZipFile(payload_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
                for folder in ['bin', 'site']:
                    folder_path = os.path.join(build_tmp, folder)
                    for root, _, files in os.walk(folder_path):
                        for f in files:
                            abs_path = os.path.join(root, f)
                            rel_path = os.path.relpath(abs_path, build_tmp)
                            zf.write(abs_path, rel_path)

            # 5. 生成原生启动器 C# 源码
            cs_code = """
using System;
using System.IO;
using System.IO.Compression;
using System.Diagnostics;
using System.Reflection;
using System.Windows.Forms;
using System.Threading;
using System.Net;
using System.Net.Sockets;

namespace AirServeRunner {
    static class Program {
        static int GetAvailablePort(int startingPort) {
            int port = startingPort;
            while (port <= 65535) {
                try {
                    using (Socket socket = new Socket(AddressFamily.InterNetwork, SocketType.Stream, ProtocolType.Tcp)) {
                        socket.Bind(new IPEndPoint(IPAddress.Loopback, port));
                        return port;
                    }
                } catch {
                    port++;
                }
            }
            return startingPort;
        }

        static bool WaitForServer(Process proc, int port, int timeoutMs) {
            Stopwatch sw = Stopwatch.StartNew();
            while (sw.ElapsedMilliseconds < timeoutMs) {
                if (proc.HasExited) return false;
                try {
                    using (TcpClient client = new TcpClient()) {
                        IAsyncResult ar = client.BeginConnect(IPAddress.Loopback, port, null, null);
                        if (ar.AsyncWaitHandle.WaitOne(200)) {
                            client.EndConnect(ar);
                            return true;
                        }
                    }
                } catch {}
                Thread.Sleep(100);
            }
            return false;
        }

        [STAThread]
        static void Main() {
            string tempDir = Path.Combine(Path.GetTempPath(), "airserve_" + Guid.NewGuid().ToString().Substring(0, 8));
            Process miniserve = null;
            try {
                Directory.CreateDirectory(tempDir);
                string zipPath = Path.Combine(tempDir, "payload.zip");
                using (Stream stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip")) {
                    if (stream == null) throw new Exception("内置资源缺失");
                    using (FileStream fileStream = new FileStream(zipPath, FileMode.Create)) {
                        stream.CopyTo(fileStream);
                    }
                }
                
                ZipFile.ExtractToDirectory(zipPath, tempDir);
                try { File.Delete(zipPath); } catch {}
                
                int targetPort = GetAvailablePort(PORT_PLACEHOLDER);
                string miniservePath = Path.Combine(tempDir, "bin", "miniserve-win.exe");
                miniserve = Process.Start(new ProcessStartInfo {
                    FileName = miniservePath,
                    Arguments = "--interfaces 127.0.0.1 --index index.html --spa --port " + targetPort + " --header \\\"Cache-Control: no-cache, no-store, must-revalidate\\\" --header \\\"Pragma: no-cache\\\" --header \\\"Expires: 0\\\" site",
                    WorkingDirectory = tempDir,
                    WindowStyle = ProcessWindowStyle.Hidden,
                    CreateNoWindow = true
                });
                if (miniserve == null) throw new Exception("无法启动内置服务进程");
                if (!WaitForServer(miniserve, targetPort, 10000)) {
                    throw new Exception(miniserve.HasExited ? "内置服务进程异常退出" : "等待本地服务启动超时");
                }
                
                Process.Start(new ProcessStartInfo("http://127.0.0.1:" + targetPort + "/?t=" + DateTimeOffset.Now.ToUnixTimeSeconds()) { UseShellExecute = true });
                
                MessageBox.Show("【NAME_PLACEHOLDER】原型演示服务运行中！\\n\\n🌐 访问地址：http://127.0.0.1:" + targetPort + "\\n\\n提示：页面已在默认浏览器中打开。\\n点击【确定】退出并停止本地服务。", "AirServe", MessageBoxButtons.OK, MessageBoxIcon.Information);
            } catch (Exception ex) {
                MessageBox.Show("启动失败: " + ex.Message, "Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            } finally {
                try {
                    if (miniserve != null && !miniserve.HasExited) {
                        miniserve.Kill();
                        miniserve.WaitForExit(3000);
                    }
                } catch {}
                for (int i = 0; i < 5; i++) {
                    try {
                        if (Directory.Exists(tempDir)) {
                            Directory.Delete(tempDir, true);
                        }
                        break;
                    } catch {
                        Thread.Sleep(200);
                    }
                }
            }
        }
    }
}
"""
            clean_name = (
                project_name.replace('\\', '\\\\')
                .replace('"', '\\"')
                .replace('\r', '')
                .replace('\n', ' ')
            )
            cs_code = cs_code.replace("PORT_PLACEHOLDER", str(port))
            cs_code = cs_code.replace("NAME_PLACEHOLDER", clean_name)
            cs_path = os.path.join(build_tmp, "stub.cs")
            with open(cs_path, "w", encoding="utf-8-sig") as f:
                f.write(cs_code)
                
            # 6. 调用 Windows 系统自带的 csc.exe 编译为独立 EXE
            windir = os.environ.get("SystemRoot", r"C:\Windows")
            csc_path = os.path.join(windir, r"Microsoft.NET\Framework64\v4.0.30319\csc.exe")
            if not os.path.exists(csc_path):
                csc_path = os.path.join(windir, r"Microsoft.NET\Framework\v4.0.30319\csc.exe")
                
            if not os.path.exists(csc_path):
                return {"success": False, "message": "未找到系统的 C# 编译器 (csc.exe)，无法生成原生 EXE。"}
                
            compile_cmd = [
                csc_path,
                "/nologo",
                "/target:winexe",
                f"/out:{save_path}",
                "/reference:System.IO.Compression.FileSystem.dll",
                "/reference:System.Windows.Forms.dll",
                f"/resource:{payload_zip}",
                "/codepage:65001",
                "/optimize"
            ]
            if os.path.exists(ico_target):
                compile_cmd.append(f"/win32icon:{ico_target}")
            compile_cmd.append(cs_path)
            
            creationflags = subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            proc = subprocess.run(compile_cmd, cwd=build_tmp, capture_output=True, text=True, errors="ignore", creationflags=creationflags)
            if proc.returncode != 0:
                return {"success": False, "message": f"生成原生 EXE 失败:\\n{proc.stdout}\\n{proc.stderr}"}
            
            if not os.path.exists(save_path):
                return {"success": False, "message": "编译成功但未找到输出产物！"}

            # 7. 自动在 Windows 资源管理器中选中高亮生成的文件
            if platform.system() == "Windows":
                try:
                    subprocess.Popen(f'explorer /select,"{os.path.abspath(save_path)}"')
                except Exception:
                    pass

            return {
                "success": True,
                "message": f"纯净单文件 EXE 导出成功！",
                "output_path": save_path
            }

        except Exception as e:
            return {"success": False, "message": str(e)}
        finally:
            try:
                shutil.rmtree(build_tmp, ignore_errors=True)
            except Exception:
                pass

    @synchronized
    def delete_history_item(self, directory: str) -> dict:
        """删除指定的一条历史目录"""
        norm_dir = os.path.normpath(directory.strip())
        recent = self.config.get("recent_dirs", [])
        if norm_dir in recent:
            recent.remove(norm_dir)
        self.config["recent_dirs"] = recent
        save_config(self.config)
        return {"success": True, "recent_dirs": recent}

    @synchronized
    def clear_history(self) -> dict:
        """清空所有历史目录"""
        self.config["recent_dirs"] = []
        save_config(self.config)
        return {"success": True, "recent_dirs": []}

    def is_running(self) -> bool:
        """当前服务进程是否仍在运行"""
        return bool(self.server_process and self.server_process.poll() is None)

    @synchronized
    def start_server(self, target_dir: str, port: int, auto_port: bool) -> dict:
        """启动静态文件服务"""
        target_dir = os.path.normpath(target_dir.strip())
        if not os.path.exists(target_dir):
            return {"success": False, "message": f"目录不存在:\n{target_dir}", "still_running": self.is_running()}

        if not os.path.isdir(target_dir):
            return {"success": False, "message": f"所选路径不是有效文件夹:\n{target_dir}", "still_running": self.is_running()}

        # 检查目录下是否存在 index.html 入口文件
        index_file = os.path.join(target_dir, "index.html")
        if not os.path.exists(index_file):
            # 智能检测：是否在 dist 或 build 子目录下
            dist_index = os.path.join(target_dir, "dist", "index.html")
            build_index = os.path.join(target_dir, "build", "index.html")
            if os.path.exists(dist_index):
                return {
                    "success": False,
                    "message": "当前目录未包含 index.html，已自动为您定位到子目录 dist！请再次点击启动。",
                    "suggest_dir": os.path.normpath(os.path.join(target_dir, "dist")),
                    "still_running": self.is_running()
                }
            elif os.path.exists(build_index):
                return {
                    "success": False,
                    "message": "当前目录未包含 index.html，已自动为您定位到子目录 build！请再次点击启动。",
                    "suggest_dir": os.path.normpath(os.path.join(target_dir, "build")),
                    "still_running": self.is_running()
                }
            else:
                return {
                    "success": False,
                    "message": "所选文件夹内未找到 index.html 入口文件！请选择包含 index.html 的静态目录。",
                    "still_running": self.is_running()
                }

        try:
            port = int(port)
            if not (1 <= port <= 65535):
                return {"success": False, "message": "端口号必须在 1-65535 之间", "still_running": self.is_running()}
        except (ValueError, TypeError):
            return {"success": False, "message": "端口号必须为整数", "still_running": self.is_running()}
        requested_port = port

        exe_path = get_executable_path(BASE_PATH)
        if not exe_path:
            return {"success": False, "message": "找不到 bin 目录下的 miniserve 服务程序！", "still_running": self.is_running()}

        # 全部参数校验通过后再停止旧服务，避免切换失败时把正在运行的服务误杀
        if self.server_process:
            self.stop_server()
            # 稍作等待以确保操作系统释放 TCP 端口，避免重启时误判定端口占用并自增
            for _ in range(40):
                if is_port_available(port):
                    break
                time.sleep(0.05)

        port_switched = False
        if not is_port_available(port):
            if auto_port:
                next_port = find_available_port(port + 1)
                if next_port:
                    port = next_port
                    port_switched = True
                else:
                    return {"success": False, "message": f"端口 {port} 及后续端口均被占用", "still_running": self.is_running()}
            else:
                return {"success": False, "message": f"端口 {port} 已被占用，请更换端口", "still_running": self.is_running()}

        self.current_port = port

        try:
            cmd = [
                exe_path,
                "--interfaces", "127.0.0.1",
                "--index", "index.html",
                "--spa",
                "--port", str(port),
                "--header", "Cache-Control: no-cache, no-store, must-revalidate",
                "--header", "Pragma: no-cache",
                "--header", "Expires: 0",
                target_dir
            ]

            creationflags = 0
            if platform.system() == "Windows":
                creationflags = subprocess.CREATE_NO_WINDOW

            self.server_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=creationflags
            )

            # 异步消费子进程管道避免阻塞
            def drain(stream):
                try:
                    while stream and not stream.closed:
                        line = stream.readline()
                        if not line:
                            break
                except Exception:
                    pass

            threading.Thread(target=drain, args=(self.server_process.stdout,), daemon=True).start()
            threading.Thread(target=drain, args=(self.server_process.stderr,), daemon=True).start()

            # 等待 miniserve 真正监听端口后再判定成功并打开浏览器
            if not wait_for_server(self.server_process, port):
                exited = self.server_process.poll() is not None
                kill_process_tree(self.server_process)
                self.server_process = None
                return {
                    "success": False,
                    "message": "本地服务进程启动失败，请检查端口占用或安全软件拦截。" if exited else "本地服务启动超时，请稍后重试。",
                    "still_running": self.is_running()
                }

            # 记录历史目录（刷新磁盘配置避免覆盖其他改动）
            self.config = load_config()
            recent = self.config.get("recent_dirs", [])
            if target_dir in recent:
                recent.remove(target_dir)
            recent.insert(0, target_dir)
            self.config["recent_dirs"] = recent[:10]
            self.config["last_port"] = requested_port
            self.config["auto_port"] = auto_port
            save_config(self.config)

            # 自动在默认浏览器中打开页面
            self.open_browser(port)

            return {
                "success": True,
                "port": port,
                "port_switched": port_switched,
                "recent_dirs": self.config["recent_dirs"]
            }

        except Exception as e:
            return {"success": False, "message": str(e), "still_running": self.is_running()}

    @synchronized
    def stop_server(self) -> dict:
        """彻底停止静态文件服务并销毁子进程树"""
        if self.server_process:
            kill_process_tree(self.server_process)
            self.server_process = None
        return {"success": True}

    def open_browser(self, port: int = None):
        """在系统浏览器中打开当前服务"""
        p = port or self.current_port
        url = f"http://127.0.0.1:{p}/?t={int(time.time())}"
        webbrowser.open(url)


def kill_process_tree(proc):
    """跨平台强制终结进程树，防止后台残留孤儿进程"""
    if not proc:
        return
    try:
        pid = proc.pid
        if platform.system() == "Windows":
            # Windows 下递归强制杀死进程树 (/F 强制, /T 递归子进程)
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            )
            try:
                proc.wait(timeout=3.0)
            except Exception:
                pass
        else:
            proc.terminate()
            proc.wait(timeout=1.0)
    except Exception:
        try:
            proc.kill()
            proc.wait(timeout=2.0)
        except Exception:
            pass


def configure_window():
    """在 Windows 下为原生窗口设置 logo 图标并精准屏幕居中"""
    if platform.system() != "Windows":
        return

    import ctypes
    from ctypes import wintypes
    time.sleep(0.15)  # 等待窗口句柄创建完成
    try:
        user32 = ctypes.windll.user32
        # 显式声明 64 位句柄/指针类型，避免默认 c_int 截断 HWND/HICON
        user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
        user32.FindWindowW.restype = ctypes.c_void_p
        user32.LoadImageW.argtypes = [
            ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint,
            ctypes.c_int, ctypes.c_int, ctypes.c_uint
        ]
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
        user32.SendMessageW.restype = ctypes.c_ssize_t
        user32.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.RECT)]
        user32.GetWindowRect.restype = ctypes.c_int
        user32.GetSystemMetrics.argtypes = [ctypes.c_int]
        user32.GetSystemMetrics.restype = ctypes.c_int
        user32.SetWindowPos.argtypes = [
            ctypes.c_void_p, ctypes.c_void_p,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint
        ]
        user32.SetWindowPos.restype = ctypes.c_int

        hwnd = user32.FindWindowW(None, "AirServe")
        if hwnd:
            # 1. 设置原生 Logo 图标
            ico_path = os.path.abspath(os.path.join(BASE_PATH, "gui", "logo.ico"))
            if not os.path.exists(ico_path):
                ico_path = os.path.abspath(os.path.join(BASE_PATH, "logo.ico"))

            if os.path.exists(ico_path):
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x00000010
                WM_SETICON = 0x0080
                ICON_SMALL = 0
                ICON_BIG = 1

                h_icon_big = user32.LoadImageW(None, ico_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
                h_icon_small = user32.LoadImageW(None, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)

                if h_icon_big:
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, h_icon_big)
                if h_icon_small:
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, h_icon_small)

            # 2. 强化屏幕居中
            rect = wintypes.RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                win_width = rect.right - rect.left
                win_height = rect.bottom - rect.top
                screen_width = user32.GetSystemMetrics(0)   # SM_CXSCREEN
                screen_height = user32.GetSystemMetrics(1)  # SM_CYSCREEN
                pos_x = max(0, (screen_width - win_width) // 2)
                pos_y = max(0, (screen_height - win_height) // 2)
                # SWP_NOSIZE(1) | SWP_NOZORDER(4) | SWP_SHOWWINDOW(0x0040)
                user32.SetWindowPos(hwnd, 0, pos_x, pos_y, 0, 0, 0x0001 | 0x0004 | 0x0040)

    except Exception as e:
        print("Configure window error:", e)


_SINGLE_INSTANCE_MUTEX = None
_SINGLE_INSTANCE_SOCKET = None


def ensure_single_instance() -> bool:
    """
    单实例运行保护。
    若已有 AirServe 实例正在运行，自动唤醒并置顶已有窗口，并返回 False 退出当前多开进程。
    """
    global _SINGLE_INSTANCE_MUTEX, _SINGLE_INSTANCE_SOCKET

    if platform.system() == "Windows":
        try:
            import ctypes
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            user32 = ctypes.windll.user32
            kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
            kernel32.CreateMutexW.restype = ctypes.c_void_p
            user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
            user32.FindWindowW.restype = ctypes.c_void_p
            user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
            user32.SetForegroundWindow.argtypes = [ctypes.c_void_p]

            ERROR_ALREADY_EXISTS = 183
            mutex_name = "Local\\AirServe_SingleInstance_Mutex_Lock"
            mutex = kernel32.CreateMutexW(None, False, mutex_name)
            last_error = ctypes.get_last_error()

            if mutex and last_error == ERROR_ALREADY_EXISTS:
                # 已经有实例在运行，查找并置顶已有窗口
                hwnd = user32.FindWindowW(None, "AirServe")
                if hwnd:
                    # 9 = SW_RESTORE (恢复最小化/后台窗口并激活)
                    user32.ShowWindow(hwnd, 9)
                    user32.SetForegroundWindow(hwnd)
                return False

            if not mutex:
                return True

            _SINGLE_INSTANCE_MUTEX = mutex
            return True
        except Exception:
            return True
    else:
        # macOS / Linux 平台通过本地端口锁进行单例互斥
        try:
            _SINGLE_INSTANCE_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            _SINGLE_INSTANCE_SOCKET.bind(("127.0.0.1", 49199))
            return True
        except Exception:
            return False


def bind_native_drop(window):
    """绑定 pywebview 原生 drop 事件，把拖入文件/目录的真实路径回传给前端"""
    def on_loaded():
        try:
            from webview.dom import DOMEventHandler
            target = window.dom.get_element(".card-config")
            if not target:
                return

            def on_drop(event):
                try:
                    files = (event.get("dataTransfer") or {}).get("files") or []
                    path = next((f.get("pywebviewFullPath") for f in files if f.get("pywebviewFullPath")), None)
                    if path:
                        window.evaluate_js(f"window.onNativeDrop && window.onNativeDrop({json.dumps(path)})")
                except Exception as e:
                    print("Native drop handler error:", e)

            target.on("drop", DOMEventHandler(on_drop, prevent_default=True))
        except Exception as e:
            print("Bind drop handler error:", e)

    try:
        window.events.loaded += on_loaded
    except Exception as e:
        print("Bind drop event error:", e)


def main():
    import atexit
    window_holder = {}
    api = Api(window_holder)
    html_path = os.path.join(BASE_PATH, "gui", "index.html")

    # 注册程序退出钩子，确保任意异常退出均能销毁 miniserve 进程
    atexit.register(api.stop_server)

    # 预计算屏幕居中坐标
    win_w = 590
    win_h = 488
    init_x = None
    init_y = None
    if platform.system() == "Windows":
        try:
            import ctypes
            sw = ctypes.windll.user32.GetSystemMetrics(0)
            sh = ctypes.windll.user32.GetSystemMetrics(1)
            init_x = max(0, (sw - win_w) // 2)
            init_y = max(0, (sh - win_h) // 2)
        except Exception:
            pass

    window = webview.create_window(
        title="AirServe",
        url=html_path,
        js_api=api,
        width=win_w,
        height=win_h,
        x=init_x,
        y=init_y,
        resizable=False,
        text_select=False
    )
    window_holder["window"] = window

    def on_closing():
        api.stop_server()

    def on_shown():
        # 后台线程设置窗口原生图标与二次居中校验
        threading.Thread(target=configure_window, daemon=True).start()

    window.events.closing += on_closing
    window.events.closed += on_closing
    bind_native_drop(window)
    webview.start(func=on_shown, debug=False)


if __name__ == "__main__":
    if not ensure_single_instance():
        sys.exit(0)

    try:
        main()
    except Exception as e:
        import traceback
        try:
            crash_path = os.path.join(tempfile.gettempdir(), "airserve_crash.log")
            with open(crash_path, "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        except Exception:
            pass


