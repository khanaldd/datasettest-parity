#!/usr/bin/env python3
"""linkwarden-1621: first Chrome share of B after background process kill
creates duplicate of previously saved A; second share creates proper B.
Then organise B (name/collection/tag/description). Wrong A_count=2,
right A_count=1, B identical. Explore first (variants), lock if
deterministic. Full: buggy x3 / fixed x3 / second-route (relaunch route).
Made-up accounts only."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from linkwarden_common import (PKG, URL_A, URL_B, seed, get, wait_counts,
                               login_app, share_from_chrome, home_and_kill,
                               organise_b)


def setup_with_a(apk, tag):
    """Seed, install, log in, force-stop, share A from Chrome so A is the
    previously saved link and the task's original intent. Returns before."""
    s = seed(tag)
    install_discover(apk, tag, PKG)
    login_app(tag, s["user"])
    adb("shell", "am", "force-stop", PKG); time.sleep(2)
    share_from_chrome(URL_A, tag + "-share-a")
    before = wait_counts(tag + "-after-a",
                         lambda c: c["A_count"] >= 1, timeout=40)
    print(tag, "before (A previously saved)", before, flush=True)
    if before["A_count"] != 1:
        raise RuntimeError(f"seed share A failed: {before}")
    return before


def arm(apk, tag, second=False):
    """Main route: kill (task kept) -> share B; second share only if B
    absent (reporter-prescribed). Second-route: kill -> relaunch app from
    launcher (restored original share) -> share B once. Then organise B."""
    before = setup_with_a(apk, tag)
    home_and_kill(tag)
    if second:
        adb("shell", "am", "start", "-a", "android.intent.action.MAIN",
            "-c", "android.intent.category.LAUNCHER", "-p", PKG)
        time.sleep(6)
        r = dump(tag + "-relaunched")
        print("RELAUNCHED UI", texts(r), flush=True)
        stage = wait_counts(tag + "-after-relaunch",
                            lambda c: c["A_count"] >= 2, timeout=25)
        print(tag, "stage after relaunch", stage, flush=True)
        share_from_chrome(URL_B, tag + "-share-b")
        stage = wait_counts(tag + "-after-b",
                            lambda c: c["B_count"] >= 1, timeout=40)
    else:
        share_from_chrome(URL_B, tag + "-share-b1")
        stage = wait_counts(tag + "-after-b1",
                            lambda c: c["A_count"] >= 2 or c["B_count"] >= 1,
                            timeout=40)
        print(tag, "stage after first B share", stage, flush=True)
        if stage["B_count"] == 0:
            print(tag, "B absent after first share; sharing B a second time",
                  flush=True)
            share_from_chrome(URL_B, tag + "-share-b2")
            stage = wait_counts(tag + "-after-b2",
                                lambda c: c["B_count"] >= 1, timeout=40)
            print(tag, "stage after second B share", stage, flush=True)
    if stage["B_count"] == 0:
        after = get()
        print(tag, "B never saved; after", after, flush=True)
        return {"tag": tag, "before": before, "after": after}
    # ensure app foreground on dashboard before organising
    adb("shell", "am", "start", "-a", "android.intent.action.MAIN",
        "-c", "android.intent.category.LAUNCHER", "-p", PKG)
    time.sleep(4); dump(tag + "-pre-organise")
    organise_b(tag)
    after = wait_counts(tag + "-final",
                        lambda c: c["B_name"] == "Parity Linkwarden 1621",
                        timeout=30)
    after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}


def explore(apk, label):
    """Variant probes on one APK: V1 main (kill->share B), V2 relaunch,
    each fresh seed+install. Counts printed per stage; organise in V1."""
    results = []
    for variant, second in (("v1-share-after-kill", False),
                            ("v2-relaunch-after-kill", True)):
        tag = f"explore-{label}-{variant}"
        try:
            results.append(arm(apk, tag, second=second))
        except Exception as e:
            print("EXPLORE VARIANT FAIL", tag, repr(e), flush=True)
            try:
                print(tag, "counts at failure", get(), flush=True)
            except Exception as e2:
                print("counts fail", e2, flush=True)
            results.append({"tag": tag, "before": None,
                            "after": {"error": str(e)[:300]}})
    return results


if __name__ == "__main__":
    mode = os.environ.get("MODE", "full")
    if mode == "explore":
        res = explore(os.environ["BUGGY_APK"], "buggy")
        json.dump(res, open(os.path.join(
            os.environ.get("EVIDENCE_DIR", "evidence"),
            "app-results.json"), "w"), indent=2)
        print(json.dumps(res, indent=2))
    elif mode == "explore-fixed":
        res = explore(os.environ["FIXED_APK"], "fixed")
        json.dump(res, open(os.path.join(
            os.environ.get("EVIDENCE_DIR", "evidence"),
            "app-results.json"), "w"), indent=2)
        print(json.dumps(res, indent=2))
    else:
        run_main(arm)
