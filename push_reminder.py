#!/usr/bin/env python3
"""每天推送英语口语练习提醒到微信。

环境变量：
  PUSH_CHANNEL  wecom | pushplus | serverchan
  PUSH_TARGET   企微机器人 webhook URL / PushPlus token / ServerChan SendKey
"""
import json
import os
import sys
import urllib.request
from datetime import date

TOPICS = [
    ("自我介绍 Self-introduction",
     ["Hi, I'm ... and I work as a ...",
      "I've been learning English for ... years.",
      "In my free time, I really enjoy ..."]),
    ("点餐 At a restaurant",
     ["Could I see the menu, please?",
      "I'll have the grilled chicken, please.",
      "Could we get the bill, please?"]),
    ("工作汇报 Giving a work update",
     ["Here's a quick update on ...",
      "We've finished ... ahead of schedule.",
      "Next, we plan to ..."]),
    ("旅行问路 Asking for directions",
     ["Excuse me, how do I get to ...?",
      "Is it within walking distance?",
      "Could you show me on the map?"]),
    ("约会议 Scheduling a meeting",
     ["Are you free sometime this week?",
      "Does Thursday at 3 work for you?",
      "Let me send you a calendar invite."]),
    ("表达观点 Sharing an opinion",
     ["In my opinion, ...",
      "I see your point, but I think ...",
      "That's a fair point; however, ..."]),
    ("购物 Shopping",
     ["Do you have this in a larger size?",
      "How much is it in total?",
      "Can I pay by card?"]),
]


def build_message():
    topic, sentences = TOPICS[date.today().toordinal() % len(TOPICS)]
    title = f"⏰ 早上7点 · 英语口语打卡｜{topic}"

    items = "".join(
        f"<li style='margin:6px 0;'><b>{s}</b></li>" for s in sentences
    )
    html = (
        "<div style=\"font-family:-apple-system,'PingFang SC',sans-serif;"
        "line-height:1.7;\">"
        "<h2 style='color:#e8590c;margin:0 0 10px;'>🎯 今日英语口语特训</h2>"
        f"<p style='font-size:16px;margin:0 0 8px;'>主题：<b>{topic}</b></p>"
        "<p style='margin:0 0 6px;'>跟着大声读三遍 👇</p>"
        f"<ol style='padding-left:20px;'>{items}</ol>"
        "<blockquote style='border-left:4px solid #e8590c;padding:6px 10px;"
        "color:#555;background:#fafafa;margin:12px 0;'>"
        "练完用其中一句造个自己的句子，打卡 ✅</blockquote>"
        "</div>"
    )

    plain = "\n".join(
        ["早上好！英语口语练习时间到 🎯",
         f"今日主题：{topic}",
         "",
         "先大声跟读这几句（各 3 遍）："]
        + [f"  • {s}" for s in sentences]
        + ["", "练完用其中一句造个自己的句子，打卡 ✅"]
    )
    return title, html, plain


def post_json(url: str, payload: dict) -> None:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = resp.read().decode("utf-8", "ignore")
        print(f"HTTP {resp.status}: {body}")


def send(channel: str, target: str, title: str, html: str, plain: str) -> None:
    if channel == "wecom":
        post_json(target, {"msgtype": "markdown",
                           "markdown": {"content": f"## {title}\n{plain}"}})
    elif channel == "pushplus":
        post_json(
            "https://www.pushplus.plus/send",
            {"token": target, "title": title, "content": html, "template": "html"},
        )
    elif channel == "serverchan":
        # ServerChan Turbo: https://sctapi.ftqq.com/<SendKey>.send
        post_json(
            f"https://sctapi.ftqq.com/{target}.send",
            {"title": title, "desp": plain},
        )
    else:
        raise SystemExit(f"未知 PUSH_CHANNEL: {channel}")


def main() -> None:
    channel = os.environ.get("PUSH_CHANNEL", "").strip()
    target = os.environ.get("PUSH_TARGET", "").strip()
    if not channel or not target:
        sys.exit("缺少 PUSH_CHANNEL / PUSH_TARGET 环境变量")
    send(channel, target, *build_message())


if __name__ == "__main__":
    main()
