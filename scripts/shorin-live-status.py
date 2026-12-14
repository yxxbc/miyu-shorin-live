#!/usr/bin/env python3
from __future__ import annotations

# Display name: Is Shorin really live?
# 显示名称：shorin开播了了真的假的
# Description: Check whether Shorin is live on Bilibili. Returns the status, room URL, and title.
# 描述：查询林长枫Shorin709是否开播，返回直播状态、直播间链接和标题。
# Timeout: 25
# Parameters:
# {"type":"object","properties":{}}

import argparse
import json
import shutil
import subprocess
import sys
import time
import unicodedata
from dataclasses import dataclass
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import Request, urlopen


UID = 9202840
ROOM_URL = "https://live.bilibili.com/260445"
API_URL = "https://api.live.bilibili.com/room/v1/Room/get_status_info_by_uids"
OPENING = "shorin开播了了真的假的？真的！"
STATES = {0: "未开播", 1: "正在直播", 2: "正在轮播"}


class StatusError(Exception):
    pass


@dataclass(frozen=True)
class LiveStatus:
    state: int
    title: str
    url: str
    started_at: int | None

    def summary(self):
        message = f"林长枫Shorin709 {STATES[self.state]}\n{self.url}"
        return f"{message}\n{self.title}" if self.state != 0 and self.title else message


def parse_status(payload):
    if not isinstance(payload, dict) or type(payload.get("code")) is not int:
        raise StatusError("B 站响应格式异常")
    if payload["code"] != 0:
        raise StatusError(f"B 站接口返回 {payload['code']}")

    data = payload.get("data")
    room = data.get(str(UID)) if isinstance(data, dict) else None
    if not isinstance(room, dict) or room.get("uid") != UID:
        raise StatusError("B 站未返回 Shorin 的直播间数据")

    state, room_id = room.get("live_status"), room.get("room_id")
    if type(state) is not int or state not in STATES:
        raise StatusError("B 站返回了未知直播状态")
    if type(room_id) is not int or room_id <= 0:
        raise StatusError("B 站返回了无效直播间号")

    title = room.get("title")
    title = title if isinstance(title, str) else ""
    title = "".join(" " if unicodedata.category(char).startswith("C") else char for char in title)
    started_at = room.get("live_time")
    if type(started_at) is not int or started_at <= 0:
        started_at = None
    return LiveStatus(state, title.strip(), f"https://live.bilibili.com/{room_id}", started_at)


def query_status():
    query = urlencode({"uids[]": UID})
    request = Request(f"{API_URL}?{query}", headers={
        "Accept": "application/json",
        "Referer": ROOM_URL,
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) ShorinLive/0.1",
    })
    try:
        with urlopen(request, timeout=8) as response:
            body = response.read(65537)
        if len(body) > 65536:
            raise StatusError("B 站响应过大")
        return parse_status(json.loads(body))
    except (OSError, ValueError, HTTPException) as exc:
        raise StatusError(f"B 站接口查询失败（{exc}）") from exc


@dataclass
class WatchState:
    live: bool = False
    started_at: int | None = None

    def observe(self, status):
        if status.state != 1:
            self.live = False
            self.started_at = None
            return False

        new_session = not self.live or (
            self.started_at is not None
            and status.started_at is not None
            and status.started_at != self.started_at
        )
        self.live = True
        if status.started_at is not None:
            self.started_at = status.started_at
        return new_session


def watch(interval, notifications):
    notifier = shutil.which("notify-send") if notifications else None
    if notifications and not notifier:
        print("找不到 notify-send，开播提醒将在终端显示。", file=sys.stderr, flush=True)

    state = WatchState()
    delay = interval
    print(f"开始监控 Shorin，每 {interval} 秒查询一次。按 Ctrl+C 停止。", flush=True)
    while True:
        try:
            status = query_status()
        except StatusError as exc:
            print(f"直播状态无法确认，{delay} 秒后重试。{exc}", file=sys.stderr, flush=True)
            time.sleep(delay)
            delay = min(delay * 2, max(interval, 900))
            continue

        delay = interval
        if state.observe(status):
            body = f"{status.title}\n{status.url}" if status.title else status.url
            print(f"{OPENING}\n{body}", flush=True)
            if notifier:
                try:
                    subprocess.run([notifier, "--", OPENING, body], check=True, timeout=5)
                except (OSError, subprocess.SubprocessError):
                    print("桌面通知发送失败，开播信息已显示在终端。", file=sys.stderr, flush=True)

        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description="查询或监控 Shorin 的 B 站直播状态")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("status", help="查询一次")
    monitor = commands.add_parser("watch", help="持续监控开播")
    monitor.add_argument("--interval", type=int, default=60, help="轮询间隔秒数，最少 30")
    monitor.add_argument("--notify", action="store_true", help="通过 notify-send 发送 Linux 桌面通知")
    args = parser.parse_args()

    try:
        if args.command == "watch":
            if args.interval < 30:
                monitor.error("--interval 必须至少为 30 秒")
            watch(args.interval, args.notify)
        else:
            print(query_status().summary())
    except KeyboardInterrupt:
        return 0
    except StatusError as exc:
        print(f"直播状态无法确认。{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
