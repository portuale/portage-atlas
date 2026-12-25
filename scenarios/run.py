"""Run the scenarios and say which differences found by the comparison are still there.

    python -B scenarios/run.py [--rows 167,173,154-160] [--backlog 1377,1286-1290] [PATH-TO-emerge]

Without --rows or --backlog every row is checked, which takes over ten minutes. --rows takes rows of
reports/portuale-compare-pilot.md, --backlog Portuale's numbers for them (scenarios/backlog.tsv).
Each line names the case's log and the command; in the log, "[run N]" marks that command. "present": Portuale still
behaves as reported. "gone": it no longer does (read the run before calling it fixed).
"unclear": the run failed where the check needs a plan.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Read, not imported: atlas.build needs the parsers, which only the venv has.
with open(os.path.join(ROOT, "atlas", "build.py")) as f:
    COMMIT = re.search(r'^COMMIT = "([0-9a-f]+)"', f.read(), re.M)[1]


class Run:
    def __init__(self, raw):
        # A real merge records both sides and the files of each ROOT: the checks read Portuale's.
        self.cmd = shlex.join(raw["argv"]) if "argv" in raw else raw.get("cmd", "")
        raw = raw.get("portuale", raw)
        self.files = raw.get("files", {})
        self.ok, self.out = raw["rc"] == 0, raw["out"]
        rows = re.findall(r"^\[(ebuild|binary)[^\]]*\]\s+([^\s:]+)", self.out, re.M)
        self.plan = [(kind, cpv) for kind, cpv in rows]
        self.cpvs = [cpv for _, cpv in rows]


def has(*cpvs):
    return lambda r: any(c in r.cpvs for c in cpvs)


def lacks(cpv):
    return lambda r: cpv not in r.cpvs


def fails(r):
    return not r.ok


def works(r):
    return r.ok


def says(text):
    return lambda r: text in r.out


def silent_about(text):
    return lambda r: text not in r.out


def before(first, second):
    return lambda r: r.cpvs.index(first) < r.cpvs.index(second)


def file_says(path, text):
    return lambda r: text in r.files.get(path, "")


def file_lacks(path, text):
    return lambda r: path in r.files and text not in r.files[path]


def is_dir(path, mode):
    return lambda r: r.files.get(path) == "dir " + mode


def has_path(path):
    return lambda r: path in r.files


def lacks_path(path):
    return lambda r: bool(r.files) and path not in r.files


def messages_hold(text):
    """The end-of-run elog block, not the output of the phase itself, has the text."""
    return lambda r: text in r.out.partition("Messages for package")[2]


def before_text(first, second):
    return lambda r: first in r.out and r.out.index(first) < r.out.index(second)


def final_build_too_early(r):
    last = max(i for i, c in enumerate(r.cpvs) if c == "sys-apps/systemd-1")
    return last < r.cpvs.index("net-misc/curl-2")


# number: (case, index of the run in the case, check, the check needs a successful run)
CHECKS = {
    1: ("g1_rb_atom", 0, lacks("dev-libs/b-1"), True),
    2: ("g1_rb_cascade", 1, has("dev-libs/c-1", "dev-libs/d-1"), True),
    3: ("g1_rb_binary", 0, lambda r: ("binary", "dev-libs/b-1") in r.plan, True),
    4: ("g4_rebuild", 2, has("dev-libs/b-1"), True),
    5: ("g4_rebuild", 7, lacks("dev-libs/b-1"), True),
    6: ("g3_oldbin", 3, fails, False),
    7: ("g3_slotop", 1, fails, False),
    8: ("g3_slotop", 2, lambda r: "was not rebuilt" in r.out and ("binary", "app-misc/p-1-2") in r.plan, True),
    9: ("g1_ignored_binary", 0, fails, False),
    10: ("g1_ignored_notice", 0, lambda r: "ignored due to" not in r.out, True),
    11: ("g1_abi_binary", 1, fails, False),
    12: ("g2_slotmove", 0, fails, False),
    13: ("g2_virt", 0, has("dev-java/sun-1.5"), True),
    14: ("g3_virt2", 2, fails, False),
    15: ("g2_adds", 2, fails, False),
    16: ("g4_cycle_child", 1, final_build_too_early, True),
    17: ("g3_ign", 5, lambda r: "circular dependencies" in r.out and "before their runtime" in r.out, False),
    18: ("g4_similar", 0, fails, False),
    19: ("g6_slotscan", 0, works, False),
    20: ("g7_orarm", 0, has("dev-libs/lib-2"), True),
    21: ("g7_completeauto", 1, has("dev-libs/b-2"), True),
    22: ("g5_greedy_or", 0, lacks("dev-libs/a-1.1"), True),
    23: ("g8_solve_indirect", 0, has("dev-libs/z-1"), True),
    24: ("g8_solve_cross", 1, lambda r: r.ok and {"dev-libs/x-1", "dev-libs/z-2"} <= set(r.cpvs), False),
    25: ("g8_solve_cross", 1, lambda r: "dev-libs/x-2 (ebuild)" in r.out and "dev-libs/z-2 (ebuild)" not in r.out, True),
    26: ("g6_minor", 0, lambda r: {"dev-libs/b-1", "dev-libs/b-2"} <= set(r.cpvs), True),
    27: ("g6_order", 1, before("sys-apps/portage-2", "dev-libs/a-1"), True),
    28: ("g6_fetch", 0, works, False),
    29: ("g9_slotprobe mask", 0, fails, False),
    30: ("g9_probecascade", 0, lacks("dev-libs/d-1"), True),
    31: ("g7_selfdep", 3, lacks("dev-libs/a-2"), True),
    32: ("g7_bindeps", 0, fails, False),
    33: ("g7_bindeps", 3, fails, False),
    34: ("g8_bpo", 3, fails, False),
    35: ("g8_args", 0, says("invalid atom"), False),
    36: ("g8_args", 3, fails, False),
    37: ("g8_world", 0, fails, False),
    38: ("g5_nokw2", 0, works, False),
    39: ("g9_autounmask two", 0, silent_about("REQUIRED_USE"), False),
    40: ("g6_maskmsg", 0, says("masked by: package.mask"), False),
    41: ("g6_blockmsg", 0, lambda r: "[blocks B" in r.out and "pulled in by" not in r.out, False),
    42: ("g5_pkgmask", 0, has("dev-libs/a-1"), True),
    43: ("g7_rootdeps", 0, has("dev-libs/t-1"), True),
    44: ("g8_uii", 0, lambda r: r.ok and not r.cpvs and "masked" not in r.out, False),
    45: ("g8_resume", 5, has("dev-libs/c-1"), True),
    46: ("g8_resume", 4, before("dev-libs/a-1", "dev-libs/c-1"), True),
    47: ("g8_resume_repo", 0, lambda r: "USE=" not in r.out and "::" not in r.out, True),
    48: ("g8_resume", 2, has("dev-libs/a-1"), True),
    49: ("g5_changedslot", 0, lambda r: ("binary", "dev-libs/a-1") in r.plan, True),
    50: ("g9_probeopts", 0, has("dev-libs/b-1"), True),
    51: ("g10_chost", 1, has("dev-libs/a-2"), True),
    52: ("g11_slotbt newparent", 2, lambda r: "dev-libs/b-2" in r.cpvs and ("binary", "dev-libs/a-1") in r.plan, True),
    53: ("g11_slotbt bins_bare", 0, has("dev-libs/b-1"), True),
    54: ("g10_invalid", 0, has("dev-libs/a-2"), True),
    55: ("g13_bootdep need", 0, works, False),
    56: ("g13_bootdep top", 0, before("dev-libs/top-1", "dev-libs/a-1"), True),
    57: ("g14_quickpkg", 0, works, False),
    58: ("g13_cdrepo", 0, has("dev-libs/a-1"), True),
    59: ("g11_use requse", 0, says("Change USE: +foo"), False),
    60: ("g10_requse_world", 0, fails, False),
    61: ("g10_ebvis2", 0, fails, False),
    62: ("g10_slotfb_depclean", 0, fails, False),
    63: ("g13_reinst kw", 1, fails, False),
    64: ("g12_sets nested", 0, says("set 'system' not found"), False),
    65: ("g12_sets dynamic", 0, says("set 'module-rebuild' not found"), False),
    66: ("g14_virtdepth", 0, lacks("dev-libs/q-2"), True),
    67: ("g13_orvis gone", 0, has("dev-libs/b-1"), True),
    68: ("g13_orvis_new gone", 0, has("dev-libs/b-1"), True),
    69: ("g12_probe norevbump", 2, lacks("app-misc/b-1"), True),
    70: ("g12_license", 0, silent_about("masked by LICENSE changes"), True),
    71: ("g14_instmask_dep", 0, silent_about("installed packages are masked"), True),
    72: ("g14_instmask", 2, silent_about("installed packages are masked"), True),
    73: ("g14_provided", 0, says("pulled in by 'args'"), True),
    74: ("g14_binchdeps", 0, silent_about("ignored due to changed dependencies"), True),
    75: ("g10_invalid", 5, lambda r: "masked by: LICENSE)" in r.out and "expected" not in r.out, False),
    76: ("g10_ebvis", 4, silent_about("ebuild not available"), False),
    77: ("g12_nodeps", 4, silent_about("have been skipped"), True),
    78: ("g13_cdrepo", 1, says("Detected ebuild dependency change"), True),
    79: ("g15_orbatch", 0, has("app/c-1"), True),
    80: ("g15_depclean", 0, says("=app/a-1 =app/b-1"), True),
    81: ("g15_orbatch", 4, has("virtual/v-1"), True),
    82: ("g15_provided", 0, has("app/a-1"), True),
    83: ("g16_parents", 2, says('USE="bar -foo"'), True),
    84: ("g16_formats2", 9, has("dev-libs/a-1"), True),
    85: ("g16_incr", 24, says("masked by: ~x86 keyword"), False),
    86: ("g16_penv", 2, says('VIDEO_CARDS="-x -y"'), True),
    87: ("g16_incr", 12, says('VIDEO_CARDS="-x -y"'), True),
    88: ("g16_order", 0, says('USE="foo"'), True),
    89: ("g16_env 9", 0, says("MYENVD unset"), True),
    90: ("g16_env 9", 0, says("\nD="), True),
    91: ("g16_env 5", 0, says("PORTDIR unset"), True),
    92: ("g16_incr", 32, says("[|"), True),
    93: ("g16_validate", 7, has("dev-libs/a-1"), True),
    94: ("g15_binarm", 2, fails, False),
    95: ("g15_virtarm", 0, fails, False),
    96: ("g15_depclean", 2, fails, False),
    97: ("g15_overlap", 0, fails, False),
    98: ("g15_demoted", 0, fails, False),
    99: ("g15_orbatch3", 8, lacks("app/p-1"), True),
    100: ("g16_lic_stack", 2, says("FREE license"), False),
    101: ("g16_lic", 6, says("MIT license"), False),
    102: ("g16_lic", 8, says("MIT license"), False),
    103: ("g16_restrict_stack", 0, says("masked by: PROPERTIES"), False),
    104: ("g16_parents", 14, says("# comment: No such file"), False),
    105: ("g15_orbatch2", 9, says('satisfy "app/missing"'), False),
    106: ("g16_parents", 5, has("dev-libs/a-1"), True),
    107: ("g16_lic", 11, says("(masked by: RESTRICT)"), False),
    108: ("g16_lic", 1, silent_about("license group"), True),
    109: ("g16_validate", 1, silent_about("INVALID ACCEPT_KEYWORDS"), True),
    110: ("g16_validate", 2, silent_about("BINPKG_FORMAT"), True),
    111: ("g16_validate", 3, silent_about("not a symlink"), True),
    112: ("g16_penv", 6, silent_about("non-existent"), True),
    113: ("g16_vars", 0, says("bar -foo"), True),
    114: ("g18_sets", 1, works, False),
    115: ("g18_sel", 18, works, False),
    116: ("g17_misc", 3, works, False),
    117: ("g17_collide", 2, works, False),
    118: ("g17_collide", 9, works, False),
    119: ("g18_files", 1, works, False),
    120: ("g19_env syntax", 0, file_says("/etc/profile.env", "COLON_SEPARATED"), True),
    121: ("g19_env syntax", 6, file_says("/etc/profile.env", "1#no"), True),
    122: ("g19_env stack", 3, file_says("/etc/profile.env", "/a:"), True),
    123: ("g19_env ldso", 1, file_lacks("/etc/ld.so.conf", "# mine"), True),
    124: ("g20_dirmodes", 3, is_dir("/usr", "0o700"), True),
    125: ("g20_dirmodes", 10, is_dir("/var/spool/g20d", "0o755"), True),
    126: ("g18_sel", 5, file_says("/var/lib/portage/world_sets", "@mine"), True),
    127: ("g18_sel", 9, file_lacks("/var/lib/portage/world", "dev-libs/a"), True),
    128: ("g17_config", 17, has_path("/etc/._cfg0000_.keep_a"), True),
    129: ("g17_config2", 2, lacks_path("/etc/._cfg0000_a.conf"), True),
    130: ("g20_unmergetmp", 1, file_says("/prerm", "/var/tmp/portage"), True),
    131: ("g18_stale4", 3, file_says("/prerm-ran", "STAMP=first"), True),
    132: ("g19_dir", 1, fails, False),
    133: ("g19_path", 1, fails, False),
    134: ("g17_collide", 13, fails, False),
    135: ("g18_sel", 14, fails, False),
    136: ("g18_cmd", 1, fails, False),
    137: ("g20_corrupt", 14, fails, False),
    138: ("g20_corrupt", 74, fails, False),
    139: ("g20_corrupt", 29, fails, False),
    140: ("g18_backup", 1, fails, False),
    141: ("g20_badslot", 1, fails, False),
    142: ("g20_quickpkg", 11, fails, False),
    143: ("g20_quickpkg", 14, fails, False),
    144: ("g17_config", 3, fails, False),
    145: ("g20_cfgnotice", 1, silent_about("needs updating"), True),
    146: ("g17_collide", 3, silent_about("overwrite"), True),
    147: ("g20_auxget", 1, says("a b\n\n\n\ntest"), True),
    148: ("g19_plib2 registry", 6, silent_about("Error loading"), True),
    149: ("g19_plib unmerge", 2, silent_about(">>> needed"), True),
    150: ("g20_badline", 1, silent_about("ERROR:"), True),
    151: ("g20_corrupt", 57, silent_about("Invalid db entry"), True),
    152: ("g17_types", 17, silent_about("inside the image directory"), True),
    153: ("g20_quickpkg", 10, works, False),
    154: ("g23_exit0_empty", 3, lacks_path("/usr/s/x"), True),
    155: ("g24_reinst_use", 1, file_says("/log", "off\\npostinst USE_foo=off"), True),
    156: ("g21_tworepos", 2, file_says("/var/db/pkg/dev-libs/a-1/USE", "bar"), True),
    157: ("g21_binhostvar", 16, fails, False),
    158: ("g21_binhostvar", 10, has_path("/usr/share/a/f1"), True),
    159: ("g23_resume", 3, file_lacks("/var/db/pkg/dev-libs/a-1/USE", "foo"), True),
    160: ("g23_edit", 1, file_says("/usr/s/x", "install v1"), True),
    161: ("g23_testdeps", 2, fails, False),
    162: ("g23_test", 10, says("usetest=no"), True),
    163: ("g23_requse", 1, works, False),
    164: ("g23_mode", 0, says("modes 755 755"), True),
    165: ("g24_postinstall", 0, file_says("/usr/lib64/libfoo.la", "-L/usr/lib64 -L/usr/lib64"), True),
    166: ("g24_xdg", 0, lacks_path("/usr/share/applications/mimeinfo.cache"), True),
    167: ("g22_distdir", 2, fails, False),
    168: ("g22_fetch", 2, fails, False),
    169: ("g22_fetch", 13, fails, False),
    170: ("g21_bad", 5, says("not an xpak"), False),
    171: ("g22_tamper2", 0, fails, False),
    172: ("g21_binhostvar", 1, says("appears unsigned"), False),
    173: ("g22_binhost_control", 1, fails, False),
    174: ("g23_test", 7, fails, False),
    175: ("g23_metafail", 2, silent_about("depend phase"), True),
    176: ("g22_fetch2", 1, says("saved [512000/512000]"), True),
    177: ("g21_remote", 5, silent_about("_checksum_failure_"), False),
    178: ("g21_idx", 25, fails, False),
    179: ("g23_log", 0, lambda r: "Messages for package" in r.out and not messages_hold("e-pretend")(r), True),
    180: ("g23_die dsig declass dtop", 0, silent_about("called `exit`"), False),
    181: ("g23_hooks", 0, silent_about("@@ success hook"), True),
    182: ("g24_helpers", 0, silent_about("Invalid token"), True),
    183: ("g23_qa", 0, silent_about("Unrecognized configure options"), True),
    184: ("g24_postinstall", 4, silent_about(".desktop files"), True),
    185: ("g24_post", 0, before_text("Messages for package", "(2 of 2)"), True),
    186: ("g24_hooks", 5, says("dev-libs/a-1:: failed"), True),
    187: ("g22_fetch2", 7, silent_about("No known mirror"), False),
    188: ("g21_idx", 9, says("Size of downloads: 10 KiB"), True),
    189: ("g21_select", 20, silent_about("masked"), False),
    190: ("g23_env", 4, lambda r: r.files["/var/db/pkg/dev-libs/a-1/a-1.ebuild"].startswith("file 0o600"), True),
    191: ("g25_worldslot", 0, lambda r: r.files['/var/lib/portage/world'].endswith("'dev-libs/c\\n'"), True),
    192: ("g26_keepgoing", 7, lambda r: not r.ok and '/usr/share/a/x' not in r.files, False),
    193: ("g25_config", 1, says('Configuring pkg'), True),
    194: ("g26_pretend", 2, lambda r: not r.ok and '/usr/share/a/x' in r.files, False),
    195: ("g27_bootstrap_requse", 1, says('BUILD a USE=[]'), True),
    196: ("g28_dispatch", 7, file_says('/etc/y.yaml', 'b: 1\\nc: 2'), True),
    197: ("g28_dispatch", 0, has_path('/usr/share/conf/._cfg0000_a'), False),
    198: ("g28_dispatch", 6, is_dir('/etc/config-archive/etc/private', '0o755'), True),
    199: ("g28_bin", 0, says('no native helper for'), False),
    200: ("g25_optarg", 58, says('no ebuilds to satisfy "y"'), False),
    201: ("g25_eqy", 58, says('not yet implemented'), False),
    202: ("g25_args", 15, says('unrecognized arguments'), False),
    203: ("g25_removal", 16, says('invalid atom'), False),
    204: ("g26_pretend", 1, lambda r: not r.ok and '/usr/share/a/x' not in r.files, False),
    205: ("g26_resume2", 6, says('failed packages already reported'), False),
    206: ("g28_emaint", 1, says('invalid JSON'), False),
    207: ("g28_portageq", 1, says("Invalid atom: 'a'"), False),
    208: ("g25_depclean", 8, says('Not unmerging package sys-apps/portage'), False),
    209: ("g28_dispatch", 5, lacks_path('/hooklog'), True),
    210: ("g28_dispatch", 4, fails, False),
    211: ("g28_dispatch", 3, fails, False),
    212: ("g27_solver2", 1, lambda r: 'dev-libs/l[x]' in r.out and 'installed in' not in r.out, False),
    213: ("g27_plan_use", 1, says('USE="x -z"'), False),
    214: ("g27_solve", 0, says('=dev-libs/l-1 x'), False),
    215: ("g27_cycle", 6, lambda r: 'have been masked' in r.out and 'circular' not in r.out, False),
    216: ("g27_solver2", 7, says('<dev-libs/l-2 required by'), False),
    217: ("g27_solve", 12, says('rS'), False),
    218: ("g27_nofetch", 0, silent_about('Fetch instructions'), True),
    219: ("g27_list", 7, says('[ebuild '), True),
    220: ("g25_search_amd64", 0, says('*  dev-libs/pmasked\n'), True),
    221: ("g25_search_amd64", 0, says('new testing'), True),
    222: ("g25_search", 6, says('Applications found : 0'), True),
    223: ("g25_info", 1, says('\nUSE="foo"\n'), True),
    224: ("g25_pretendact", 5, lambda r: 'module-rebuild' in r.out and 'ocaml-rebuild' not in r.out, True),
    225: ("g25_askno", 1, says('Number removed:'), False),
    226: ("g25_askno", 4, says('No packages found'), True),
    227: ("g25_ask", 20, says("dev-libs/bad-1::'"), False),
    228: ("g25_sched", 0, says('NICE=0 IO=none'), True),
    229: ("g26_log", 3, lambda r: '[bed] /var/log:' in r.out and 'emerge.log' not in r.out, True),
    230: ("g26_resume_buildpkg", 1, silent_about('Creating binpkg'), True),
    231: ("g26_resume3", 1, silent_about('>>> Jobs:'), True),
    232: ("g26_pretend", 3, says('>>> Failed to emerge dev-libs/pre-1'), False),
    233: ("g26_resume3", 0, says('emerge: emerge:'), False),
    234: ("g28_portageq", 33, says('dev-libs/a-1'), True),
    235: ("g28_portageq", 39, says("Invalid atom: '--help'"), False),
}


def numbers(spec):
    """'7,12-14' -> {7, 12, 13, 14}"""
    out = set()
    for part in spec.split(","):
        first, _, last = part.partition("-")
        out.update(range(int(first), int(last or first) + 1))
    return out


def filed():
    """row -> Portuale backlog number, or "-"."""
    with open(os.path.join(ROOT, "scenarios/backlog.tsv")) as f:
        return {int(row): number for row, number in (line.split() for line in f if not line.startswith("#"))}


def select(option, spec, table):
    """The rows an option names; a number without a row is an error."""
    wanted = numbers(spec)
    if option == "--rows":
        found = {row: row for row in CHECKS}
    else:
        found = {row: int(number) for row, number in table.items() if number != "-"}
    unknown = sorted(wanted - set(found.values()))
    if unknown:
        sys.exit(f"{option}: no check for {', '.join(map(str, unknown))}")
    return {row for row, number in found.items() if number in wanted}


def log_name(case):
    return "_".join(case.split()) + ".log"


def run_case(case, env, tmp):
    name, *args = case.split()
    result = os.path.join(tmp, log_name(case)[:-4] + ".json")
    log = result[:-5] + ".log"
    with open(log, "w") as f:
        rc = subprocess.run([sys.executable, "-B", "-W", "ignore", os.path.join(ROOT, "scenarios/cases", name + ".py"), *args],
                            cwd=ROOT, env=dict(env, CMP_JSON=result), stdout=f, stderr=subprocess.STDOUT).returncode
    if rc:
        print(f"case {case} stopped with status {rc}, see {log}")
    try:
        with open(result) as f:
            return [Run(x) for x in json.load(f)]
    except OSError:
        return []


def main():
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, ".cache", "src-" + COMMIT[:12], "lib"))
    args = sys.argv[1:]
    table, wanted = filed(), set()
    while args[:1] in (["--rows"], ["--backlog"]):
        if len(args) < 2:
            sys.exit(f"{args[0]} needs a list, such as 167,173,154-160")
        wanted |= select(args[0], args[1], table)
        args = args[2:]
    wanted = wanted or CHECKS.keys()
    if args:
        env["PORTUALE_EMERGE"] = os.path.abspath(args[0])
    tmp = tempfile.mkdtemp(prefix="scenarios-")
    runs, count = {}, {"present": 0, "gone": 0, "unclear": 0}
    for number, (case, index, check, needs_ok) in CHECKS.items():
        if number not in wanted:
            continue
        if case not in runs:
            runs[case] = run_case(case, env, tmp)
        r = runs[case][index] if index < len(runs[case]) else None
        if r is None or (needs_ok and not r.ok):
            state = "unclear"
        else:
            state = "present" if check(r) else "gone"
        count[state] += 1
        number_filed = table.get(number, "-")
        label = "-" if number_filed == "-" else "#" + number_filed
        print(f"{number:3}  {state:8} {label:6} {log_name(case)} [run {index}] {r.cmd if r else '(not recorded)'}")
    print(count, "logs in", tmp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
