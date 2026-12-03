# AirServe v1.1.0

把前端项目打包成单个 exe，发给客户双击就能看。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows x64 | `AirServe.exe` | 免安装，双击运行 |

> 下载后如提示「Windows 已保护你的电脑」，点「更多信息」→「仍要运行」。
> 这是未做代码签名的正常提示，不是病毒。

## 本次更新

### 新增

- **导出 EXE 支持自动端口避让**：目标端口被占用时自动递增，不再启动失败
- **入口智能定位**：误选项目根目录时自动探测 `dist/`、`build/` 下的 `index.html`
- **目录历史**：记住最近使用的文件夹，支持快捷切换与单项清理

### 优化

- 关闭窗口时递归结束子进程，不再残留后台端口占用
- SPA 回退路由默认启用 `--spa`，Vue Router / React Router 直接可用
- 界面改用系统原生 WebView，去掉 Chromium 依赖，体积与内存显著下降

### 修复

- 修复目录历史下拉框被运行状态卡片遮挡的问题
- 修复中文路径下启动异常

## 使用方式

1. 双击 `AirServe.exe` 打开
2. 选择或拖入包含 `index.html` 的目录（如 `dist/`）
3. 直接访问，或点击 **导出独立 EXE** 生成可分发的单文件

导出后的 exe **不依赖 Python、Node 或任何运行时**，对方双击即可。

## 系统要求

- Windows 10 / 11（x64）
- 无需安装 .NET、Python 或 Node
- 首次导出 EXE 时需系统自带 .NET Framework（Win10 以上默认包含）

## 已知限制

- **仅支持中文界面**，暂不提供英文版本
- 仅支持静态站点；需要后端 API 的项目请自行配置跨域或代理
- 导出的 exe 只包含静态资源，不含服务端逻辑
- macOS 版本暂挂起

## 校验

下载后可核对 SHA256：

```powershell
Get-FileHash .\AirServe.exe -Algorithm SHA256
```

```
<在此填写实际 SHA256>
```

## 反馈

- 问题反馈：[Issues](https://github.com/Bing-b/AirServeApp/issues)
- 功能建议：欢迎提 Issue，说明使用场景

---

**如果这个工具帮你省了事，点个 ⭐ Star 是对我最大的支持。**
