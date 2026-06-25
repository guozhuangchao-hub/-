"""
抖音/TikTok 视频下载器 — Windows 桌面版
基于 yt-dlp，tkinter 图形界面
"""
import os
import sys
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

# ── 配置 ──────────────────────────────────────
APP_NAME = "抖音下载器"
VERSION = "1.0.0"
DEFAULT_OUTPUT = str(Path.home() / "Downloads" / "抖音视频")


# ── yt-dlp 检测与安装 ──────────────────────────

def find_ytdlp() -> str | None:
    """寻找系统已安装的 yt-dlp"""
    candidates = ["yt-dlp", "yt-dlp.exe"]
    for cmd in candidates:
        try:
            r = subprocess.run([cmd, "--version"], capture_output=True, text=True, timeout=5)
            if r.returncode == 0:
                return cmd
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    # pip 安装的 python 模块
    try:
        import yt_dlp
        return "yt-dlp"
    except ImportError:
        return None


def ensure_ytdlp(parent) -> bool:
    """确保 yt-dlp 可用，不可用时引导安装"""
    if find_ytdlp():
        return True
    
    ret = messagebox.askyesno(
        "需要安装 yt-dlp",
        "本工具依赖 yt-dlp 下载视频，是否立即安装？\n"
        "(需要网络连接，自动通过 pip 安装)"
    )
    if not ret:
        return False
    
    win = tk.Toplevel(parent)
    win.title("安装中")
    win.geometry("400x100")
    win.resizable(False, False)
    ttk.Label(win, text="正在安装 yt-dlp...").pack(pady=20)
    progress = ttk.Progressbar(win, mode="indeterminate")
    progress.pack(pady=10, padx=20, fill="x")
    progress.start()
    
    def install():
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pip", "install", "yt-dlp", "--quiet"],
                capture_output=True, text=True, timeout=120
            )
            if r.returncode == 0:
                win.destroy()
                messagebox.showinfo("安装成功", "yt-dlp 安装完成，可以开始使用了！")
            else:
                win.destroy()
                messagebox.showerror("安装失败", f"pip 安装失败：{r.stderr[:200]}")
        except subprocess.TimeoutExpired:
            win.destroy()
            messagebox.showerror("安装超时", "安装超时，请手动运行：\npip install yt-dlp")
    
    threading.Thread(target=install, daemon=True).start()
    return False


# ── 主界面 ────────────────────────────────────

class DouyinDownloader:
    def __init__(self):
        self.win = tk.Tk()
        self.win.title(f"{APP_NAME} v{VERSION}")
        self.win.geometry("600x280")
        self.win.minsize(500, 250)
        
        # 尝试设置图标（如果有）
        try:
            self.win.iconbitmap(default=os.path.join(os.path.dirname(__file__), "icon.ico"))
        except Exception:
            pass
        
        self._build_ui()
        self._running = False
    
    def _build_ui(self):
        # ── 链接输入 ──
        row1 = ttk.Frame(self.win, padding=(12, 12, 12, 4))
        row1.pack(fill="x")
        
        ttk.Label(row1, text="抖音/TikTok 链接：", font=("", 10)).pack(side="left")
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(row1, textvariable=self.url_var, font=("", 10))
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.url_entry.focus()
        # 粘贴快捷键
        self.url_entry.bind("<Control-v>", lambda e: self.win.after(50, self._on_paste))
        
        # ── 输出路径 ──
        row2 = ttk.Frame(self.win, padding=(12, 4, 12, 4))
        row2.pack(fill="x")
        
        ttk.Label(row2, text="保存到：", font=("", 10)).pack(side="left")
        self.path_var = tk.StringVar(value=DEFAULT_OUTPUT)
        self.path_entry = ttk.Entry(row2, textvariable=self.path_var, font=("", 10))
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(8, 4))
        ttk.Button(row2, text="浏览", command=self._browse_path, width=8).pack(side="left")
        
        # ── 下载按钮 & 状态 ──
        row3 = ttk.Frame(self.win, padding=(12, 8, 12, 4))
        row3.pack(fill="x")
        
        self.dl_btn = ttk.Button(row3, text="⬇  下载", command=self._start_download)
        self.dl_btn.pack(side="left", padx=(0, 12))
        
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(row3, textvariable=self.status_var, font=("", 9), foreground="#666").pack(side="left")
        
        # ── 日志输出 ──
        row4 = ttk.Frame(self.win, padding=(12, 4, 12, 12))
        row4.pack(fill="both", expand=True)
        
        self.log = tk.Text(row4, height=6, wrap="word", font=("Consolas", 9), bg="#1e1e1e", fg="#cccccc")
        self.log.pack(fill="both", expand=True)
        
        scroll = ttk.Scrollbar(self.log, command=self.log.yview)
        scroll.pack(side="right", fill="y")
        self.log.configure(yscrollcommand=scroll.set)
        
        # ── 绑定回车 ──
        self.win.bind("<Return>", lambda e: self._start_download())
    
    def _browse_path(self):
        path = filedialog.askdirectory(title="选择保存目录")
        if path:
            self.path_var.set(path)
    
    def _on_paste(self):
        """粘贴后自动清理链接文字中的多余内容"""
        raw = self.url_var.get().strip()
        # 提取链接
        import re
        urls = re.findall(r'https?://[^\s]+', raw)
        if urls:
            self.url_var.set(urls[0])
    
    def _log(self, msg):
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.win.update_idletasks()
    
    def _set_status(self, text, color="#666"):
        self.status_var.set(text)
        self.win.update_idletasks()
    
    def _set_ui_enabled(self, enabled):
        state = "normal" if enabled else "disabled"
        self.url_entry.configure(state=state)
        self.path_entry.configure(state=state)
        self.dl_btn.configure(state=state)
        self._running = not enabled
    
    def _start_download(self):
        if self._running:
            return
        
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("提示", "请先粘贴抖音/TikTok 链接")
            return
        
        # 清理粘贴内容（只保留第一个链接）
        import re
        urls = re.findall(r'https?://[^\s]+', url)
        if not urls:
            messagebox.showwarning("提示", "未识别到有效链接")
            return
        url = urls[0]
        self.url_var.set(url)
        
        output_dir = self.path_var.get().strip()
        if not output_dir:
            output_dir = DEFAULT_OUTPUT
        
        # 检查 yt-dlp
        if not ensure_ytdlp(self.win):
            return
        
        self._set_ui_enabled(False)
        self.log.delete("1.0", "end")
        self._log(f"链接: {url}")
        self._log(f"保存到: {output_dir}")
        self._log("正在下载...")
        self._set_status("下载中...", "#0078d4")
        
        threading.Thread(target=self._download, args=(url, output_dir), daemon=True).start()
    
    def _download(self, url: str, output_dir: str):
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # 尝试从 Chrome 获取 cookies
            cookie_args = []
            chrome_default = Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "User Data" / "Default"
            chrome_profile1 = Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "User Data" / "Profile 1"
            
            if chrome_profile1.exists():
                cookie_args = ["--cookies-from-browser", "chrome:Profile 1"]
            elif chrome_default.exists():
                cookie_args = ["--cookies-from-browser", "chrome:Default"]
            
            cmd = [
                "yt-dlp",
                *cookie_args,
                "-f", "bv*+ba/best",
                "-o", os.path.join(output_dir, "%(title)s.%(ext)s"),
                "--newline",
                url
            ]
            
            # 不用 cookie 时的提示
            if not cookie_args:
                self._log("(未找到 Chrome cookies，部分视频可能需要登录)")
            
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            
            success = False
            for line in iter(proc.stdout.readline, ""):
                if not line:
                    break
                line = line.rstrip()
                self._log(line)
                # 提取进度
                if "%" in line:
                    try:
                        pct = line.split("%")[0].split()[-1]
                        self._set_status(f"下载中... {pct}%", "#0078d4")
                    except:
                        pass
                # 检测成功
                if "[download] 100%" in line or "[Merger]" in line:
                    success = True
                if "[ExtractAudio]" in line:
                    success = True
            
            proc.wait()
            
            if proc.returncode == 0:
                self._log("")
                self._log("✅ 下载完成！")
                
                # 显示文件大小
                files = sorted(Path(output_dir).iterdir(), key=lambda f: f.stat().st_mtime, reverse=True)
                if files:
                    newest = files[0]
                    size_mb = newest.stat().st_size / 1048576
                    self._log(f"📁 {newest.name} ({size_mb:.1f} MB)")
                    self._log(f"📂 {output_dir}")
                
                self._set_status("✅ 下载完成", "#107c10")
            else:
                self._set_status("❌ 下载失败", "#d32f2f")
                self._log(f"\n⚠️  退出码: {proc.returncode}")
                self._log("可能原因：链接无效 / 需要登录 / 网络问题")
        
        except FileNotFoundError:
            self._set_status("❌ 未找到 yt-dlp", "#d32f2f")
            self._log("错误：未找到 yt-dlp，请运行 pip install yt-dlp")
        except Exception as e:
            self._set_status("❌ 出错", "#d32f2f")
            self._log(f"错误: {e}")
        finally:
            self._set_ui_enabled(True)


# ── 入口 ──────────────────────────────────────

def main():
    app = DouyinDownloader()
    app.win.mainloop()


if __name__ == "__main__":
    main()
