#!/usr/bin/env python3
"""Local one-command runner for synthesizing podcast MP3s on Google Colab via `colab` CLI.

Workflow:
  1. Validate local .txt script paths (before allocating any GPU VM).
  2. Provision a Colab GPU session (tries GPUs in order, default: A100 then G4).
  3. Upload all .txt scripts to `/content/`.
  4. Run `_tools/moss_ttsd_worker.py` remotely via `colab exec --timeout 0`.
  5. Download `<stem>_moss.mp3` back to local directory.
  6. Always stop & release the Colab VM in `finally` (unless `--keep` is set).

Examples:
  python3 -I _tools/colab_podcast.py eng/source/podcast/01-v3.txt
  python3 -I _tools/colab_podcast.py eng/source/podcast/02a.txt eng/source/podcast/02b.txt --gpu G4
  python3 -I _tools/colab_podcast.py eng/source/podcast/*.txt --out-dir /tmp/out
"""

from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import uuid
from pathlib import Path

WORKER_SCRIPT = Path(__file__).resolve().parent / "moss_ttsd_worker.py"


def run_cmd(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess:
    print(f"[colab_podcast] $ {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, check=check)


def colab_base(auth: str) -> list[str]:
    return ["colab", f"--auth={auth}"]


def provision_gpu(auth: str, session: str, gpus: list[str]) -> str:
    last_err = None
    for gpu in gpus:
        print(f"[colab_podcast] 尝试申请 GPU: {gpu} (session={session})...", flush=True)
        res = run_cmd(colab_base(auth) + ["new", "-s", session, "--gpu", gpu], check=False)
        if res.returncode == 0:
            print(f"[colab_podcast] 已成功分配 GPU: {gpu}", flush=True)
            return gpu
        last_err = res.returncode
        print(f"[colab_podcast] GPU {gpu} 分配失败 (exit {res.returncode})，尝试下一个候选...", flush=True)
    raise RuntimeError(f"所有候选 GPU ({', '.join(gpus)}) 均分配失败 (last exit={last_err})")


def stop_session(auth: str, session: str) -> None:
    print(f"[colab_podcast] 正在释放 Colab 实例 '{session}'...", flush=True)
    res = run_cmd(colab_base(auth) + ["stop", "-s", session], check=False)
    if res.returncode != 0:
        print(
            f"[colab_podcast] WARNING: 自动停止 '{session}' 失败 (exit {res.returncode})，"
            f"请手动执行: colab --auth={auth} stop -s {session}",
            file=sys.stderr,
            flush=True,
        )


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="用 google-colab-cli 一键在 Colab A100/G4 上批量合成 MOSS-TTSD 播客音频"
    )
    p.add_argument("inputs", nargs="+", help="本地播客文稿 .txt 文件路径（支持批量）")
    p.add_argument(
        "--out-dir",
        default=None,
        help="MP3 本地输出目录（默认与各输入 .txt 放在同一目录）",
    )
    p.add_argument(
        "--gpu",
        default="A100,G4",
        help="按优先级逗号分隔的 GPU 列表（默认: A100,G4；实测 L4 会 OOM）",
    )
    p.add_argument(
        "--auth",
        default="adc",
        choices=["adc", "oauth2"],
        help="colab CLI 鉴权方式（默认: adc）",
    )
    p.add_argument(
        "--session",
        default=None,
        help="自定义新建 session 名（默认自动生成 podcast-xxxxxx）",
    )
    p.add_argument(
        "--reuse-session",
        default=None,
        help="复用已存在的 Colab session（不新建、默认也不销毁）",
    )
    p.add_argument(
        "--no-split",
        action="store_true",
        help="不按 '---' 分段，整篇一次生成",
    )
    p.add_argument(
        "--keep",
        action="store_true",
        help="完成后保留 Colab 实例不自动销毁（调试用；注意手动 stop 省点数）",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()

    if not WORKER_SCRIPT.is_file():
        print(f"找不到远程合成脚本: {WORKER_SCRIPT}", file=sys.stderr)
        return 1

    input_paths: list[Path] = []
    seen_stems: dict[str, Path] = {}
    for raw in args.inputs:
        p = Path(raw).resolve()
        if not p.is_file():
            print(f"输入文件不存在: {raw}", file=sys.stderr)
            return 1
        if p.stem in seen_stems:
            print(
                f"输入文件名 stem 冲突: {p.stem} ({seen_stems[p.stem]} vs {p})",
                file=sys.stderr,
            )
            return 1
        seen_stems[p.stem] = p
        input_paths.append(p)

    out_dir_override = Path(args.out_dir).resolve() if args.out_dir else None
    if out_dir_override:
        out_dir_override.mkdir(parents=True, exist_ok=True)

    gpus = [g.strip() for g in args.gpu.split(",") if g.strip()]
    if not gpus:
        print("--gpu 不能为空", file=sys.stderr)
        return 1

    created_session = False
    if args.reuse_session:
        session = args.reuse_session
        should_stop = False
    else:
        session = args.session or f"podcast-{uuid.uuid4().hex[:6]}"
        should_stop = not args.keep

    def _handle_signal(signum, _frame):
        print(f"\n[colab_podcast] 收到信号 {signum}，准备退出并清理...", file=sys.stderr, flush=True)
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    try:
        if not args.reuse_session:
            provision_gpu(args.auth, session, gpus)
            created_session = True

        remote_inputs: list[str] = []
        for local_path in input_paths:
            remote_path = f"/content/{local_path.name}"
            run_cmd(colab_base(args.auth) + ["upload", "-s", session, str(local_path), remote_path])
            remote_inputs.append(remote_path)

        exec_cmd = colab_base(args.auth) + [
            "exec",
            "-s", session,
            "--timeout", "0",
            "--env", f"PODCAST_INPUTS={','.join(remote_inputs)}",
            "--env", f"SPLIT_BY_SECTION={'0' if args.no_split else '1'}",
            "-f", str(WORKER_SCRIPT),
        ]
        run_cmd(exec_cmd)

        downloaded: list[Path] = []
        for local_path in input_paths:
            mp3_name = f"{local_path.stem}_moss.mp3"
            remote_mp3 = f"/content/podcast_out/{mp3_name}"
            target_dir = out_dir_override if out_dir_override else local_path.parent
            local_mp3 = target_dir / mp3_name
            run_cmd(colab_base(args.auth) + ["download", "-s", session, remote_mp3, str(local_mp3)])
            downloaded.append(local_mp3)

        print("\n[colab_podcast] 全部完成，本地成品：", flush=True)
        for mp3 in downloaded:
            size_kb = mp3.stat().st_size / 1024 if mp3.exists() else 0.0
            print(f"  - {mp3} ({size_kb:.1f} KB)", flush=True)
        return 0
    finally:
        if created_session and should_stop:
            stop_session(args.auth, session)
        elif created_session and not should_stop:
            print(
                f"\n[colab_podcast] 实例 '{session}' 已保留，用完请务必释放：\n"
                f"  colab --auth={args.auth} stop -s {session}",
                flush=True,
            )


if __name__ == "__main__":
    raise SystemExit(main())
