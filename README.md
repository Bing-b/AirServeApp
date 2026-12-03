<div align="center">

  <img src="gui/logo.png" alt="AirServe Logo" width="96" height="96" style="border-radius: 22px; margin-bottom: 12px;" />

  # AirServe

  **把一个前端项目打包成单个 exe，发给客户双击就能看。**

  *客户电脑不用装 Node · 不用教解压 zip · 不怕端口冲突 · 关闭即停*

  <p align="center">
    <a href="https://github.com/Bing-b/AirServeApp/releases"><img src="https://img.shields.io/badge/下载-Windows%20exe-007AFF?style=flat-square" alt="Platform"></a>
    <a href="https://github.com/svenstaro/miniserve"><img src="https://img.shields.io/badge/内核-Miniserve%20(Rust)-DEA584?style=flat-square&logo=rust" alt="Miniserve"></a>
    <a href="https://pywebview.flowrl.com/"><img src="https://img.shields.io/badge/GUI-PyWebView%205.0-34C759?style=flat-square" alt="GUI"></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-orange?style=flat-square" alt="License"></a>
  </p>

</div>

---

## 你会遇到的问题

**场景一：给客户演示前端**

```text
你:  "这是做好的页面，解压后双击 index.html"
客户: "打不开啊 / 什么跨域错误 / 页面空白"
你:  "……要先起个本地服务"
客户: "什么是本地服务？"
```

**场景二：给领导看原型**

```text
你:  "装个 Node，然后 npx serve dist"
领导: "我不会装"
```

**场景三：zip 发过去**

```text
你:  "解压后进 dist 文件夹再双击 index.html"
对方: 解压到了 dist/dist/ 里面 / 找不到入口 / 直接双击报 CORS
```

**AirServe 的做法：**

```text
选文件夹 → 点「导出独立 EXE」→ 得到一个 exe
发给客户 → 双击打开网页 → 关掉窗口就结束
```

对方电脑**不需要装任何东西**：不用 Node、不用 Python、不用浏览器插件。单文件、免安装、不留后台进程。

---

## 应用预览

<div align="center">
  <img src="airServer.png" alt="AirServe 软件界面截图" width="480" style="border-radius: 12px; box-shadow: 0 16px 40px rgba(0, 0, 0, 0.15); margin: 16px 0;" />
</div>

---

## 它还能做这些

| 功能 | 说明 |
| :--- | :--- |
| **一键导出单文件 EXE** | 原生 C# 动态编译，把整个静态项目封成一个独立 exe。**导出端和接收端双向零依赖**，对方双击即用。 |
| **开箱即用静态服务** | 拖入含 `index.html` 的目录，秒级拉起本地 HTTP 服务，自动打开浏览器。 |
| **自动避让端口** | 指定端口被占用时，工具本体与导出的 exe **都会自动递增找空闲端口**，告别「启动假死」。 |
| **SPA 路由原生支持** | 默认启用 `--spa` 回退与禁缓存头，Vue Router / React Router 直接可用。 |
| **轻量非 Electron** | 内核是 Rust 写的 [Miniserve](https://github.com/svenstaro/miniserve)，界面用系统原生 WebView，体积与内存都小。 |
| **入口智能定位** | 误选项目根目录时，自动探测 `dist/` 或 `build/` 里的 `index.html`。 |
| **历史目录记忆** | 记住常开目录，可快捷切换、单独清理。 |
| **干净退出** | 关窗时递归结束子进程，不留后台端口残留。 |

---

## 典型工作流

<div align="center">
  <img src="workflow.png" alt="AirServe 原型交付工作流" width="700" style="border-radius: 12px; margin: 16px 0;" />
</div>

1. **选目录** —— 选 `dist/` 或 `build/` 这类包含 `index.html` 的文件夹；
2. **导出** —— 点「导出独立 EXE」，得到一个便携单文件；
3. **交付** —— 把 exe 发给客户/领导，对方双击即可体验，关闭窗口即停止。

---

## 获取与运行

### 方式一：直接下载（推荐，免安装）

前往 [Releases 页面](https://github.com/Bing-b/AirServeApp/releases) 下载最新版：

- **Windows**：下载 `AirServe.exe`，双击即用。

---

### 方式二：从源码运行（开发者）

1. **克隆代码**：
   ```bash
   git clone https://github.com/Bing-b/AirServeApp.git
   cd AirServeApp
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

Windows 一键全量打包脚本：

```cmd
build_win.bat
```

构建产物位于 `dist/AirServe.exe`，免安装直接运行。

---

## 技术说明

- **服务内核**：[Miniserve](https://github.com/svenstaro/miniserve)（Rust），来自 `bin/miniserve-win.exe`，未随仓库分发，首次运行或构建时获取。
- **界面**：PyWebView 5.0 调用系统 WebView，不打包 Chromium。
- **EXE 导出**：调用系统自带的 C# 编译器（.NET Framework），因此导出的 exe 无需预装运行时。

---

## 开源许可证

本项目基于 [MIT License](LICENSE) 开源发布。
