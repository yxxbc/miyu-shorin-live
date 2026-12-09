# shorin开播了了真的假的

<img src="art/logo.webp" width="128" alt="Shorin Live 图标">

Miyu 社区软件包，监控 Arch Linux 教程作者 [林长枫Shorin709](https://space.bilibili.com/9202840) 的 [B 站直播间](https://live.bilibili.com/260445)。图标根据他的 B 站公开头像二次生成。

## 在 Miyu 里查一次

需要带有 `miyu pkg` 命令的新版 Miyu。从 [GitHub Releases](https://github.com/yxxbc/miyu-shorin-live/releases) 下载软件包后安装：

```sh
miyu pkg install ./shorin-live-0.1.1.miyu
```

从源码安装时，将仓库克隆到名为 `shorin-live` 的目录，再运行 `miyu pkg install ./shorin-live`。确认当前 Miyu 预设已启用 `shorin-live-status` 工具，然后问「Shorin 开播了吗？」。

## 持续监控

如果手上是 `.miyu` 文件，可以用 `tar --zstd -xf shorin-live-0.1.1.miyu` 解出 `shorin-live` 目录。在解出的目录或源码根目录里运行：

```sh
python3 scripts/shorin-live-status.py watch --notify
```

需要 Python 3.10+，无第三方 Python 依赖。默认每 60 秒检查一次，可用 `--interval` 修改（最少 30 秒）。`--notify` 通过 Linux 的 `notify-send` 发桌面通知，终端也会打印提醒。保持进程运行即可，按 Ctrl+C 停止。直接运行脚本时可用 `status` 查一次。

启动时如果已经在播，会提醒一次。同一运行进程内，同一场直播只提醒一次。轮播不触发开播提醒。遇到网络错误或接口异常，会显示「直播状态无法确认」、保留上次成功查询的状态，并延长重试间隔。查询和监控都只读 B 站公开直播状态，无需登录。

包结构参照 [Miyu 软件包模板](https://github.com/miyu-agent/miyu-package-template)。
