"""Final assembly: captions (SRT), concatenation, audio mux, captioned copy, and QC measurements.

Run: /home/user/movie-venv/bin/python -m engine.assemble
"""
from __future__ import annotations

import json
import re
import subprocess

from .common import AUDIO_DIR, EDIT_DIR, FINAL_DIR, QC_DIR, SCENES_DIR, SUBS_DIR, load_timeline

TITLE = "Pip_and_the_Vanishing_Puddle"


def ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def balanced(text):
    """Split into two lines of similar length at a word boundary (no orphan words)."""
    words = text.split()
    best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
    return [" ".join(words[:best]), " ".join(words[best:])]


def build_srt():
    tl = load_timeline()
    cues = []
    for b in tl["blocks"]:
        for ln in b["lines"]:
            st = b["start"] + ln["start"]
            cues.append([st, st + ln["dur"], ln["text"]])
    for i, c in enumerate(cues):
        nxt = cues[i + 1][0] if i + 1 < len(cues) else 300.0
        c[1] = min(c[1] + 0.35, nxt - 0.05)          # hold briefly so short lines can be read
    SUBS_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for i, (s, e, text) in enumerate(cues, 1):
        lines = balanced(text) if len(text) > 42 else [text]
        out.append(f"{i}\n{ts(s)} --> {ts(e)}\n" + "\n".join(lines) + "\n")
    path = SUBS_DIR / f"{TITLE}.en.srt"
    path.write_text("\n".join(out))
    return path, len(cues)


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def assemble():
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    EDIT_DIR.mkdir(parents=True, exist_ok=True)
    blocks = [SCENES_DIR / f"B{i:02d}.mp4" for i in range(1, 31)]
    missing = [b.name for b in blocks if not b.exists()]
    if missing:
        raise SystemExit(f"missing blocks: {missing}")
    lst = EDIT_DIR / "concat.txt"
    lst.write_text("".join(f"file '{b}'\n" for b in blocks))
    video = EDIT_DIR / "video_only.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(video)])
    master = FINAL_DIR / f"{TITLE}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(AUDIO_DIR / "master.wav"),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-ac", "2", "-t", "300", "-movflags", "+faststart",
         "-metadata", "title=Pip and the Vanishing Puddle", "-metadata:s:a:0", "language=eng", str(master)])
    srt, n = build_srt()
    style = ("FontName=Quicksand,Bold=1,FontSize=15,PrimaryColour=&H00FFFFFF,OutlineColour=&H00402A10,"
             "BackColour=&H64000000,BorderStyle=1,Outline=2.2,Shadow=0.8,MarginV=26,Alignment=2")
    captioned = FINAL_DIR / f"{TITLE}_captioned.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(master), "-vf", f"subtitles={srt}:force_style='{style}'",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "copy", "-movflags", "+faststart", str(captioned)])
    return master, captioned, srt, n


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size,bit_rate:stream=codec_type,codec_name,profile,width,height,r_frame_rate,"
             "pix_fmt,sample_rate,channels,nb_frames", "-of", "json", str(path)])
    return json.loads(r.stdout)


def qc(path):
    rep = {"file": path.name, "probe": probe(path)}
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf",
                        "blackdetect=d=0.08:pix_th=0.06", "-af", "silencedetect=noise=-45dB:d=1.5,ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    err = r.stderr
    rep["black_segments"] = [(float(a), float(b)) for a, b in
                             re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)]
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    rep["silences_over_1_5s_below_-45dB"] = list(zip(starts, ends))
    summ = err[err.rfind("Summary:"):]
    for key, pat in (("integrated_lufs", r"I:\s+(-?[\d.]+) LUFS"), ("lra_lu", r"LRA:\s+([\d.]+) LU"),
                     ("true_peak_dbfs", r"Peak:\s+(-?[\d.]+) dBFS")):
        m = re.search(pat, summ)
        rep[key] = float(m.group(1)) if m else None
    return rep


def contact_sheet(path, out):
    """One frame from the middle of every block: a 6x5 grid for visual continuity review."""
    sel = "+".join(f"eq(n\\,{240 * i + 120})" for i in range(30))
    run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vf",
         f"select='{sel}',scale=320:-1,tile=6x5:padding=4:color=black", "-vsync", "vfr",
         "-frames:v", "1", str(out)])


def main():
    master, captioned, srt, n = assemble()
    QC_DIR.mkdir(parents=True, exist_ok=True)
    report = {"master": qc(master), "captioned": qc(captioned), "caption_cues": n}
    (QC_DIR / "qc_measurements.json").write_text(json.dumps(report, indent=1))
    contact_sheet(master, QC_DIR / "contact_sheet_final.jpg")
    for k in ("master", "captioned"):
        r = report[k]
        f = r["probe"]["format"]
        print(k, f"{float(f['duration']):.3f}s", f"{int(f['size']) / 1e6:.1f} MB",
              "LUFS", r["integrated_lufs"], "TP", r["true_peak_dbfs"],
              "black", r["black_segments"], "silence", r["silences_over_1_5s_below_-45dB"])
    print("caption cues:", n)


if __name__ == "__main__":
    main()
