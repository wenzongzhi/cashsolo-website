# CashSolo 官网维护与 GitHub Pages 部署

官网仅发布项目介绍和文档链接。预期入口为 `https://wenzongzhi.github.io/cashsolo-website/`，**尚待维护者启用 Pages 并验证**。官网独立于矿池软件，构建和预览都不需要启动矿池或配置节点。详细测试记录见[官网验收报告](website-verification.md)。

## 本地预览

在 `wenzongzhi/cashsolo-website` 的 `main` 分支根目录使用 Python 3.10 或更新版本。仅用标准库，无需安装网站依赖。

```sh
python -m unittest discover -s tests
python build.py --output dist
python build.py --output dist --check
python -m http.server 8080 --bind 127.0.0.1 --directory dist
```

访问 [本机预览](http://127.0.0.1:8080/)。修改源文件后重新构建，刷新浏览器，用 Ctrl+C 关闭临时服务。调试页面不要直接打开 file URL。验证 GitHub 项目子路径时，新建空的临时目录，仅将生成的 `dist` 复制为其下的 `cashsolo-website`，在临时目录运行 `python -m http.server 8080 --bind 127.0.0.1`，从 [项目路径](http://127.0.0.1:8080/cashsolo-website/) 检查下表各页。不要在仓库根目录启动无目录限制的服务器。

| 语言 | 网站路径 | 构建文件 |
|---|---|---|
| English | `/cashsolo-website/` | `dist/index.html` |
| Deutsch | `/cashsolo-website/de/` | `dist/de/index.html` |
| 日本語 | `/cashsolo-website/ja/` | `dist/ja/index.html` |
| Français | `/cashsolo-website/fr/` | `dist/fr/index.html` |
| 简体中文 | `/cashsolo-website/zh-hans/` | `dist/zh-hans/index.html` |

入口始终使用英文。每一页用原生语言链接访问其它版本，收藏或刷新保留当前 URL。没有自动跳转和偏好存储。检查每一种语言的菜单、自身标记、返回英文、刷新、导航锚点、键盘焦点，以及窄屏和浏览器 200% 缩放。不要提交 `dist`、预览副本、缓存或截图。

## 文案和翻译

* 仅维护 [HTML 模板](../templates/index.html)、[共享样式](../assets/site.css)、[语言注册表](../locales/languages.json)及每种语言的 JSON。图标为本项目绘制的 SVG，装饰图对辅助技术隐藏。
* [en.json](../locales/en.json) 定义必需键。模板写 `{{t.hero.tagline}}`，资源写 `"hero.tagline"`。值为 UTF-8 无 BOM 的纯文本，禁止 HTML、链接和模板变量。所有文案、无障碍名称、标题、说明和 Open Graph 文本都要译全。构建器转义文本和属性，不执行插值代码。
* 缺少文件、漏键、多键、重复键、空白、非字符串、非法路径和未解析占位符都会导致构建非零退出。根据语言和键名修复后重跑全部命令。英文根页不用于补齐缺译。自动测试不能替代母语审校。
* `--check` 只读比对注册表生成的全部字节和文件清单，拒绝符号链接、NTFS 联接点、硬链接、额外文件及缺失资源。正常重建只更新有生成标记的文件，移除已注销语言的旧页面。如果输出目录中混入个人文件，先移走并保存，切勿指定仓库根目录作为输出。每页 HTML 加共享资源限 150 KiB（未压缩）。

### 新增语言示例

1. 复制 `locales/en.json` 为 `locales/es.json`。逐项翻译为西班牙语，保留键名和产品术语。
2. 在 `languages.json` 的 `languages` 数组末尾增加 `{"locale":"es","label":"Español","path":"es","dir":"ltr"}`。非默认语言使用规范标识的小写目录，同一目录不可重复。保留默认 en、空路径及五种基础语言。
3. 重新运行测试、构建和 `--check`。验证 `es/index.html`、各页菜单、相互指向的 hreflang、自身 canonical 和指向英文的 x-default。逐项核对译文、长词换行与触控区域，邀请母语审校。
4. 提交资源和注册表即可。无需复制页面、样式或工作流。新增 RTL 语言时另做双向排版及键盘验收。参考 [Google 多语言网站](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites)和 [hreflang 说明](https://developers.google.com/search/docs/specialty/international/localized-versions)。

### 更新版本和发布状态

在 [build.py](../build.py) 集中维护 `VERSION`、`BASE`、`BRANCH` 和 `LINKS`。切换域名时确保 BASE 以斜杠结尾，重建并复查所有语言的地址。`BRANCH` 指向矿池软件的 `codex/product-v1` 分支，供源代码、指南、测试和许可链接使用。软件仓库内大部分指南是简体中文，官网翻译不代表软件或安装器也支持这些语言。

先检查[公开 Releases](https://github.com/wenzongzhi/cashsolo/releases)的实际版本、预发布标记、可下载资产和 SHA256。没有发行证据时保留开发预览状态，仅提供构建指南和发布列表。正式发布后同步修改版本、五语 `hero.status` 和 `start.preview` 及相应断言。只为核实存在的发行包添加下载及校验说明，硬件兼容性以[现场验收](https://github.com/wenzongzhi/cashsolo/blob/codex/product-v1/docs/hardware.md)为准。

## GitHub Pages 部署 SOP（维护者）

1. 在官网仓库 [wenzongzhi/cashsolo-website](https://github.com/wenzongzhi/cashsolo-website) 核对 `main` 最新提交、工作流和本地测试。以下设置均限官网仓库，矿池仓库保持原状。
2. 由维护者在 [Settings → Pages](https://github.com/wenzongzhi/cashsolo-website/settings/pages) 的 **Build and deployment → Source** 选择 **GitHub Actions**。复用已有工作流。参见 [GitHub 发布源说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。
3. 在 **Settings → Environments → github-pages** 检查部署分支和保护规则，仅允许 `main`，保留已有审批。若策略不允许，等待维护者处理。
4. 启用 Pages 后在 [Actions → Deploy CashSolo website](https://github.com/wenzongzhi/cashsolo-website/actions/workflows/pages.yml) 选择 **Run workflow → main**。若首次推送时尚未启用 Pages，读取配置可能失败，启用后可重跑。后续向 `main` 推送模板、资源、语言包、测试、构建器或[工作流](../.github/workflows/pages.yml)变动将自动触发，纯文档更新不会触发。
5. 检查 build 通过单元测试、构建和只读校验，上传范围仅为 `dist`。确认 deploy 依赖 build，并使用 `github-pages` 环境。若配置检查或审批失败，查日志和分支策略，禁止增加个人令牌、关闭保护或转到自托管 runner。参考 [GitHub 自定义 Pages 工作流](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)。
6. 打开部署作业返回的 URL，并在 **Settings → Pages → Visit site** 交叉确认实际域名、HTTPS 和大小写。按上表逐一打开页面，刷新深层路径，检查菜单切换、样式、图标、外链、键盘和移动设备。确认无控制台错误、站外资源请求或隐私数据，完成后才记录为已上线。此次不设置 CNAME 或 DNS。

## 回滚

在官网仓库的 `main` 分支仅还原官网提交，核对变更范围后重跑测试、构建和校验，经维护者批准再推送部署。必要时维护者可在 Pages 设置暂时取消发布。若某次部署前的构建失败，先修复失败原因，线上保留原版本。任何回滚均不得改动矿池 Core、Web、数据库、现有 CI 或软件发行流程。
