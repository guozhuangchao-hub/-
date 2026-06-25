# 抖音下载器 (Douyin Downloader) — Windows 桌面版

一键粘贴链接 → 下载视频到本地。支持抖音短链接、长链接、TikTok。

## 截图预览

（界面简陋但能用：上方链接输入框 + 路径选择 + 下载按钮 + 日志窗口）

## 使用方式

### 方案 A：绿色免安装（推荐）

1. 下载 `抖音下载器.exe`
2. 双击运行
3. 粘贴抖音链接 → 点击下载

> 首次运行会自动安装 yt-dlp（视频下载引擎），等待几秒即可。

### 方案 B：源码安装

适用于想自己检查代码或已有 Python 环境的用户。

1. 下载 `douyin_dl_gui.py` + `install.bat`
2. 双击 `install.bat`
3. 自动检测 Python、安装 yt-dlp、启动界面

## 功能

- ✅ 粘贴抖音/TikTok 链接自动下载
- ✅ 自动选择最佳清晰度（1080p/720p）
- ✅ 自定义保存路径
- ✅ 实时日志输出（显示下载进度）
- ✅ 自动从 Chrome 获取登录 cookie（无需手动导出）
- ✅ 无需登录即可下载公开视频

## 系统要求

- **系统：** Windows 10 / Windows 11 (x64)
- **依赖：** 自动安装（Python 3 + yt-dlp），也可手动装 `pip install yt-dlp`

## 常见问题

**下载失败提示 "Fresh cookies needed"？**
视频作者设置了需登录观看。先在你的浏览器登录抖音，再运行本工具即可（会自动读取 Chrome cookie）。

**下载速度慢？**
链接被限速。可以粘贴到手机浏览器用抖音 App 打开。

**能下载 TikTok 吗？**
可以。直接粘贴 TikTok 链接即可，自动识别。

## 构建说明

用 PyInstaller 自行打包：

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "抖音下载器" douyin_dl_gui.py
```
