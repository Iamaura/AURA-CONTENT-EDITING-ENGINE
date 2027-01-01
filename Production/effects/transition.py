#!/usr/bin/env python3
"""Play any GL transition (MIT, gl-transitions contributors) between two clips.

  transition.py --list [word]
  transition.py --fx GlitchMemories --controls
  transition.py --fx GlitchMemories --a one.mov --a-out 12.4 --b two.mov --b-in 3 --out move_v001.mov
      [--frames 20] [--set name=value] [--fps 30] [--size 1080x1920]
  transition.py --sheet sheet.jpg --a-still a.png --b-still b.png --fx One --fx Two ...

Runs on the Mac's own graphics chip with no window. Output is ProRes without sound.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import worldbreak  # noqa: E402
import moderngl  # noqa: E402
import numpy as np  # noqa: E402

PACK = "Private/Library/Assets/Motion-Elements/ast-github-gl-transitions/938f483816ad/original/transitions"
UNIFORM = re.compile(r"^\s*uniform\s+(\w+)\s+(\w+)\s*(?:=\s*([^;]+))?;\s*(?://\s*=?\s*(.*))?$", re.M)


def folder():
    return looks.workspace.safe_local(PACK)


def shader(name):
    path = folder() / f"{name}.glsl"
    if not re.fullmatch(r"[\w .-]+", name) or not path.is_file():
        raise ValueError(f"No transition named {name!r}. Use --list")
    return path.read_text(encoding="utf-8")


def numbers(text):
    text = re.sub(r"\b(?:[ib]?vec[234]|float|int)\b", "", text.split("//")[0])
    text = text.replace("true", "1").replace("false", "0")
    out = []
    for part in re.findall(r"-?\d*\.?\d+(?:e-?\d+)?(?:\s*/\s*\d*\.?\d+)?", text):
        a, _, b = part.partition("/")
        out.append(float(a) / float(b) if b else float(a))
    return out


def controls(src):
    """Name -> (type, default numbers). Defaults sit in comments, as the collection's format requires."""
    return {n: (t, numbers(a or b or "")) for t, n, a, b in UNIFORM.findall(src) if t != "sampler2D"}


class Player:
    def __init__(self, name, w, h, values=None, ctx=None):
        src = shader(name)
        self.size = (w, h)
        self.ctx = ctx or moderngl.create_standalone_context(require=330)
        spec = controls(src)
        if re.search(r"uniform\s+sampler2D", src):
            raise ValueError(f"{name} needs an extra picture; not supported")
        for k in values or {}:
            if k not in spec:
                raise ValueError(f"{name} has no control named {k!r}. It has: {', '.join(spec) or 'none'}")
        body = UNIFORM.sub(lambda m: f"uniform {m[1]} {m[2]};", src)
        body = re.sub(r"^\s*#version.*$", "", body, flags=re.M)
        self.prog = self.ctx.program(
            vertex_shader="#version 330\nin vec2 p; out vec2 _uv; void main(){ _uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }",
            fragment_shader="#version 330\nin vec2 _uv; out vec4 _out; uniform sampler2D from, to; uniform float progress, ratio;\n"
            "vec4 getFromColor(vec2 uv){ return texture(from, uv); }\nvec4 getToColor(vec2 uv){ return texture(to, uv); }\n"
            + body + "\nvoid main(){ _out = transition(_uv); }")
        for k, (t, default) in spec.items():
            v = numbers(values[k]) if values and k in values else default
            if k not in self.prog or not v:
                continue
            n = {"vec2": 2, "ivec2": 2, "vec3": 3, "vec4": 4}.get(t, 1)
            v = (v * n)[:n] if len(v) < n else v[:n]
            v = [int(x) for x in v] if t in ("int", "bool", "ivec2") else v
            self.prog[k].value = tuple(v) if n > 1 else v[0]
        if "ratio" in self.prog:
            self.prog["ratio"].value = w / h
        quad = self.ctx.buffer(np.float32([-1, -1, 3, -1, -1, 3]).tobytes())
        self.vao = self.ctx.vertex_array(self.prog, [(quad, "2f", "p")])
        self.fbo = self.ctx.framebuffer([self.ctx.texture(self.size, 4)])
        self.tex = [self.ctx.texture(self.size, 3, dtype="f4") for _ in "ab"]
        for i, n in enumerate(("from", "to")):
            self.tex[i].repeat_x = self.tex[i].repeat_y = False
            if n in self.prog:
                self.prog[n].value = i

    def frame(self, a, b, progress):
        for i, im in enumerate((a, b)):
            self.tex[i].write(np.ascontiguousarray(im[::-1], np.float32).tobytes())
            self.tex[i].use(i)
        if "progress" in self.prog:
            self.prog["progress"].value = progress
        self.fbo.use()
        self.ctx.clear()
        self.vao.render()
        w, h = self.size
        return np.frombuffer(self.fbo.read(components=3, alignment=1), np.uint8).reshape(h, w, 3)[::-1].astype(np.float32) / 255


def encoder(out, w, h, fps):
    return subprocess.Popen(["ffmpeg", "-nostdin", "-n", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                             "-r", fps, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=yuv422p10le",
                             "-c:v", "prores_ks", "-profile:v", "3", "-color_primaries", "bt709", "-color_trc", "bt709",
                             "-colorspace", "bt709", str(out)], stdin=subprocess.PIPE)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--list", nargs="?", const="")
    p.add_argument("--fx", action="append", default=[])
    p.add_argument("--controls", action="store_true")
    for k in ("--a", "--b", "--out", "--sheet", "--a-still", "--b-still"):
        p.add_argument(k)
    p.add_argument("--a-out", type=float)
    p.add_argument("--b-in", type=float)
    p.add_argument("--frames", type=int, default=20)
    p.add_argument("--fps", default="30")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--set", action="append", default=[])
    a = p.parse_args()
    if a.list is not None:
        print("\n".join(sorted(f.stem for f in folder().glob("*.glsl")
                               if not f.name.startswith("._") and a.list.lower() in f.stem.lower())))
        return 0
    if not a.fx:
        raise ValueError("Choose a transition with --fx, or use --list")
    if a.controls:
        for k, (t, v) in controls(shader(a.fx[0])).items():
            print(k, t, v)
        return 0
    if a.sheet:
        w, h = 216, 384
        A, B = (looks.load(x, (w, h)) for x in (a.a_still, a.b_still))
        ctx, tiles, bad = moderngl.create_standalone_context(require=330), [], []
        for name in a.fx:
            try:
                row = np.hstack([Player(name, w, h, ctx=ctx).frame(A, B, t) for t in (.3, .6)])
            except (ValueError, moderngl.Error) as e:
                bad.append(f"{name}: {str(e).strip().splitlines()[0]}")
                continue
            row = looks.label(row, name[:34], .5)
            tiles.append(row)
        if not tiles:
            raise ValueError("Nothing could be drawn: " + "; ".join(bad))
        cols = min(6, len(tiles))
        tiles += [tiles[0] * 0] * (-len(tiles) % cols)
        looks.save(a.sheet, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))
        print(a.sheet, *[f"skipped {x}" for x in bad], sep="\n")
        return 0
    if None in (a.a, a.a_out, a.b, a.b_in, a.out):
        raise ValueError("A move needs --a, --a-out, --b, --b-in and --out")
    out = Path(a.out).resolve()
    if out.exists():
        raise ValueError(f"{out} already exists. Use a new version number")
    w, h = map(int, a.size.split("x"))
    play = Player(a.fx[0], w, h, dict(x.split("=", 1) for x in a.set))
    one = worldbreak.decode(a.a, a.a_out - a.frames / worldbreak.eval_rate(a.fps), a.frames, a.fps, w, h)
    two = worldbreak.decode(a.b, a.b_in, a.frames, a.fps, w, h)
    enc = encoder(out, w, h, a.fps)
    for i, (x, y) in enumerate(zip(one, two, strict=True)):
        enc.stdin.write(np.uint8(play.frame(x, y, i / (a.frames - 1)) * 255 + .5).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise ValueError("Could not write the movie")
    print(out)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, moderngl.Error) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
