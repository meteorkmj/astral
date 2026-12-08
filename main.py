"""Astral Age Sprint entry: hands the judge the keyframes sheet.

Copies keyframes.jpg (the 8-still sheet of video.mp4, made with the exact
commands from the bounty RULES.txt) to /output/entry.png and prints the path.
Standard library only.
"""
import os
import shutil

out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
shutil.copyfile(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg"),
    out,
)
print(out)
