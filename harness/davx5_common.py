"""DAVx5 companion setup for TeamA cases (etar-1904, jtx-1366/1583).

51299079459 etar: generic setup_server_login never tapped
'Login with URL and user name' on the Generic-login list, so no
account form ever appeared. This walks the real DAVx5 flow screen by
screen, dumping each: entry -> Base URL/user/pass -> Login ->
collection enable (checkbox near label) -> sync.
Made-up accounts only."""
import os, time
from common import *  # noqa: F401,F403


def _edits(r):
    return [n for n in nodes(r) if "EditText" in n.get("class", "")]


def setup_davx5(tag, app_url, collections=(), apk_path=None):
    # apk_path: davx5-3159 where DAVx5 itself is buggy/fixed arm and the
    # companion APK is the editor; default keeps companion=DAVx5 cases.
    apk = apk_path or os.environ.get("COMPANION_APK", "")
    if apk and not os.path.exists(apk):
        apk = ""
    if not apk:
        raise RuntimeError("companion gate: COMPANION_APK=DAVx5 4.4.3.2-ose")
    install_discover(apk, tag + "-davx5", "at.bitfire.davdroid")
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "WRITE_CONTACTS", "GET_ACCOUNTS", "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", "at.bitfire.davdroid",
            f"android.permission.{perm}")
    launch("at.bitfire.davdroid", tag + "-davx5")
    for step in range(14):
        r = dump(f"{tag}-davx5-step{step}")
        r = dismiss_dialogs(r, tag)
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        print("DAVX5", step, texts(r), flush=True)
        # Require Base URL: 51724832518 (DAVx5 4.3.1) Add-account
        # preselects 'Login with email address' (Email/Password edits,
        # no Base URL); the old Password alternative mistook it for
        # the URL form and typed the server URL into the email field.
        # 4.4.3.2 URL form always shows Base URL/User name/Password.
        # Without it, fall through and tap 'Login with URL and user
        # name' below to select/enter the URL form first.
        if _edits(r) and "Base URL" in t:
            break
        acted = False
        # 51301785749 screenshot: radio preselected, Continue button
        # at bottom advances; tapping the radio label does nothing.
        labs = (["Continue"] if "Generic login" in t else []) + \
            ["Login with URL and user name", "Add account",
             "Get started", "Continue", "Next"]
        for lab in labs:
            if exact_nodes(r, lab):
                try_tap([], [lab], tag + "-davx5-entry")
                time.sleep(2); acted = True; break
        if not acted:
            # FAB / + add-account button (unlabeled, bottom-right)
            cands = [n for n in nodes(r) if n.get("clickable") == "true"
                     and center(n)[0] > 800 and center(n)[1] > 1800]
            if cands:
                tap_node(cands[-1]); time.sleep(2); continue
            raise RuntimeError(f"davx5 gate: no entry to account form ui={texts(r)}")
    # account form: 51304707737 Compose semantics expose shifting
    # EditTexts; set_field overwrote Base URL with the user name.
    # Coordinate-fill from label positions (screenshot-locked:
    # Base URL ~y538, User name ~y970, Password ~y1140).
    r = dump(tag + "-davx5-form"); print("DAVX5 FORM", texts(r), flush=True)
    def label_y(lab, default):
        hit = exact_nodes(r, lab)
        return center(hit[0])[1] if hit else default
    # davx5-3159 explore 51734015899: DAVx5 4.5.22 form moved down
    # (Base URL edit y856-1024, User y1024-1192, Password below);
    # label-offset coords typed PASS into User field. Prefer the
    # EditText bounds themselves, sorted top-to-bottom.
    edits = sorted(_edits(r), key=lambda n: center(n)[1])
    print("DAVX5 EDITS", [(n.get("text"), n.get("bounds")) for n in edits],
          flush=True)
    if len(edits) >= 3:
        fields = [(app_url, center(edits[0])[1], "server"),
                  (USER, center(edits[1])[1], "user"),
                  (PASS, center(edits[2])[1], "pass")]
    else:
        fields = [(app_url, label_y("Base URL", 480) + 60, "server"),
                  (USER, label_y("User name", 970), "user"),
                  (PASS, label_y("Password", 1080) + 60, "pass")]
    for val, y, name in fields:
        adb("shell", "input", "tap", "540", str(y)); time.sleep(1)
        clear_field(); type_value(val); time.sleep(0.5)
        dump(tag + f"-davx5-{name}-typed")
        # keyboard shifts/scrolls the form; restore layout before
        # tapping the next field at its pre-keyboard coordinates
        hide_kb(); time.sleep(1)
    hide_kb()
    r = dump(tag + "-davx5-filled-check")
    print("DAVX5 FILLED CHECK", texts(r), flush=True)
    hide_kb(); dump(tag + "-davx5-filled")
    tap_any(["login", "connect"], ["Login", "Log in", "Connect"],
            tag + "-davx5-login")
    for i in range(10):
        time.sleep(4)
        r = dump(f"{tag}-davx5-after{i}")
        r = dismiss_dialogs(r, tag)
        print("DAVX5 AFTER", i, texts(r), flush=True)
        t = " ".join((x[0] or "") for x in texts(r))
        if i >= 4 and ("Login with URL" in t or ("Base URL" in t and _edits(r))):
            raise RuntimeError(f"davx5 login gate: still on login form ui={texts(r)}")
        # account-name screen (51307583306): Finish creates account
        if exact_nodes(r, "Finish"):
            tap_any([], ["Finish"], tag + "-davx5-finish")
            time.sleep(3); continue
        # account / collection list reached?
        if any(k in t for k in ("CALDAV", "CARDDAV", "CalDAV", "CardDAV",
                                "Collections", "Contacts",
                                "Personal", "parity1366", "parity1583")):
            break
    # enable collections: tap row/checkbox for each named collection.
    # Tabs (CALDAV) may need selecting first for calendar/task lists.
    for coll in collections:
        tab_tapped = False
        for attempt in range(4):
            r = dump(f"{tag}-davx5-coll-{coll}-{attempt}")
            print("DAVX5 COLL", coll, texts(r), flush=True)
            if exact_nodes(r, coll) or find(r, substr=coll):
                # checkbox near the label if present, else tap row
                cands = exact_nodes(r, coll) or find(r, substr=coll)
                ly = center(cands[0])[1]
                checks = [n for n in nodes(r)
                          if n.get("checkable") == "true"
                          and abs(center(n)[1] - ly) < 140]
                if checks:
                    if checks[0].get("checked") != "true":
                        tap_node(checks[0]); time.sleep(2)
                    else:
                        print("davx5 collection already enabled", coll,
                              flush=True)
                else:
                    tap_node(cands[0]); time.sleep(2)
                break
            # 4.4.3.2 tabs are mixed-case CalDAV/CardDAV; contacts
            # collections live under CardDAV, calendars/tasks CalDAV.
            tabs = (["CARDDAV", "CardDAV"] if "contact" in coll.lower()
                    else ["CALDAV", "CalDAV"])
            if not tab_tapped and any(exact_nodes(r, tb) for tb in tabs):
                tab_tapped = True
                try_tap([], tabs, tag + "-davx5-tab")
                time.sleep(2); continue
            swipe("up", tag + "-davx5-coll-scroll")
        dump(f"{tag}-davx5-coll-{coll}-done")
    davx5_sync(tag)
    dump(tag + "-davx5-ready")


def davx5_sync(tag):
    launch("at.bitfire.davdroid", tag + "-davx5-sync")
    time.sleep(2)
    r = dump(tag + "-davx5-sync-ui")
    print("DAVX5 SYNC UI", texts(r), flush=True)
    # sync affordance: exact labels, else top-right icon area
    if not try_tap([], ["Sync now", "Synchronize now", "Sync",
                        "Synchronize"], tag + "-davx5-sync-tap"):
        # overflow menu may hold 'Sync now'
        if try_tap(["more", "overflow"], ["More options"],
                   tag + "-davx5-overflow"):
            time.sleep(1.5); dump(tag + "-davx5-overflow-open")
            try_tap([], ["Sync now", "Synchronize now", "Sync"],
                    tag + "-davx5-sync-tap2")
    time.sleep(10); dump(tag + "-davx5-synced")
