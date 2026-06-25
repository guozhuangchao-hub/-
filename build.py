# 打包脚本 — 构建 douyin-dl 安装包
# 用法: python build.py
# 输出: dist/ 目录下的安装包

import os
import sys
import shutil
import subprocess
import platform

APP_NAME = "抖音下载器"
VERSION = "1.0.0"
BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(BUILD_DIR, "dist")

def clean():
    for d in ["build", "dist", "__pycache__"]:
        path = os.path.join(BUILD_DIR, d)
        if os.path.exists(path):
            shutil.rmtree(path)
            print(f"  cleaned: {d}")

def build_exe():
    """用 PyInstaller 打包成单个 exe"""
    print(f"▶ 打包 {APP_NAME} v{VERSION} → single exe")
    
    spec_path = os.path.join(BUILD_DIR, "douyin_dl_gui.spec")
    
    # --onefile = 单个 exe
    # --windowed = 无控制台窗口（GUI 程序）
    # --name = exe 文件名
    # --icon = 可选图标
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "抖音下载器",
        "--add-data", f"douyin_dl_gui.py{';' if platform.system() == 'Windows' else ':'}.",
        "douyin_dl_gui.py",
        "--noconfirm",
        "--clean",
    ]
    
    # 如果有图标
    icon_path = os.path.join(BUILD_DIR, "icon.ico")
    if os.path.exists(icon_path):
        cmd.extend(["--icon", icon_path])
    
    r = subprocess.run(cmd, cwd=BUILD_DIR, capture_output=True, text=True)
    if r.returncode != 0:
        print("❌ PyInstaller 打包失败:")
        print(r.stderr[-1000:] if r.stderr else r.stdout[-1000:])
        return False
    
    print("✓ 打包成功")
    return True

def build_nsis_installer():
    """生成 NSIS 安装脚本（可选，需要 NSIS 编译）"""
    nsi_content = f"""\
; 抖音下载器 — NSIS 安装脚本
; 编译: makensis install.nsi

Unicode True
Name "{APP_NAME} v{VERSION}"
OutFile "抖音下载器_v{VERSION}_安装包.exe"
InstallDir "$PROGRAMFILES64\\{APP_NAME}"
RequestExecutionLevel admin

Section "安装"
  SetOutPath "$INSTDIR"
  File "dist\\{APP_NAME}.exe"
  CreateShortCut "$DESKTOP\\{APP_NAME}.lnk" "$INSTDIR\\{APP_NAME}.exe"
  CreateDirectory "$SMPROGRAMS\\{APP_NAME}"
  CreateShortCut "$SMPROGRAMS\\{APP_NAME}\\{APP_NAME}.lnk" "$INSTDIR\\{APP_NAME}.exe"
  CreateShortCut "$SMPROGRAMS\\{APP_NAME}\\卸载.lnk" "$INSTDIR\\uninstall.exe"

  ; 写卸载信息
  WriteUninstaller "$INSTDIR\\uninstall.exe"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{APP_NAME}" "DisplayName" "{APP_NAME}"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{APP_NAME}" "UninstallString" "$INSTDIR\\uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\\{APP_NAME}.exe"
  Delete "$INSTDIR\\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\\{APP_NAME}.lnk"
  RMDir /r "$SMPROGRAMS\\{APP_NAME}"
  DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{APP_NAME}"
SectionEnd
"""
    nsi_path = os.path.join(BUILD_DIR, "install.nsi")
    with open(nsi_path, "w", encoding="utf-8") as f:
        f.write(nsi_content)
    print(f"✓ NSIS 脚本已生成: {nsi_path}")
    print("  安装 makensis 后运行: makensis install.nsi")
    return nsi_path

def main():
    print(f"{'='*50}")
    print(f"  {APP_NAME} v{VERSION}  构建脚本")
    print(f"  平台: {platform.system()} {platform.machine()}")
    print(f"{'='*50}")
    print()
    
    # 1. 清理
    print("[1/3] 清理旧构建...")
    clean()
    
    # 2. 打包 exe
    print("[2/3] 打包可执行文件...")
    if not build_exe():
        sys.exit(1)
    
    # 3. 生成安装脚本
    print("[3/3] 生成安装脚本...")
    nsi_path = build_nsis_installer()
    
    print()
    print(f"{'='*50}")
    print(f"  ✓ 构建完成!")
    print(f"  📦 单 exe: dist/{APP_NAME}.exe")
    print(f"  📦 安装包: 运行 makensis {os.path.basename(nsi_path)} 编译")
    print()
    print(f"  发布清单:")
    print(f"    1. dist/{APP_NAME}.exe      — 免安装绿色版（双击即用）")
    print(f"    2. install.bat              — 一键安装脚本（自动装依赖）")
    print(f"    3. douyin_dl_gui.py         — Python 源码（供审查）")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
