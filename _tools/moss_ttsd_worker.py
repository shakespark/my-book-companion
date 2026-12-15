#!/usr/bin/env python3
"""MOSS-TTSD (v1.0) remote worker for Google Colab CLI (`colab exec`).

Inputs (via env vars or default directories on Colab VM):
  PODCAST_INPUTS: comma-separated remote .txt paths (default: all *.txt in /content/podcast_in)
  PODCAST_OUT_DIR: output directory for MP3s (default: /content/podcast_out)
  SPLIT_BY_SECTION: "1" (default) to split on '---' and concat with 1.0s silence

Produces `<PODCAST_OUT_DIR>/<stem>_moss.mp3` normalized to -16 LUFS, 128k MP3.
"""

import glob
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

MOSS_DIR = Path("/content/MOSS-TTSD")
REF_DIR = Path("/content/ref_repo")
SETUP_MARKER = MOSS_DIR / ".deps_installed_v1"

SPK_MAP = {"陈": "[S1]", "宁": "[S2]"}
DIGITS = str.maketrans("0123456789", "零一二三四五六七八九")


def run_stream(cmd, cwd=None, env=None):
    print(f"[worker] $ {' '.join(cmd)}", flush=True)
    proc = subprocess.Popen(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Command failed (exit {rc}): {' '.join(cmd)}")


def normalize_years(text: str) -> str:
    return re.sub(
        r"(?<!\d)(1\d{3}|20\d{2})\s*年",
        lambda m: m.group(1).translate(DIGITS) + "年",
        text,
    )


def parse_to_moss_segments(path: Path, split_by_section: bool) -> list[str]:
    segs, cur = [], []
    for raw in path.read_text(encoding="utf-8").splitlines():
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        if ln == "---":
            if split_by_section and cur:
                segs.append("".join(cur))
                cur = []
            continue
        m = re.match(r"(\S)：(.+)", ln)
        if not m or m[1] not in SPK_MAP:
            raise ValueError(f"无法解析行 ({path}): {ln}")
        txt = normalize_years(m[2].strip())
        cur.append(f"{SPK_MAP[m[1]]}{txt}")
    if cur:
        segs.append("".join(cur))
    return segs


def main():
    # 1. GPU check
    run_stream(["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader"])

    # 2. Clone & install MOSS-TTSD dependencies (idempotent across calls in same session)
    if not MOSS_DIR.exists():
        run_stream(["git", "clone", "--depth", "1", "https://github.com/OpenMOSS/MOSS-TTSD.git", str(MOSS_DIR)])

    if not SETUP_MARKER.exists():
        run_stream(
            [
                sys.executable, "-m", "pip", "install", "-q",
                "--extra-index-url", "https://download.pytorch.org/whl/cu128",
                "-r", "requirements.txt",
            ],
            cwd=str(MOSS_DIR),
        )
        run_stream([sys.executable, "-m", "pip", "install", "-q", "soundfile"], cwd=str(MOSS_DIR))
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-q", "-y", "torchvision"], check=False)
        SETUP_MARKER.write_text("ok\n", encoding="utf-8")
        print("[worker] 依赖安装完成。", flush=True)
    else:
        print("[worker] 复用已安装依赖。", flush=True)

    # 3. Prepare & normalize male/female reference audios to -18 LUFS, 24kHz mono
    if not REF_DIR.exists():
        run_stream(["git", "clone", "--depth", "1", "https://github.com/Soul-AILab/SoulX-Podcast.git", str(REF_DIR)])

    ref_cfg = json.loads((REF_DIR / "example/podcast_script/script_mandarin.json").read_text(encoding="utf-8"))
    spks = ref_cfg["speakers"]
    if isinstance(spks, dict):
        ks = list(spks.keys())
        male_info = next(
            (spks[k] for k in ks if "male" in str(spks[k]).lower() and "female" not in str(spks[k]).lower()),
            spks[ks[-1]],
        )
        female_info = next((spks[k] for k in ks if "female" in str(spks[k]).lower()), spks[ks[0]])
    else:
        male_info = next(
            (s for s in spks if "male" in str(s).lower() and "female" not in str(s).lower()),
            spks[-1],
        )
        female_info = next((s for s in spks if "female" in str(s).lower()), spks[0])

    raw_male = REF_DIR / (male_info.get("prompt_audio") or male_info.get("ref_audio"))
    raw_female = REF_DIR / (female_info.get("prompt_audio") or female_info.get("ref_audio"))
    male_txt = male_info.get("prompt_text") or male_info.get("ref_text")
    female_txt = female_info.get("prompt_text") or female_info.get("ref_text")

    refs_dir = MOSS_DIR / "work_refs"
    refs_dir.mkdir(exist_ok=True)
    norm_male = "work_refs/male_norm.wav"
    norm_female = "work_refs/female_norm.wav"
    for src, dst_rel in [(raw_male, norm_male), (raw_female, norm_female)]:
        dst = MOSS_DIR / dst_rel
        if not dst.exists():
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-af", "loudnorm=I=-18:TP=-1.5:LRA=7",
                    "-ar", "24000", "-ac", "1", str(dst),
                ],
                check=True,
            )
    print(f"[worker] 参考音频就绪: {norm_male}, {norm_female}", flush=True)

    # 4. Discover input .txt files & build JSONL
    inputs_env = os.environ.get("PODCAST_INPUTS", "").strip()
    if inputs_env:
        txt_files = [Path(p.strip()) for p in inputs_env.split(",") if p.strip()]
    else:
        txt_files = sorted(Path("/content/podcast_in").glob("*.txt"))

    if not txt_files:
        raise FileNotFoundError("未找到输入文稿（请设置 PODCAST_INPUTS 或上传到 /content/podcast_in/*.txt）")

    split_by_section = os.environ.get("SPLIT_BY_SECTION", "1") != "0"
    out_dir = Path(os.environ.get("PODCAST_OUT_DIR", "/content/podcast_out"))
    out_dir.mkdir(parents=True, exist_ok=True)

    work_moss = MOSS_DIR / "work_moss"
    work_moss.mkdir(exist_ok=True)

    records, job_meta = [], []
    for f in txt_files:
        stem = f.stem
        segs = parse_to_moss_segments(f, split_by_section=split_by_section)
        start_idx = len(records)
        for seg_text in segs:
            records.append(
                {
                    "base_path": str(MOSS_DIR),
                    "text": seg_text,
                    "prompt_audio_speaker1": norm_male,
                    "prompt_text_speaker1": male_txt,
                    "prompt_audio_speaker2": norm_female,
                    "prompt_text_speaker2": female_txt,
                }
            )
        job_meta.append((stem, start_idx, len(segs)))
        print(f"[worker] 已准备 {stem} -> {len(segs)} 段, 总字符 {sum(len(s) for s in segs)}", flush=True)

    jsonl_path = work_moss / "podcast.jsonl"
    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )

    # 5. Run MOSS-TTSD v1.0 inference
    raw_out_dir = MOSS_DIR / "outputs_moss"
    if raw_out_dir.exists():
        shutil.rmtree(raw_out_dir)
    raw_out_dir.mkdir(exist_ok=True)

    cmd = [
        sys.executable, "inference.py",
        "--model_path", "OpenMOSS-Team/MOSS-TTSD-v1.0",
        "--codec_model_path", "OpenMOSS-Team/MOSS-Audio-Tokenizer",
        "--input_jsonl", str(jsonl_path),
        "--save_dir", str(raw_out_dir),
        "--mode", "voice_clone_and_continuation",
        "--batch_size", "1",
        "--max_new_tokens", "6000",
        "--text_normalize",
        "--sample_rate_normalize",
    ]
    env = {**os.environ, "PYTHONPATH": str(MOSS_DIR), "PYTHONUNBUFFERED": "1"}
    run_stream(cmd, cwd=str(MOSS_DIR), env=env)

    # 6. Merge segments & export -16 LUFS 128k MP3
    all_wavs = sorted(
        glob.glob(f"{raw_out_dir}/**/*.wav", recursive=True),
        key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)],
    )
    print(f"[worker] 生成 wav 数量: {len(all_wavs)}", flush=True)

    for stem, start_idx, count in job_meta:
        part_wavs = all_wavs[start_idx : start_idx + count]
        if not part_wavs:
            raise RuntimeError(f"未找到 {stem} 对应的 wav，请检查 {raw_out_dir}")

        out_mp3 = out_dir / f"{stem}_moss.mp3"
        if len(part_wavs) == 1:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-i", part_wavs[0],
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:a", "libmp3lame", "-b:a", "128k", str(out_mp3),
                ],
                check=True,
            )
        else:
            sil = raw_out_dir / "seg_sil.wav"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", "1.0", str(sil),
                ],
                check=True,
            )
            lst = raw_out_dir / f"{stem}_list.txt"
            lines = []
            for i, w in enumerate(part_wavs):
                lines.append(f"file '{os.path.abspath(w)}'\n")
                if i + 1 < len(part_wavs):
                    lines.append(f"file '{os.path.abspath(sil)}'\n")
            lst.write_text("".join(lines), encoding="utf-8")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:a", "libmp3lame", "-b:a", "128k", str(out_mp3),
                ],
                check=True,
            )

        dur = subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(out_mp3),
            ],
            text=True,
        ).strip()
        size_kb = out_mp3.stat().st_size / 1024
        print(f"[worker] DONE: {out_mp3} ({float(dur):.1f}s, {size_kb:.1f} KB)", flush=True)


if __name__ == "__main__":
    main()
