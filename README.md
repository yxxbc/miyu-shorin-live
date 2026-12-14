# shorin开播了了真的假的

<img src="art/logo.webp" width="128" alt="Shorin Live 图标">

Miyu 社区软件包，盯着 Arch Linux 教程作者 [林长枫Shorin709](https://space.bilibili.com/9202840) 的 [B 站直播间](https://live.bilibili.com/260445)：开播提醒、最近投稿、新视频提醒，还能在 WebUI 里直接看他的视频。图标根据他的 B 站公开头像二次生成。

只限 Shorin 这个 UID（9202840），代码里写死了，不接受别的 UP 主。免登录也能查：投稿列表接口不登录会被拒（-403），所以最近视频是走他的公开动态、只筛视频条目拿到的，有些时段会被风控返回空，程序会重试。设置里可以选填 B站 SESSDATA，只用来提高通过风控的成功率，不填也能用。

## 能做什么

- 查直播：现在开没开播、标题、直播间链接。
- 最近投稿：他最新的一批视频（标题、发布时间、时长、播放量、链接）。
- 有没有新视频：跟上次检查比对，第一次只记基线不误报，之后有新 BV 才算新视频。
- 视频总结：任意一个他投稿的 BV 号，给出详情、字幕节选和弹幕高频词。不是他的视频会直接拒绝（需要登录的官方 AI 总结不做，字幕就是总结的料）。
- WebUI 页面：网页界面的软件包后台页（或输 `/shorin`）打开「Shorin 在 B 站」，看直播状态和最近投稿，点任意视频在页面里看详情和字幕，不用跳出去。
- 自动提醒：扩展 always 启动，开播和发新视频都会弹通知。状态存在包的状态目录，重启不会重复提醒同一场直播或同一个视频。

## 在 Miyu 里用

需要 Python 3.9+（扩展只用标准库：`bin/miyu_ext.py` 是官方开发包的拷贝），无第三方依赖。从 [GitHub Releases](https://github.com/yxxbc/miyu-shorin-live/releases) 下载 `.miyu` 后安装：

```sh
miyu pkg install ./shorin-live-0.2.0.miyu
```

从源码安装时，把仓库放进名为 `shorin-live` 的目录（文件夹名就是包编号），再运行 `miyu pkg install ./shorin-live`。确认预设已启用「Shorin 直播和视频」功能（四个工具：直播状态、最近视频、新视频检查、视频总结），然后直接问「Shorin 开播了吗」「他最近发什么视频了」「有没有新视频」，或把某个 BV 号发给我总结。

设置项（软件包设置页）：

- B站 SESSDATA（可选）：只影响风控通过率，可以不填。
- 直播检查间隔（秒），默认 60，最小 30。
- 新视频检查间隔（秒），默认 300，最小 60。

包结构参照 [Miyu 软件包模板](https://github.com/miyu-agent/miyu-package-template)：`bin/` 是扩展程序，`page/` 是 WebUI 后台页，`human/` 是通知模板。
