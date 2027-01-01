# Globales Social-Radar

Öffentliche Social-Media-Plattformen weltweit durchsuchen und Bericht erstellen. Nur öffentliche Inhalte.

Search public social platforms worldwide in one go and get a report —
more than a plain username-existence checker.

- **Username mode**: checks public profiles across 300+
  platforms and forums worldwide (190+ forums, 68 China
  platforms, social / video / dev / creative / gaming /
  Japan / Korea / Europe / Southeast Asia and more),
  preferring official public APIs, grading each hit
  found / unknown / not found with a confidence score
- **Email / phone mode**: auto-detected input; email
  checks Gravatar, GitHub public email, Keybase,
  OpenPGP keys and domain MX, plus the mailbox name
  across platforms; phone checks format and carrier
  segment and gathers public web mentions. Public
  information only, no login-based lookup, and
  reports/history store only masked forms
  (a***@example.com, 138****5678)
- **China platforms**: Weibo, Zhihu, Bilibili, RED,
  Douyin, Kuaishou, Tieba, Douban, Toutiao, Douyu,
  Huya, NetEase/QQ Music, Ximalaya, Qzone, WeChat
  official accounts, Jike, Hupu, V2EX, SSPAI, SMZDM,
  Baidu Zhidao/Baike, Baijiahao, 36Kr, Huxiu,
  The Paper, CSDN, Juejin, Cnblogs, OSChina,
  SegmentFault, Yuque, Gitee, Maimai, BOSS Zhipin,
  Tianyancha, Qichacha, Xueqiu, Qidian, Fanqie,
  JJWXC, TapTap, Miyoushe, Taobao, JD, Pinduoduo,
  Goofish, 1688, Dewu, Dianping, Mafengwo,
  Xiachufang, Keep, Autohome, Dongchedi, 58.com and
  more (68 total, with a China-only scope)
- **Global forums**: Stack Overflow/Exchange,
  Discourse, phpBB, XenForo, Lemmy, Lobsters,
  ResetEra, NeoGAF, GameFAQs, MyAnimeList, AO3,
  SpaceBattles, MacRumors, XDA, Tom's Hardware,
  Home Assistant, Arch/Ubuntu/LinuxQuestions,
  WordPress and official Rust/Python/Swift/Vue/
  Django forums, plus major regional forums across
  Europe, Russia, Southeast Asia, Hong Kong/Taiwan,
  Japan/Korea, Oceania, South Asia, Africa, the
  Middle East and Latin America
- **Keyword / brand mode**: gathers public mentions (news, web,
  Hacker News, Bluesky, GitHub, Wikipedia and other open sources)
  with sentiment, timeline and top words
- **Report export**: Markdown / HTML / JSON / CSV, with platform
  search links, username variants and saved history
- **Public content only**: no login, no bypassing access controls,
  no private data; login walls and bot checks are honestly reported
  as "unknown" with a link to check manually
- Clean minimal window, 10 languages, online updates, IP and code
  protection

Double-click for the window, or CLI: `social-radar search octocat`,
`social-radar search someone@example.com`,
`social-radar search 13800000000 --scope china-only`,
`social-radar search "brand" --mode brand --format html -o report.html`

Note: the same username on different platforms is not proof of the
same person. Verify identity before acting.

Copyright (c) 2026 离雨 / Muse · MIT License · Watermark MUSE-WM-dd5ea238-3e58e3d0
