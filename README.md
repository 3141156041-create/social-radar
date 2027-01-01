# 全球社交雷达 (social-radar)

一次搜索全球公开社交平台，生成报告：比只查用户名存不存在的工具更进一步。

- **用户名模式**：核对 300+ 全球平台与论坛的公开主页（社交 / 视频 / 开发 / 创作 / 游戏 / 论坛 190+ / 中国 68 个平台 / 日本 / 韩国 / 欧洲 / 东南亚等），有官方公开 API 的优先用 API，结果分「已找到 / 不确定 / 未找到」并给出置信度
- **邮箱 / 手机号模式**：自动识别输入；邮箱核对 Gravatar、GitHub 公开邮箱、Keybase、OpenPGP 公钥、域名 MX，并以邮箱名核对各平台；手机号核对格式与号段运营商、汇总公开网页提及。只查公开信息，不登录查微信/QQ/支付宝，不扒隐私，报告与历史只存脱敏形式（如 a***@qq.com、138****5678）
- **国内平台**：微博、知乎、B站、小红书、抖音、快手、贴吧、豆瓣、今日头条、西瓜、斗鱼、虎牙、网易云、QQ音乐、喜马拉雅、QQ空间、微信公众号、即刻、虎扑、V2EX、少数派、什么值得买、百度知道/百科、百家号、36氪、虎嗅、澎湃、CSDN、掘金、博客园、开源中国、思否、语雀、Gitee、脉脉、BOSS直聘、天眼查、企查查、雪球、起点、番茄小说、晋江、TapTap、米游社、淘宝、京东、拼多多、闲鱼、1688、得物、大众点评、马蜂窝、下厨房、Keep、汽车之家、懂车帝、58同城等 68 个，可选「只看国内」
- **全球论坛**：Stack Overflow/Exchange、Discourse、phpBB、XenForo、Lemmy、Lobsters、ResetEra、NeoGAF、GameFAQs、MyAnimeList、AO3、SpaceBattles、MacRumors、XDA、Tom's Hardware、Home Assistant、Arch/Ubuntu/LinuxQuestions、WordPress、Rust/Python/Swift/Vue/Django 官方论坛，以及欧洲、俄罗斯、东南亚、港台、日韩、澳新、南亚、非洲、中东、拉美等区域大论坛
- **关键词 / 品牌模式**：汇总公开提及（新闻、网页、Hacker News、Bluesky、GitHub、Wikipedia 等公开来源），含舆情倾向、时间线、热门词
- **报告导出**：Markdown / HTML / JSON / CSV，含平台搜索链接、用户名变体建议、历史报告
- **只查公开内容**：不登录、不绕过访问限制、不扒隐私；登录墙或机器人拦截如实标「不确定」，点链接可手动核对
- 简约窗口、10 大语言、在线更新、知识产权与代码保护

双击打开窗口，或命令行：`social-radar search octocat`、`social-radar search someone@qq.com`、`social-radar search 13800000000 --scope china-only`、`social-radar search "品牌名" --mode brand --format html -o report.html`

提醒：不同平台同名不代表同一个人，行动前请核实身份。

## 📥 下载直接使用 / Download & run

- **免安装版**：到本仓库 **Releases** 页面下载对应系统的安装包（Windows 为 `.exe`），双击即打开窗口，无需命令行、无需装 Python。
- **源码一键启动**（需 Python 3.10+）：Windows 双击 `start-windows.bat`，Linux 运行 `./start-linux.sh`，或双击桌面启动脚本。
- 打包与发布说明见 [PACKAGING.md](PACKAGING.md)。
- 全部软件也可在 [GitHub 软件商店](https://3141156041-create.github.io/github-app-store/) 里一键下载。
- 支持作者（爱发电）：https://afdian.com/a/musediary

Copyright (c) 2026 离雨 / Muse · MIT License · Watermark MUSE-WM-dd5ea238-3e58e3d0
