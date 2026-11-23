<div align="center">

  <img src="gui/logo.png" alt="AirServe Logo" width="96" height="96" style="border-radius: 22px; margin-bottom: 12px;" />

  # AirServe

  **轻量本地静态 Web 服务器，支持一键导出单文件便携 EXE**

  *免配置即开即用 · 自动避让可用端口 · SPA 路由支持 · 单文件免安装交付*

  <p align="center">
    <a href="https://github.com/Bing-b/AirServerApp/releases"><img src="https://img.shields.io/badge/Platform-Windows-007AFF?style=flat-square" alt="Platform"></a>
    <a href="https://github.com/svenstaro/miniserve"><img src="https://img.shields.io/badge/Core-Miniserve%20(Rust)-DEA584?style=flat-square&logo=rust" alt="Miniserve"></a>
    <a href="https://pywebview.flowrl.com/"><img src="https://img.shields.io/badge/GUI-PyWebView%205.0-34C759?style=flat-square" alt="GUI"></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-orange?style=flat-square" alt="License"></a>
  </p>

  <p align="center">
    <a href="#中文介绍">中文</a> · <a href="#english">English</a>
  </p>

</div>

---

<a id="中文介绍"></a>

## 应用预览

<div align="center">
  <img src="airServer.png" alt="AirServe 软件界面截图" width="480" style="border-radius: 12px; box-shadow: 0 16px 40px rgba(0, 0, 0, 0.15); margin: 16px 0;" />
</div>

---

## 为什么需要 AirServe？

在日常开发、原型演示或给客户交付前端页面时，常常遇到这些麻烦：

- **客户电脑缺少环境**：非技术人员或客户电脑通常没有 Node.js、Python 或 Nginx，无法直接启动本地服务。
- **浏览器直接打开报错**：直接双击 `index.html` 受限于浏览器安全策略，容易触发跨域（CORS）报错或 SPA 路由 404。
- **散装文件传输繁琐**：打包成 zip 发送，对方容易漏解压、找不到入口文件或解压路径错乱。
- **命令行起服务体验不便**：终端工具容易遭遇端口占用冲突，且关闭窗口后后台进程容易残留。

**AirServe 兼具两种使用场景**：
1. **日常自用**：拖入静态网页目录，自动寻找可用端口，一键拉起 Web 服务；
2. **对外交付**：一键将整个前端项目打包为单文件 `.exe`，发给客户直接双击就能看，无需安装任何软件。

---

## 核心特性

| 功能特性 | 说明 |
| :--- | :--- |
| **开箱即用静态服务** | 选择或拖入包含 `index.html` 的目录，秒级启动本地 HTTP 服务。 |
| **一键导出单文件 EXE** | 采用原生 C# 动态编译技术，将整个静态项目封包成独立的 `.exe`。**导出端与接收端实现"双向零依赖"**（无需预装 Python 或打包工具），接收方双击直达网页，关闭即销毁。 |
| **自动避让可用端口** | 自由指定端口；若遇端口占用，工具本体与导出的演示包**均会自动递增寻找空闲端口**，永远告别端口冲突或启动假死。 |
| **SPA 单页应用原生支持** | 默认启用单页应用路由回退 (`--spa`) 与防缓存请求头，完美适配 Vue Router / React Router。 |
| **轻量高效，非 Electron** | 服务内核基于 Rust 构建的 [Miniserve](https://github.com/svenstaro/miniserve)，界面调用系统原生 WebView，拒绝臃肿体积与高内存占用。 |
| **入口文件智能定位** | 误选项目根目录时，自动探测并定位 `dist/` 或 `build/` 子目录下的 `index.html`。 |
| **历史目录记忆与管理** | 自动记录常用目录，支持快捷切换选择与历史记录单独清理。 |
| **干净退出无后台残留** | 退出窗口时自动递归销毁关联子进程，不占用后台端口和系统资源。 |

---

## 典型场景：原型交付工作流

<div align="center">
  <img src="workflow.png" alt="AirServe 原型交付工作流" width="700" style="border-radius: 12px; margin: 16px 0;" />
</div>

1. **选择目录**：选择包含前端构建产物（如 `dist/`）的文件夹；
2. **一键导出**：点击 **"导出独立 EXE"**，生成一个便携单文件；
3. **分发演示**：将单个 `.exe` 发送给客户或领导，对方双击即可体验，关闭窗口即停止，干净省心。

---

## 获取与运行

### 方式一：直接下载运行（推荐，免安装）

直接前往 [Releases 页面](https://github.com/Bing-b/AirServerApp/releases) 下载最新发行版：
- **Windows**：下载 `AirServe.exe`，免安装直接运行。

---

### 方式二：从源码运行（开发者）

如果你想进行二次开发或本地调试：

1. **克隆代码**：
   ```bash
   git clone https://github.com/Bing-b/AirServerApp.git
   cd AirServerApp
   ```

2. **安装 Python 依赖**：
   ```bash
   pip install -r requirements.txt
   ```

3. **启动应用**：
   ```bash
   python main.py
   ```

---

## 本地构建打包

项目内置了 Windows 一键全量打包脚本：

### Windows (.exe)
```cmd
build_win.bat
```
构建产物位于 `dist/AirServe.exe`，免安装直接运行。

---

## 开源许可证

本项目基于 [MIT License](LICENSE) 开源发布。

---

<a id="english"></a>

<div align="center">

# AirServe

**A lightweight local static web server with one-click portable EXE export**

*Zero-config · Auto port selection · SPA routing · Single-file delivery*

</div>

---

## Preview

<div align="center">
  <img src="airServer.png" alt="AirServe Screenshot" width="480" style="border-radius: 12px; box-shadow: 0 16px 40px rgba(0, 0, 0, 0.15); margin: 16px 0;" />
</div>

---

## Why AirServe?

When delivering frontend demos or prototypes to clients, developers often run into these problems:

- **No runtime on client machines**: Non-technical users rarely have Node.js, Python, or Nginx installed — starting a local server is impossible for them.
- **Browser blocks direct file open**: Opening `index.html` directly triggers CORS errors or SPA route 404s due to browser security restrictions.
- **Zip delivery is messy**: Clients frequently mis-extract archives, lose the entry file, or get confused by folder structures.
- **CLI servers are fragile**: Port conflicts and leftover background processes are common pain points with terminal-based tools.

**AirServe covers two key workflows**:
1. **Personal use**: Drag in any static site folder, auto-find an available port, and launch an HTTP server instantly.
2. **Client delivery**: Export the entire frontend project as a single self-contained `.exe` — the recipient just double-clicks it, no installation required.

---

## Features

| Feature | Description |
| :--- | :--- |
| **Instant static server** | Pick or drag a folder with `index.html` — the HTTP server starts in seconds. |
| **One-click EXE export** | Uses native C# dynamic compilation to bundle the entire static project into a standalone `.exe`. **Zero dependencies on both sides** — no Python or build tools needed on the recipient's machine. Double-click to view, close to stop. |
| **Auto port selection** | Set any port you like; if it's occupied, both the app and the exported demo package **auto-increment to find a free port** — no more port conflicts or silent startup failures. |
| **Native SPA support** | SPA fallback routing (`--spa`) and no-cache headers enabled by default, fully compatible with Vue Router and React Router. |
| **Lightweight, not Electron** | Powered by [Miniserve](https://github.com/svenstaro/miniserve) (Rust) as the server core, with a native WebView UI — tiny binary, minimal memory footprint. |
| **Smart entry detection** | If you accidentally select the project root, the app auto-detects `index.html` inside `dist/` or `build/`. |
| **Directory history** | Remembers your recently used folders for quick switching and individual history cleanup. |
| **Clean exit** | On close, all child processes are recursively terminated — no background port leaks. |

---

## Typical Workflow: Prototype Delivery

<div align="center">
  <img src="workflow.png" alt="AirServe Workflow" width="700" style="border-radius: 12px; margin: 16px 0;" />
</div>

1. **Select folder**: Choose the folder containing your built frontend (e.g. `dist/`).
2. **Export**: Click **"Export Standalone EXE"** to generate a single portable file.
3. **Deliver**: Send the `.exe` to your client or manager — they double-click to view, close to stop. Done.

---

## Download & Run

### Option 1: Download pre-built binary (recommended)

Go to the [Releases page](https://github.com/Bing-b/AirServerApp/releases) and download the latest version:
- **Windows**: Download `AirServe.exe` — no installation needed, just run it.

---

### Option 2: Run from source (developers)

1. **Clone the repo**:
   ```bash
   git clone https://github.com/Bing-b/AirServerApp.git
   cd AirServerApp
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the app**:
   ```bash
   python main.py
   ```

---

## Build from Source

The project includes a one-click Windows build script:

### Windows (.exe)
```cmd
build_win.bat
```
Output: `dist/AirServe.exe` — portable, no installation required.

---

## License

This project is open-sourced under the [MIT License](LICENSE).
