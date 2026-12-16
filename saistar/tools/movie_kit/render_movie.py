#!/usr/bin/env python3
"""Render a LAMMPS trajectory of a mineral slab in water to web movies with OVITO.

Output, next to --out (default: the trajectory's folder name):
  NAME.mp4  (H.264, plays in every browser)   NAME.webm (VP9, smaller)   NAME_poster.png

Atom types get their element from the Masses section of a LAMMPS .data file
(found next to the trajectory, or given with --data), or from --types 1=Mg,2=Si,...

Check the type mapping first:  python render_movie.py frames.lammpstrj --dry_run
"""
import argparse, glob, os, shutil, subprocess, sys, tempfile

MASSES = {"H": 1.008, "C": 12.011, "O": 15.999, "Na": 22.990, "Mg": 24.305, "Al": 26.982, "Si": 28.086,
          "Cl": 35.45, "K": 39.098, "Ca": 40.078, "Fe": 55.845}
COLORS = {"Mg": (0.24, 0.71, 0.29), "Fe": (0.96, 0.51, 0.19), "Si": (0.26, 0.39, 0.85), "O": (0.90, 0.10, 0.29),
          "H": (1.0, 1.0, 1.0), "Cl": (1.0, 0.88, 0.10), "Na": (0.67, 0.36, 0.95), "Ca": (0.50, 0.50, 0.50),
          "Al": (0.75, 0.75, 0.85), "K": (0.55, 0.25, 0.85), "C": (0.35, 0.35, 0.35)}
RADII = {"H": 0.32, "O": 0.66, "Si": 0.9, "Mg": 0.85, "Fe": 0.85, "Cl": 0.95, "Na": 0.9, "Ca": 0.95, "Al": 0.85, "K": 1.0, "C": 0.7}


def element_of(mass):
    return min(MASSES, key=lambda e: abs(MASSES[e] - mass))


def types_from_data(path):
    """Map type id -> element from the Masses section of a LAMMPS data file."""
    out, inside = {}, False
    with open(path) as f:
        for line in f:
            s = line.split("#")[0].strip()
            if line.strip().startswith("Masses"):
                inside = True
                continue
            if inside:
                if not s:
                    if out:
                        break
                    continue
                parts = s.split()
                if not parts[0].isdigit():
                    break
                out[int(parts[0])] = element_of(float(parts[1]))
    return out


def find_data(traj):
    d = os.path.dirname(os.path.abspath(traj))
    for pattern in ("*.data", "*.lmp", "data.*"):
        hits = sorted(glob.glob(os.path.join(d, pattern)))
        if hits:
            return hits[0]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("traj", help="LAMMPS dump (.lammpstrj) or extxyz trajectory")
    ap.add_argument("--out", help="output path without extension (default: ./movies/<folder name>)")
    ap.add_argument("--data", help="LAMMPS .data file with a Masses section (default: search next to traj)")
    ap.add_argument("--types", help="explicit mapping, e.g. 1=Mg,2=Si,3=O,4=O,5=H")
    ap.add_argument("--dt_fs", type=float, default=1.0, help="MD timestep in fs, for the time label (default 1)")
    ap.add_argument("--every", type=int, default=10, help="use every Nth frame (default 10)")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--size", default="1280x720", help="frame size WxH (default 1280x720)")
    ap.add_argument("--rep", default="auto", help="periodic images along a,b,c, e.g. 1,2,1 (default auto: fill a 16:9 frame sideways)")
    ap.add_argument("--title", default="", help="optional title in the top-left corner")
    ap.add_argument("--bonds", action="store_true", help="draw Si-O and O-H bonds")
    ap.add_argument("--renderer", choices=["opengl", "tachyon"], default="opengl")
    ap.add_argument("--crf", type=int, default=24, help="H.264 quality, lower is better and larger (default 24)")
    ap.add_argument("--dry_run", action="store_true", help="print the type mapping and frame count, render nothing")
    a = ap.parse_args()

    from ovito.io import import_file
    from ovito.modifiers import ReplicateModifier, CreateBondsModifier
    from ovito.vis import Viewport, TextLabelOverlay

    pipe = import_file(a.traj)
    if a.types:
        mapping = {int(k): v.strip() for k, v in (p.split("=") for p in a.types.split(","))}
        source = "--types"
    else:
        data = a.data or find_data(a.traj)
        mapping = types_from_data(data) if data else {}
        source = data or "none found"
    dt_ps = a.dt_fs / 1000.0

    def style(frame, data):
        ptypes = data.particles_.particle_types_
        for t in list(ptypes.types):
            el = mapping.get(t.id) or (t.name if t.name in COLORS else None)
            if not el:
                continue
            mt = ptypes.type_by_id_(t.id)
            mt.name = el
            mt.color = COLORS.get(el, (0.6, 0.6, 0.6))
            mt.radius = RADII.get(el, 0.8)
        ts = data.attributes.get("Timestep", frame)
        data.attributes["TimeLabel"] = "t = %.1f ps   " % (ts * dt_ps)
        data.cell_.vis.enabled = False

    pipe.modifiers.append(style)
    w, h = (int(x) for x in a.size.lower().split("x"))
    if a.rep == "auto":
        cell = pipe.source.data.cell
        ly, lz = cell[1][1], cell[2][2]
        ny = max(1, min(8, round((w / h) * lz / ly)))
        a.rep = "1,%d,1" % ny
    nx, ny, nz = (int(x) for x in a.rep.split(","))
    if (nx, ny, nz) != (1, 1, 1):
        pipe.modifiers.append(ReplicateModifier(num_x=nx, num_y=ny, num_z=nz, adjust_box=True))
    if a.bonds:
        cb = CreateBondsModifier(mode=CreateBondsModifier.Mode.Pairwise)
        cb.set_pairwise_cutoff("Si", "O", 1.9)
        cb.set_pairwise_cutoff("O", "H", 1.15)
        pipe.modifiers.append(cb)

    n = pipe.source.num_frames
    d0 = pipe.compute(0)
    ptypes = d0.particles.particle_types
    counts = {}
    for tid in ptypes[...]:
        counts[int(tid)] = counts.get(int(tid), 0) + 1
    print("trajectory :", a.traj)
    print("frames     : %d (rendering every %d -> %d frames, %.1f s at %d fps)" % (n, a.every, (n + a.every - 1) // a.every, ((n + a.every - 1) // a.every) / a.fps, a.fps))
    print("atoms      : %d after %s replication" % (d0.particles.count, a.rep))
    print("types from :", source)
    for t in ptypes.types:
        print("  type %-3d -> %-3s  %7d atoms" % (t.id, t.name or "?", counts.get(t.id, 0)))
    print("time label :", d0.attributes["TimeLabel"], "(frame 0; set --dt_fs if wrong)")
    if any(t.name not in COLORS for t in ptypes.types):
        print("WARNING: some types have no element; pass --data or --types")
    if a.dry_run:
        return

    pipe.add_to_scene()
    vp = Viewport(type=Viewport.Type.Ortho, camera_dir=(1, 0, 0), camera_up=(0, 0, 1))
    vp.zoom_all(size=(w, h))
    vp.overlays.append(TextLabelOverlay(text="[TimeLabel]", alignment=0x0022, offset_x=-0.01, offset_y=-0.01, font_size=0.045, text_color=(1, 1, 1)))
    if a.title:
        vp.overlays.append(TextLabelOverlay(text=a.title + "   ", alignment=0x0021, offset_x=0.01, offset_y=-0.01, font_size=0.045, text_color=(1, 1, 1)))
    if a.renderer == "tachyon":
        from ovito.vis import TachyonRenderer
        renderer = TachyonRenderer()
    else:
        from ovito.vis import OpenGLRenderer
        renderer = OpenGLRenderer()

    out = a.out or os.path.join("movies", os.path.basename(os.path.dirname(os.path.abspath(a.traj))))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="ovito_frames_")
    print("rendering frames to", tmp, "...")
    vp.render_anim(filename=os.path.join(tmp, "f.png"), size=(w, h), fps=a.fps, every_nth=a.every,
                   background=(0.02, 0.043, 0.098), renderer=renderer)
    frames = sorted(glob.glob(os.path.join(tmp, "f*.png")))
    if not frames:
        sys.exit("no frames were rendered")
    shutil.copy(frames[0], out + "_poster.png")

    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    seq = sorted(frames)
    listfile = os.path.join(tmp, "list.txt")
    with open(listfile, "w") as f:
        for p in seq:
            f.write("file '%s'\nduration %f\n" % (p, 1.0 / a.fps))
    common = [ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listfile, "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=%d" % a.fps, "-an"]
    subprocess.run(common + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(a.crf), "-preset", "slow", "-movflags", "+faststart", out + ".mp4"], check=True)
    subprocess.run(common + ["-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-crf", "36", "-b:v", "0", out + ".webm"], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    for ext in (".mp4", ".webm", "_poster.png"):
        print("wrote %-40s %6.1f MB" % (out + ext, os.path.getsize(out + ext) / 1e6))


if __name__ == "__main__":
    main()
