# CashSolo 官网验收记录

## 独立仓库迁移复测

2026-12-27 在 Windows x64 和 Python 3.12.6 下复测。发布仓库为 `wenzongzhi/cashsolo-website`，分支为 `main`。新站预期入口为 `https://wenzongzhi.github.io/cashsolo-website/`。本节记录提交前的本地结果，线上部署和 HTTPS 待维护者按[部署步骤](website-maintenance.md)验收。

迁移来源为 [CashSolo 开发分支](https://github.com/wenzongzhi/cashsolo/tree/codex/product-v1) 基线 `9be5a3b` 之后的本地官网快照。将原 `website/` 下的文件移到根目录。模板、样式、图标、六份 JSON 和忽略规则的 SHA-256 均未改变。构建器与测试仅更新 Pages 基址，原生成标记仍用于安全识别构建产物。测试中的 `website/` 是临时副本目录。

| 检查 | 实测结果 |
|---|---|
| 独立构建 | 根目录执行 `python -m unittest discover -s tests`，9 组通过。执行 `python build.py --output dist`、追加 `--check` 和 `python -I -S build.py --output dist --check` 均退出 0。 |
| 成品差异 | 五页 HTML 各有 8 个站点地址更新，涉及 canonical、五语 hreflang、x-default 和 Open Graph。其余字节与原站一致。含 CSS 和 SVG 共 7 个文件，53,288 字节，最大单页含资源 18,616 字节。 |
| Chrome 159 | 在根路径和 `/cashsolo-website/` 分别验证五语互跳、刷新和前进后退。50 次语言跳转、40 次锚点导航、25 组常规宽度、35 组 200% 缩放和 10 组触控模拟通过。五个语言页面及两张菜单截图与迁移前 SHA-256 相同。 |
| Edge 159 | 8 个宽度下逐一验证五语键盘导航和布局，40 组通过。 |
| 链接 | 9 个外部 HTTPS 链接请求均返回 200。矿池源码和发行链接保留原目标。 |
| 发布配置 | 核对 YAML 触发条件、作业权限与五个官方 Action 的版本及 SHA。先验证 `dist/` 内容再读取 Pages 设置。仅允许 `main` 的受限推送或手动运行部署。 |

---

## 原站验收背景

核对仓库、开发分支、README、LICENSE、开发文档和硬件验收记录。公开 API 返回默认分支 main、Pages 未启用、公开 Releases 数量 0。使用开发预览 v1.0.0 标记，硬件平台为设计目标。视觉参考为提供的三份 PNG，以 mainpage-3.png 为主。保留紧凑首屏和六张功能卡片，增加可换行的语言控件、工作原理及可信局域网提示。示意图没有随站点分发。

原站开发时新增 15 个文件。下列路径、命令、体积与 W、I 编号记录均属迁移前的本地快照。

```text
.github/workflows/pages.yml
docs/website-maintenance.md
docs/website-verification.md
website/.gitignore
website/build.py
website/templates/index.html
website/assets/pickaxe.svg
website/assets/site.css
website/locales/languages.json
website/locales/en.json
website/locales/de.json
website/locales/ja.json
website/locales/fr.json
website/locales/zh-Hans.json
website/tests/test_build.py
```

## 实测环境和产物

Windows x64、Python 3.12.6。执行 `python -m unittest discover -s website/tests` 共 9 组测试，全部通过，零跳过。执行 `python website/build.py --output website/dist` 和追加 `--check` 的只读校验，均退出 0。另用 `python -I -S website/build.py --check` 隔离验证，无第三方 Python 包依赖。首轮受限环境禁止创建文件链接，改在本机临时目录重跑，实际检查了硬链接和目录重解析点。

| 语言 | 相对 dist 的路径 | HTML 字节 | 单页含共享资源的字节 |
|---|---|---:|---:|
| en | index.html | 8,391 | 17,638 |
| de | de/index.html | 8,692 | 17,939 |
| ja | ja/index.html | 9,305 | 18,552 |
| fr | fr/index.html | 8,837 | 18,084 |
| zh-Hans | zh-hans/index.html | 8,496 | 17,743 |

共享 CSS 8,823 字节，SVG 424 字节。每页计入两者各一份。完整 dist 共 7 个文件，**52,968 字节**，共享资源只算一次。以上均为未压缩文件大小。

## W 项目验收

本机在回环端口 8080 分别预览构建目录和临时父目录下的 cashsolo 副本。使用已有的浏览器自动化工具驱动无头 Chrome 159.0.8154.113 与 Edge 159.0.4402.78，工具和截图不属于网站或构建依赖。

| 项目 | 结果 | 关键证据 |
|---|---|---|
| W01 范围 | 通过 | 只新增上述官网、工作流及文档。已有未跟踪文件、README、矿池软件、CI 和 Release 均保留。 |
| W02 加载 | 通过 | 两种基路径、五种语言均返回 200。CSS 已加载，图标有效，无异常资源请求或控制台错误。 |
| W03 子路径 | 通过 | 仅复制 dist 到临时 cashsolo 目录。在两个基路径逐页跳转，40 次锚点导航成功，未跳出项目路径。 |
| W04 桌面 | 通过 | Chrome 1440、1024 像素下五语均为三列，菜单开合和按钮无重叠。 |
| W05 移动 | 通过 | 768 像素双列，375 和 320 像素单列。10 组移动触控模拟通过。Edge 另验证 576/577、960/961 像素断点两侧。 |
| W06 链接 | 通过 | 逐一 GET 仓库、开发分支、README、开发文档、硬件说明、LICENSE、Issues、Releases 和 BCHN 下载页，9 个 HTTPS 目标均返回 200。 |
| W07 状态 | 通过 | [发布列表](https://github.com/wenzongzhi/cashsolo/releases)为空，五语显示开发预览，无虚构资产或已通过现场验证的承诺。 |
| W08 禁用 JS | 通过 | Chrome、Edge 禁用浏览器脚本后仍可导航和切换。站点无脚本、第三方框架或远程字体。 |
| W09 可访问性 | 本地检查通过 | 正文与可见控件文字的最低实测对比度约 5.26∶1。菜单、按钮和可见链接检查 44×44 CSS 像素下限，键盘焦点可见。未完成读屏软件或完整 WCAG 审计。 |
| W10 隐私 | 通过 | 浏览器监测到的站点加载请求仅指向预览站点。无 Cookie、分析脚本、钱包或 RPC 凭据，无本机矿池和节点连接。 |
| W11 体积 | 通过 | 最大单页 18,552 字节，小于 150 KiB。 |
| W12 工作流 | 静态检查通过 | 解析 YAML，核对触发器、分支、只读构建权限、部署权限、作业依赖、环境、上传路径、SHA 及现有流程。远程运行待验收。 |
| W13 部署 | **待验收** | 原站仅在本地开发，未启用原仓库 Pages。新站部署以独立仓库的运行记录为准。 |

## I 国际化验收

| 项目 | 结果 | 关键证据 |
|---|---|---|
| I01 默认语言 | 通过 | 浏览器语言设为法语、日语和德语时根页均为英文。无语言探测或偏好存储。 |
| I02 切换 | 通过 | Chrome 在两种基路径分别执行 5×5 组合，共 50 次。刷新、返回及前进保持 URL 对应语言。en/、jp/、未注册语言及源文件请求返回 404。 |
| I03 文案 | 自查通过 | 每种语言 41 个纯文本键，译文、链接说明、状态、无障碍名称和元数据完成自查。尚无母语人工校审。 |
| I04 失败路径 | 通过 | 临时副本中的缺文件、漏键、多键、重复键、非法类型、空白、UTF-8、路径、方向、占位符等负例返回非零，缺译前已生成的页面保持不变。工作流未设置忽略失败。 |
| I05 扩展 | 通过 | 在临时目录仅新增 es 资源和注册表条目。六个页面的菜单、canonical、互链和 x-default 随之更新。未提交模拟的西语资源。 |
| I06 SEO | 通过 | HTML 解析检查每页 lang、dir、单一 h1、title、description、Open Graph、canonical、五个 hreflang 和 x-default。 |
| I07 排版 | 通过 | Chrome 常规 5 语言 × 5 宽度。另将临时浏览器实际缩放设为 200%，配合 1440、1024、768、750、640、375、320 像素模拟窗口，35 组检查均通过。布局宽度范围 160–720 CSS 像素，未发现横向溢出、截断或控件重叠。 |
| I08 语言菜单 | 通过 | 首轮发现弹层与正文遮挡，已改为展开后推开正文。复测 25 组 Chrome 键盘操作及 40 组 Edge 键盘导航。Tab、Shift+Tab、空格、回车、当前标识、选项聚焦与跳转均按场景检查。 |
| I09 隔离和转义 | 通过 | 含引号及标签的恶意文本安全显示。未授权文件、被改写的页面、链接和异常文件均阻止发布校验。 |
| I10 可重复 | 通过 | 相同输入重复构建逐字节一致。移除 es 后无残留，站外哨兵文件保持不变。 |

## 部署依赖核对

对照 [GitHub 官方工作流说明](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)，通过公开 Releases API 查最新稳定版本，按版本解析提交并逐一读取对应的 action.yml。工作流固定完整 SHA，仓库内的既有 CI 和发行流程保持原样。

| 官方 Action | 版本 | 提交短标识 |
|---|---|---|
| [checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) | v7.0.1 | 3d3c42e |
| [setup-python](https://github.com/actions/setup-python/releases/tag/v7.1.0) | v7.1.0 | 6d4fd22 |
| [configure-pages](https://github.com/actions/configure-pages/releases/tag/v6.0.0) | v6.0.0 | 45bfe01 |
| [upload-pages-artifact](https://github.com/actions/upload-pages-artifact/releases/tag/v5.0.1) | v5.0.1 | 184611a |
| [deploy-pages](https://github.com/actions/deploy-pages/releases/tag/v5.0.1) | v5.0.1 | 368f825 |

上述证据来自本地环境。Ubuntu 托管作业、GitHub 部署审批、线上站点、实体手机、非 Chromium 浏览器和读屏器均待验收。未对矿池软件进行安装、重启或回归操作。
