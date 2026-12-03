# 发布检查清单

每次发版前逐项确认。

## 发版前

- [ ] 改版本号：`main.py` / `AirServe.spec` 里的 version
- [ ] 更新 README 的截图（如界面有变化）
- [ ] 本地跑一遍主流程：选目录 → 起服务 → 导出 EXE → 双击 exe 验证
- [ ] 确认 `git status` 干净，没有误提交 `dist/`、`bin/miniserve-*`、`*.exe`
- [ ] 确认只保留 `README.md`（中文），`README.zh-CN.md` 已删除

## 构建

```cmd
build_win.bat
```

产物：`dist/AirServe.exe`

## 上传 Release

1. GitHub → Releases → **Draft a new release**
2. Tag：`v1.1.0`（语义化版本）
3. Title：`AirServe v1.1.0`
4. 说明：复制 `.github/RELEASE_TEMPLATE.md`，按实际更新内容改写
5. 附件：上传 `dist/AirServe.exe`
6. 计算 SHA256 填进说明：

```powershell
Get-FileHash .\dist\AirServe.exe -Algorithm SHA256 | Format-List
```

## 发版后

- [ ] 实测下载链接能打开（本仓库名是 `AirServeApp`，注意别写成 `AirServerApp`）
- [ ] 在 Release 页面点一次下载，确认附件完整
- [ ] 更新 README 里的版本徽章（如有）
- [ ] 到社区发帖（见下）

## 分发渠道

GitHub 不会自动给流量，发完版要去有人看的地方说一句。

| 渠道 | 适合内容 | 备注 |
|---|---|---|
| V2EX · 分享创造 | 中文首发 | 标题写痛点，别写「分享一个工具」 |
| 掘金 | 技术向 | 可以写「如何用 C# 动态编译打包前端」 |
| 少数派 | 工具向 | 偏产品视角，强调使用场景 |

> 软件目前仅支持中文界面，暂不考虑海外渠道。如果以后做英文版，再补 Reddit / HN。

**发帖要点：**

- 开头一句话说清痛点，不要先介绍技术栈
- 附一张 GIF（选目录 → 点导出 → 双击打开），比截图有效得多
- 直接给下载链接，别让人先 star 再给
- 结尾说明限制（只支持静态站点），避免预期落空

## Topics 建议

GitHub 仓库页 → 右侧 About → 齿轮 → Topics 补充：

```
exe-export
portable-exe
static-site-delivery
webview
pyinstaller
client-demo
frontend-delivery
```
