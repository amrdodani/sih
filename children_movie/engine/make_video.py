"""Render all 30 blocks to children_movie/scenes/Bxx.mp4 in parallel (4 workers).

Run: /home/user/movie-venv/bin/python -m engine.make_video [--force] [B01 B02 ...]
"""
from __future__ import annotations

import sys
import time
from multiprocessing import Pool

from .common import SCENES_DIR


def _one(bid):
    from .blocks import BLOCKS
    from .render import Voices, render_block
    out = SCENES_DIR / f"{bid}.mp4"
    t = time.time()
    render_block(bid, BLOCKS[bid], out, Voices())
    return bid, time.time() - t


def main():
    force = "--force" in sys.argv
    picks = [a for a in sys.argv[1:] if a.startswith("B")]
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    bids = picks or [f"B{i:02d}" for i in range(1, 31)]
    todo = [b for b in bids if force or picks or not (SCENES_DIR / f"{b}.mp4").exists()]
    t0 = time.time()
    with Pool(4) as pool:
        for bid, dt in pool.imap_unordered(_one, todo):
            print(f"{bid} rendered in {dt:.0f}s", flush=True)
    print(f"done {len(todo)} blocks in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
