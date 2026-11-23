<div align="center">

  <img src="gui/logo.png" alt="AirServe Logo" width="96" height="96" style="border-radius: 22px; margin-bottom: 12px;" />

  # AirServe

  **A lightweight local static web server with one-click portable EXE export**

  *Zero-config · Auto port selection · SPA routing · Single-file delivery*

  <p align="center">
    <a href="https://github.com/Bing-b/AirServerApp/releases"><img src="https://img.shields.io/badge/Platform-Windows-007AFF?style=flat-square" alt="Platform"></a>
    <a href="https://github.com/svenstaro/miniserve"><img src="https://img.shields.io/badge/Core-Miniserve%20(Rust)-DEA584?style=flat-square&logo=rust" alt="Miniserve"></a>
    <a href="https://pywebview.flowrl.com/"><img src="https://img.shields.io/badge/GUI-PyWebView%205.0-34C759?style=flat-square" alt="GUI"></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-orange?style=flat-square" alt="License"></a>
  </p>

  <p align="center">
    <a href="./README.zh-CN.md">中文</a> · English
  </p>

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

```cmd
build_win.bat
```
Output: `dist/AirServe.exe` — portable, no installation required.

---

## License

This project is open-sourced under the [MIT License](LICENSE).
