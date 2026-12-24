# Full output of the refusals where the filtered view of g22_tamper showed nothing for Portuale.
import sys; sys.argv.append("none"); exec(open("scenarios/cases/g22_tamper.py").read())
for name, path in variants():
    if name not in ("no_manifest", "unlisted_member", "manifest_empty", "truncated_half"):
        continue
    for reader in ("portage", "portuale"):
        rc, out, s = install(reader, path, MC, EB, show=False)
        print("####", name, reader, rc)
        print(out[-700:])
