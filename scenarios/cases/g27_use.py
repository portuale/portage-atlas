import sys; sys.path.insert(0, "scenarios"); from merge import *

eb = {
 "dev-libs/a-1": {"IUSE": "f1 f2 f3 gone1 gone2 video_cards_x video_cards_y forced masked"},
 "dev-libs/a-2": {"IUSE": "f1 f2 f3 +f10 f9 video_cards_x video_cards_y forced masked python_targets_p3_9 python_targets_p3_10 test"},
}
cfg = {"package.use": "dev-libs/a f1 gone1 video_cards_x\n",
       "profile/use.force": "forced\n", "profile/use.mask": "masked\n"}
mc = 'USE_EXPAND="VIDEO_CARDS PYTHON_TARGETS"\n'
def change(root):
    pass
for opts in (["-pv"], ["-p"], ["-pv", "--alphabetical"], ["-pq"], ["-pvq"]):
    merge_case("upgrade " + " ".join(opts),
        [["=dev-libs/a-1", "--color=n", "-q"], ["=dev-libs/a-2", "--color=n", *opts]], eb, make_conf=mc, config=cfg)
