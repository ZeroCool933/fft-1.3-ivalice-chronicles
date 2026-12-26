#!/usr/bin/env python3
"""Makes the mod from three things of yours: the PS1 disc, the FFT 1.3.0.8 patch and the installed game. They are only read.

    python build.py --disc "Final Fantasy Tactics (USA).bin" --patch FFT_1.3.0.8.ppf --game "D:/Games/FFT Ivalice Chronicles"

The result is dist/. Copy what is inside into the folder of the game."""
import argparse, hashlib, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
EXPECT = json.load(open(os.path.join(ROOT, "expected.json")))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--disc", required=True, help="PS1 disc, USA, one track, 2352-byte sectors (.bin)")
    a.add_argument("--patch", required=True, help="FFT_1.3.0.8.ppf")
    a.add_argument("--game", required=True, help="folder with FFT_enhanced.exe")
    a.add_argument("--no-loader", action="store_true", help="only the data, do not compile version.dll")
    a.add_argument("--force", action="store_true", help="go on with files other than the tested ones")
    o = a.parse_args(); game = os.path.abspath(o.game)
    wrong = []
    for name, path in (("disc", o.disc), ("patch", o.patch), ("FFT_enhanced.exe", os.path.join(game, "FFT_enhanced.exe")), ("FFT_classic.exe", os.path.join(game, "FFT_classic.exe"))):
        if not os.path.isfile(path): sys.exit(f"not found: {name}: {path}")
        if sha(path) != EXPECT["inputs"][name]: wrong.append(name)
    if wrong:
        print("not the version this was tested with:", ", ".join(wrong))
        if not o.force: sys.exit("nothing was made (--force goes on; the checks inside may still stop it)")
    os.chdir(ROOT)
    for d in ("work/nx", "dist/data/enhanced"): os.makedirs(d, exist_ok=True)
    env = dict(os.environ, FFT_GAME=game, FFT_DISC=os.path.abspath(o.disc), PYTHONIOENCODING="utf-8", PYTHONPATH=os.pathsep.join([os.path.join(ROOT, "gen")] + [p for p in [os.environ.get("PYTHONPATH")] if p]))
    def run(what, *cmd):
        print("-", what, flush=True); r = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode: sys.exit((r.stdout + r.stderr)[-3000:] + f"\nfailed: {what}")
    py = lambda what, script, *x: run(what, sys.executable, "gen/" + script + ".py", *x)
    py("disc with 1.3 (work/)", "aplicar", os.path.abspath(o.patch), "work/fft-1.3.bin")
    run("texts and drawings of the game (work/)", sys.executable, "-c", """
from pac import Pac,G
p=Pac(G+'data/enhanced/0004.en.pac')
for n in p.e:
    if n.endswith('.nxd') and '/' not in n: open('work/nx/'+n,'wb').write(p.read(n))
open('work/g2d.dat','wb').write(Pac(G+'data/enhanced/0007.pac').read('ffto/g2d.dat'))""")
    py("rules, Classic", "ivalice_codigo"); py("rules, Enhanced", "ivalice_codigo_enh")
    py("data, Classic", "ivalice_gen"); py("data, Enhanced", "ivalice_gen_enh")
    shutil.move("dist/0012.pac", "dist/data/enhanced/0012.pac")
    if not o.no_loader:
        run("loader: configure", "cmake", "-S", "loader", "-B", "work/loader", "-A", "x64"); run("loader: compile", "cmake", "--build", "work/loader", "--config", "Release")
        shutil.copy("work/loader/Release/version.dll", "dist/version.dll")
    bad = [f for f, h in EXPECT["outputs"].items() if sha("dist/" + f) != h]
    print("different from the tested build: " + ", ".join(bad) if bad else "the data is identical to the tested build")
    print("ready: copy what is inside dist/ into", game)
    return bool(bad)

if __name__ == "__main__": sys.exit(main())
