"""Feed the same inputs to Portage and to Portuale's primitive harnesses and report differences.

    python3 -B scenarios/fuzz.py HARNESS-DIR [REPO] [PYTHON-HARNESS-DIR]

HARNESS-DIR holds versions-harness, atom-harness, use-reduce-harness and required-use-harness.
The inputs come from REPO's metadata/md5-cache (default /var/db/repos/gentoo) and from variants
made of them. The Python side is pmtest's python-harness, run on the Portage of atlas/build.py.
The random choices are seeded, so two runs on the same repository give the same inputs.
"""
import collections
import os
import random
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "atlas", "build.py")) as f:
    COMMIT = re.search(r'^COMMIT = "([0-9a-f]+)"', f.read(), re.M)[1]
CHECKOUT = os.path.join(ROOT, ".cache", "src-" + COMMIT[:12])

DEPKEYS = ("DEPEND", "RDEPEND", "BDEPEND", "PDEPEND", "IDEPEND")
SPLIT = re.compile(r"^(.*?)-(\d+(?:\.\d+)*[a-z]?(?:_(?:alpha|beta|pre|rc|p)\d*)*(?:-r\d+)?)$")
OPS = ("=", ">=", "<=", "<", ">", "~")


def corpus(repo):
    cache = os.path.join(repo, "metadata", "md5-cache")
    out = []
    for cat in sorted(os.listdir(cache)):
        d = os.path.join(cache, cat)
        if not os.path.isdir(d):
            continue
        for pf in sorted(os.listdir(d)):
            m = SPLIT.match(pf)
            if not m:
                continue
            with open(os.path.join(d, pf), errors="replace") as f:
                meta = dict(line.rstrip("\n").split("=", 1) for line in f if "=" in line)
            out.append((cat, m[1], m[2], meta))
    return out


def mutate(rng, s):
    if not s:
        return s
    i = rng.randrange(len(s))
    c = rng.choice("0123456789.-_*abrp:=!<>~[]()/?,+ ")
    return rng.choice((s[:i] + s[i + 1:], s[:i] + c + s[i:], s[:i] + c + s[i + 1:])).replace(" ", "")


def versions_lines(rng, entries):
    by_cp = collections.defaultdict(list)
    for cat, pn, ver, _ in entries:
        by_cp[cat + "/" + pn].append(ver)
    every = sorted({e[2] for e in entries})
    for vs in by_cp.values():
        for a in vs:
            for b in vs:
                if a < b:
                    yield f"vercmp {a} {b}"
    for _ in range(60000):
        a, b = rng.choice(every), rng.choice(every)
        yield f"vercmp {a} {b}"
        yield f"vercmp {a} {mutate(rng, a) or '1'}"
    for v in every:
        yield f"ververify {v}"
        for _ in range(4):
            yield f"ververify {mutate(rng, v) or '1'}"


def atom_lines(rng, entries):
    versions = collections.defaultdict(list)
    atoms = set()
    for cat, pn, ver, meta in entries:
        versions[cat + "/" + pn].append((ver, meta.get("SLOT", "0")))
        for key in DEPKEYS:
            atoms.update(t for t in meta.get(key, "").split() if "/" in t)
    atoms = sorted(atoms)
    for a in atoms:
        yield f"parse {a}"
    for a in rng.sample(atoms, min(20000, len(atoms))):
        m = mutate(rng, a)
        if m:
            yield f"parse {m}"
        for eapi in ("5", "7", "8"):
            yield f"parse --eapi {eapi} {a}"
    cps = sorted(cp for cp, v in versions.items() if len(v) > 1)
    for cp in cps:
        cands = [f"{cp}-{v}" + (f":{s}" if rng.random() < 0.6 else "") for v, s in versions[cp]]
        for _ in range(4):
            v, s = rng.choice(versions[cp])
            base = re.sub(r"-r\d+$", "", v)
            shape = rng.randrange(6)
            if shape == 0:
                atom = f"={cp}-{base.rsplit('.', 1)[0]}*"
            elif shape == 1:
                atom = f"{rng.choice(OPS)}{cp}-{base if rng.random() < 0.5 else v}"
            elif shape == 2:
                atom = f"{cp}:{s.split('/')[0]}"
            elif shape == 3:
                atom = f">={cp}-{v}:{s}"
            elif shape == 4:
                atom = f"={cp}-{v}-r0" if base == v else f"~{cp}-{base}"
            else:
                atom = f"!{rng.choice(OPS)}{cp}-{v}"
            yield f"match {atom} {' '.join(cands)}"


def flags_of(tokens):
    return sorted({t.lstrip("!").rstrip("?") for t in tokens if re.match(r"!?[\w+@-]+\??$", t)} - {""})


def pick(rng, flags):
    return ",".join(f for f in flags if rng.random() < 0.4) or "-"


def required_use_lines(rng, entries):
    seen = set()
    for _, _, _, meta in entries:
        ru = meta.get("REQUIRED_USE", "").split()
        iuse = tuple(sorted(f.lstrip("+-") for f in meta.get("IUSE", "").split()))
        if not ru or (tuple(ru), iuse) in seen:
            continue
        seen.add((tuple(ru), iuse))
        flags = flags_of(ru)
        text = " ".join(ru)
        declared = ",".join(iuse) or "-"
        for i in range(8):
            enabled = pick(rng, flags)
            yield f"{'reduce' if i % 2 else 'check'} {enabled} {declared} {text}"
        broken = list(ru)
        i = rng.randrange(len(broken))
        broken[i:i + 1] = rng.choice(([], [broken[i], broken[i]], [mutate(rng, broken[i]) or "("], ["()"], ["(", ")"]))
        if broken:
            yield f"check {pick(rng, flags)} {declared} {' '.join(broken)}"


def use_reduce_lines(rng, entries):
    seen = set()
    for _, _, _, meta in entries:
        iuse = ",".join(f.lstrip("+-") for f in meta.get("IUSE", "").split()) or "-"
        for key in DEPKEYS + ("LICENSE", "SRC_URI", "RESTRICT", "PROPERTIES"):
            text = meta.get(key, "")
            if "?" not in text and "(" not in text or text in seen:
                continue
            seen.add(text)
            tokens = text.split()
            flags = flags_of([t for t in tokens if t.endswith("?")])
            for mode in ("normal", "normal", "matchall", "matchnone"):
                yield f"reduce {mode} {pick(rng, flags)} {text}"
            if key in DEPKEYS:
                eapi = meta.get("EAPI", "8")
                yield f"validate {eapi} {iuse} {text}"
                broken = list(tokens)
                i = rng.randrange(len(broken))
                broken[i:i + 1] = rng.choice(([], [broken[i], broken[i]], [mutate(rng, broken[i]) or "("],
                                              ["()"], ["||", broken[i]], ["x?"]))
                if broken:
                    yield f"validate {eapi} {iuse} {' '.join(broken)}"
                    yield f"reduce normal {pick(rng, flags)} {' '.join(broken)}"


def affecting_lines(rng, entries):
    seen = set()
    for _, _, _, meta in entries:
        for key in DEPKEYS:
            text = meta.get(key, "")
            if "?" not in text or text in seen:
                continue
            seen.add(text)
            atoms = sorted({t for t in text.split() if "/" in t})
            for a in rng.sample(atoms, min(3, len(atoms))):
                yield f"affecting {a} {text}"


def run(command, lines, env):
    p = subprocess.run(command, input="".join(x + "\n" for x in lines), capture_output=True, text=True, env=env)
    out = p.stdout.split("\n")[:-1]
    if p.returncode or len(out) != len(lines):
        print(f"!!! {command[-2]}: status {p.returncode}, {len(out)} answers for {len(lines)} inputs")
        print(p.stderr[-1500:])
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    rust = os.path.abspath(sys.argv[1])
    repo = sys.argv[2] if len(sys.argv) > 2 else "/var/db/repos/gentoo"
    reference = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "..", "pmtest", "python-harness")
    env = dict(os.environ, PORTUALE_PORTAGE_CHECKOUT=CHECKOUT, PYTHONDONTWRITEBYTECODE="1")
    entries = corpus(repo)
    print(len(entries), "ebuilds read from", repo)
    out_dir = os.path.join(ROOT, "work", "fuzz")
    os.makedirs(out_dir, exist_ok=True)
    for name, make in (("versions", versions_lines), ("atom", atom_lines), ("affecting", affecting_lines),
                       ("required_use", required_use_lines), ("use_reduce", use_reduce_lines)):
        harness = "atom" if name == "affecting" else name
        lines = list(dict.fromkeys(make(random.Random(1), entries)))
        lines = [x for x in lines if "\t" not in x and x.split()]
        theirs = run([sys.executable, "-B", "-W", "ignore", os.path.join(reference, harness + "_harness.py"), "batch"], lines, env)
        ours = run([os.path.join(rust, harness.replace("_", "-") + "-harness"), "batch"], lines, env)
        diff = [(x, a, b) for x, a, b in zip(lines, theirs, ours) if a != b]
        kinds = collections.Counter(x.split()[0] for x in lines)
        bad = collections.Counter(x.split()[0] for x, _, _ in diff)
        print(f"{name}: " + ", ".join(f"{k} {bad[k]}/{n} differ" for k, n in kinds.items()))
        with open(os.path.join(out_dir, name + ".diff"), "w") as f:
            f.writelines(f"{x}\n  portage : {a}\n  portuale: {b}\n" for x, a, b in diff)
    print("differences in", out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
