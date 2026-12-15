#!/usr/bin/env python3
"""播客文字稿自动检查。用法：python3 -I _tools/podcast_lint.py <稿.txt> [...]
正常通过每文件只打印一行；有硬错退出码非 0，嫌疑以「？」标出。"""
import os, re, sys

SPEAKERS = ("陈", "宁")
MIN_CHARS, MAX_CHARS = 2200, 4200
MAX_TURN_CHARS = 240
MIN_NING_AVG = 30
MIN_NING_RATIO = 0.22

AI_CLICHES = [
    "砍在七寸", "这一刀", "两刀砍", "打脸", "拉满", "神反转",
    "仰卧起坐", "一脚踩进", "收尾特别妙", "说到点子上了",
    "问得太好了", "切中要害", "够狠", "耐人寻味", "太绝了",
    "破防", "细思极恐", "颠覆认知", "干货满满",
]

VISUAL_LEAKS = [
    ("Kindle", "Kindle 视觉检索交互不适合纯音频"),
    ("§", "节号 § 听众听不见"),
    ("见下图", "视觉引用"),
    ("如下图", "视觉引用"),
    ("见上表", "视觉引用"),
    ("如上表", "视觉引用"),
    ("点击", "网页交互词"),
    ("模拟器里", "网页交互词"),
]

DIGITS = str.maketrans("0123456789", "零一二三四五六七八九")
YEAR_RE = re.compile(r"(?<!\d)(1\d{3}|20\d{2})\s*年")
LONG_EN_RE = re.compile(r"(?:[A-Za-z][A-Za-z'-]*\s+){3,}[A-Za-z][A-Za-z'-]*")


def check_file(path):
    errs, warns = [], []
    turns = []
    by_spk = {s: [] for s in SPEAKERS}
    sections = 1
    prev_spk = None
    years_found = []

    with open(path, encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            ln = raw.strip()
            if not ln or ln.startswith("#"):
                continue
            if ln == "---":
                sections += 1
                prev_spk = None
                continue
            m = re.match(r"^(\S)：(.+)$", ln)
            if not m or m.group(1) not in SPEAKERS:
                errs.append(f"L{lineno} 格式错（须以「陈：」「宁：」开头）：{ln[:40]}")
                continue
            spk, txt = m.group(1), m.group(2).strip()
            if spk == prev_spk:
                errs.append(f"L{lineno} 连续两行同一说话人「{spk}」")
            prev_spk = spk
            turns.append((lineno, spk, txt))
            by_spk[spk].append(len(txt))

            if "——" in txt:
                errs.append(f"L{lineno} 含书面破折号「——」（请改逗号或句号）")
            if len(txt) > MAX_TURN_CHARS:
                errs.append(f"L{lineno} 单轮过长（{len(txt)} 字 > {MAX_TURN_CHARS}），建议拆轮")
            for bad in AI_CLICHES:
                if bad in txt:
                    errs.append(f"L{lineno} 命中 AI 腔黑名单「{bad}」")
            for pat, why in VISUAL_LEAKS:
                if pat in txt:
                    errs.append(f"L{lineno} 含视觉/网页残留「{pat}」（{why}）")
            en_m = LONG_EN_RE.search(txt)
            if en_m:
                errs.append(f"L{lineno} 含连续长英文「{en_m.group(0)}」（建议译成中文）")

            # 嫌疑：高频逗号敲木鱼朗诵腔（短句超过 40 字且平均每 7 字以内一个逗号）
            commas = txt.count("，")
            if len(txt) >= 40 and commas >= 5 and (len(txt) / commas) < 7.5:
                warns.append(f"L{lineno} 逗号偏密（{len(txt)}字/{commas}个逗号），检查是否有朗诵腔")

            for ym in YEAR_RE.finditer(txt):
                years_found.append(f"{ym.group(0)}→{ym.group(1).translate(DIGITS)}年")

    total_chars = sum(len(t[2]) for t in turns)
    if not turns:
        errs.append("没有解析到任何对话行")
        return errs, warns, ""

    if total_chars < MIN_CHARS:
        errs.append(f"总字数偏少（{total_chars} < {MIN_CHARS}）")
    elif total_chars > MAX_CHARS:
        errs.append(f"总字数偏多（{total_chars} > {MAX_CHARS}），听着会累，建议删支线或拆集")

    n_lens = by_spk["宁"]
    if not n_lens:
        errs.append("缺少「宁」的对话轮次")
    else:
        n_avg = sum(n_lens) / len(n_lens)
        n_ratio = sum(n_lens) / total_chars
        if n_avg < MIN_NING_AVG:
            errs.append(f"「宁」均轮过短（{n_avg:.1f} 字 < {MIN_NING_AVG}），有捧哏机器人嫌疑")
        if n_ratio < MIN_NING_RATIO:
            errs.append(f"「宁」字数占比过低（{n_ratio:.0%} < {MIN_NING_RATIO:.0%}）")

    if sections < 2 or sections > 4:
        warns.append(f"段数为 {sections} 段（建议用 --- 分成 2–4 段，方便 MOSS-TTSD 分段合成）")
    if years_found:
        uniq = list(dict.fromkeys(years_found))
        warns.append("四位年份将自动转逐位读音：" + "、".join(uniq))

    est_min = total_chars / 320.0
    n_avg_s = f"{sum(n_lens)/len(n_lens):.1f}" if n_lens else "0"
    n_pct = f"{sum(n_lens)/total_chars:.0%}" if n_lens else "0%"
    summary = f"{os.path.basename(path)}  {len(turns)}轮 {total_chars}字 (~{est_min:.1f}分) 宁均{n_avg_s}字({n_pct}) {sections}段"
    return errs, warns, summary


def main(argv):
    if not argv:
        sys.exit("用法：python3 -I _tools/podcast_lint.py <稿.txt> [...]")
    failed = 0
    for p in argv:
        errs, warns, summary = check_file(p)
        if errs:
            failed += 1
            print(f"✗ {summary or p}")
            for e in errs:
                print(f"  ✗ {e}")
            for w in warns:
                print(f"  ？ {w}")
        else:
            print(f"✓ {summary}")
            for w in warns:
                print(f"  ？ {w}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
