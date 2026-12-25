#!/usr/bin/env python3
"""Team-B shared setup walkers (cases jtx/k9/kashcal/keepit/kitshn/
koharia/komelia/kore/lagrange/lespas). Explore-driven: every screen
dumped, exact labels only, made-up accounts only."""
import os, time
from common import *  # noqa: F401,F403

def flat(r):
    return " ".join(((n.get("text") or "") + " " + (n.get("content-desc") or ""))
                    for n in nodes(r))

def dismiss_anr(tag):
    r = dump(tag + "-immersive-probe")
    if exact_nodes(r, "Got it"):
        tap_exact(["Got it"], tag + "-got-it"); time.sleep(2)
    for i in range(5):
        r = dump(f"{tag}-anr{i}")
        if "isn't responding" in flat(r) or "isn’t responding" in flat(r):
            # Pixel Launcher ANR: Wait is inert across repeats
            # (koharia-72/lagrange-288/lespas-105); Close app kills
            # the launcher, app underneath continues.
            print("ANR dialog", tag, "round", i, flush=True)
            if i == 0 and try_tap([], ["Wait"], tag + "-anr-wait"):
                time.sleep(4); continue
            if try_tap([], ["Close app"], tag + "-anr-close"):
                time.sleep(4); continue
            time.sleep(3); continue
        return r
    return dump(tag + "-anr-done")

def tap_exact(labels, tag):
    r = dump(tag + "-probe")
    for lab in labels:
        if exact_nodes(r, lab):
            print("tap_exact", tag, lab, flush=True)
            try_tap([], [lab], tag); time.sleep(2.5); return lab
    return None

def fill_present(pairs, tag):
    """pairs: [(labels, value, name)] fill only if a matching label/field
    is on screen; returns set of filled names."""
    filled = set()
    for labels, val, name in pairs:
        r = dump(f"{tag}-{name}-probe")
        t = flat(r).lower()
        if not any(l.lower() in t for l in labels):
            continue
        try:
            set_field([l.lower().replace(" ", "") for l in labels], labels,
                      val, f"{tag}-{name}")
            filled.add(name); hide_kb()
        except Exception as e:
            print("fill_present miss", name, e, flush=True)
    return filled

def k9_setup(tag, imap_port, smtp_port, grant=True):
    """K-9 welcome (24.0: Get started) and old 5.108 permission/account
    flow. Stepwise: fill whatever fields exist, advance exact labels,
    stop when mailbox/subject UI appears or form exhausted."""
    if grant:
        for perm in ("READ_CONTACTS", "WRITE_CONTACTS",
                     "READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE",
                     "POST_NOTIFICATIONS", "READ_MEDIA_IMAGES",
                     "READ_MEDIA_VIDEO", "READ_MEDIA_AUDIO"):
            adb("shell", "pm", "grant", "com.fsck.k9",
                f"android.permission.{perm}")
    # Old targetSdk runtime-permission group screen.
    _perm_repeats = 0
    for step in range(44):
        # Legacy permission-review screen must be Continued before
        # dismiss_anr, which breaks it into a blank inert screen
        # (k9-1250 51387374513).
        r0 = dump(tag + f"-k9pre{step}")
        if "Choose what to allow" in flat(r0):
            print("k9 permission review Continue", step, flush=True)
            adb("shell", "input", "tap", "976", "2266")
            time.sleep(4); continue
        r = dismiss_anr(tag + f"-k9{step}")
        t = flat(r)
        print("K9 SETUP", step, texts(r)[:14], flush=True)
        if any(s in t for s in ("Parity original", "Parity draft")) and step > 2:
            break
        if "permissioncontroller" in str(texts(r)):
            # Blank grant screen (k9-1250 51370031509): Continue tap
            # inert across 40+ steps. Try Continue twice, then Cancel
            # (deny; app must proceed without contacts permission).
            _perm_repeats += 1
            print("k9 permissioncontroller screen repeat", _perm_repeats,
                  flush=True)
            if _perm_repeats == 1:
                tap_exact(["Continue"], tag + "-k9-perm-continue")
            elif _perm_repeats == 2:
                tap_exact(["Cancel"], tag + "-k9-perm-cancel")
            elif _perm_repeats == 3:
                print("k9 blank review: back + relaunch", flush=True)
                back(); time.sleep(2)
                adb("shell", "monkey", "-p", "com.fsck.k9", "-c",
                    "android.intent.category.LAUNCHER", "1")
                time.sleep(5)
            else:
                raise RuntimeError(
                    "k9 gate: blank permissioncontroller review screen "
                    f"inert after Continue/Cancel/back+relaunch ui={texts(r)}")
            time.sleep(3); continue
        if "Choose what to allow" in t:
            if tap_exact(["Continue", "Allow", "Done", "Next"], tag + "-k9-perm"):
                continue
            # switches screen: tap bottom-right area via Continue bounds
            adb("shell", "input", "tap", "900", "2280"); time.sleep(2); continue
        if "Search with any image" in t or "nexuslauncher" in str(texts(r)):
            print("k9: left app (Lens/launcher), back+relaunch", flush=True)
            back(); time.sleep(2)
            adb("shell", "monkey", "-p", "com.fsck.k9", "-c",
                "android.intent.category.LAUNCHER", "1"); time.sleep(4); continue
        if exact_nodes(r, "Get started"):
            tap_exact(["Get started"], tag + "-k9-start"); continue
        if exact_nodes(r, "Normal password") and exact_nodes(r, "OAuth 2.0"):
            tap_exact(["Normal password"], tag + "-k9-auth-type"); continue
        if "Your name is required" in t or "Display options" in t:
            eds = sorted([n for n in nodes(r)
                          if "EditText" in n.get("class", "")],
                         key=lambda n: center(n)[1])
            print("k9 display edits", [(e.get("text"), e.get("bounds"))
                                       for e in eds], flush=True)
            if len(eds) > 1:
                tap_node(eds[1]); time.sleep(0.8)
                clear_field(); type_value("Parity"); hide_kb()
            tap_exact(["Next", "Done", "Continue"], tag + "-k9-display-next")
            time.sleep(4); continue
        if "special folders" in t:
            tap_exact(["Next", "Done", "Continue"], tag + "-k9-folders-next")
            time.sleep(4); continue
        if exact_nodes(r, "Configure manually"):
            tap_exact(["Configure manually"], tag + "-k9-manual-cfg"); continue
        if exact_nodes(r, "Account type") and exact_nodes(r, "IMAP"):
            tap_exact(["IMAP"], tag + "-k9-imap-type"); continue
        if exact_nodes(r, "Add an email account"):
            tap_exact(["Add an email account"], tag + "-k9-add-email"); continue
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits and (exact_nodes(r, "Server*") or exact_nodes(r, "Server")) \
                and exact_nodes(r, "Authentication") \
                and not exact_nodes(r, "Protocol"):
            eds = sorted(edits, key=lambda n: center(n)[1])
            print("k9 smtp edits", [(e.get("text"), e.get("bounds"))
                                    for e in eds], flush=True)
            tap_node(eds[1]); time.sleep(2)
            tap_exact(["None", "No encryption"], tag + "-k9-smtp-sec-none")
            time.sleep(2)
            for idx, val in [(5, PASS), (0, "10.0.2.2"),
                             (2, str(smtp_port)), (4, USER)]:
                rr = dump(tag + f"-k9-smtp-fill{idx}")
                eds2 = sorted([n for n in nodes(rr)
                               if "EditText" in n.get("class", "")],
                              key=lambda n: center(n)[1])
                if idx < len(eds2):
                    tap_node(eds2[idx]); time.sleep(0.8)
                    clear_field(); type_value(val); hide_kb(); time.sleep(1)
            if tap_exact(["Next", "Done", "Continue"], tag + "-k9-smtp-next"):
                time.sleep(6); continue
            break
        if edits and exact_nodes(r, "Protocol") and exact_nodes(r, "Server"):
            # Manual form positional (51320299563): protocol,server,
            # security,port,auth,username,password(scroll).
            eds = sorted(edits, key=lambda n: center(n)[1])
            print("k9 manual edits", [(e.get("text"), e.get("bounds"))
                                      for e in eds], flush=True)
            # security dropdown -> None
            tap_node(eds[2]); time.sleep(2)
            tap_exact(["None", "No encryption"], tag + "-k9-sec-none2")
            time.sleep(2)
            r2 = dump(tag + "-k9-manual2")
            eds = sorted([n for n in nodes(r2)
                          if "EditText" in n.get("class", "")],
                         key=lambda n: center(n)[1])
            is_smtp = "SMTP" in flat(r2)
            for idx, val in [(6, PASS), (1, "10.0.2.2"),
                             (3, str(smtp_port if is_smtp else imap_port)),
                             (5, USER)]:
                rr = dump(tag + f"-k9-manual-fill{idx}")
                eds2 = sorted([n for n in nodes(rr)
                               if "EditText" in n.get("class", "")],
                              key=lambda n: center(n)[1])
                if idx < len(eds2):
                    tap_node(eds2[idx]); time.sleep(0.8)
                    clear_field(); type_value(val); hide_kb(); time.sleep(1)
            swipe("up", tag + "-k9-manual-scroll"); time.sleep(1.5)
            r3 = dump(tag + "-k9-manual3")
            print("K9 MANUAL3", texts(r3)[:16], flush=True)
            if tap_exact(["Next", "Done", "Continue"], tag + "-k9-manual-next"):
                time.sleep(5); continue
            break
        if edits:
            # Order matters: specific server fields before generic.
            filled = fill_present([
                (["Email address", "Email"], "parity@example.invalid", "email"),
                (["IMAP server", "Incoming server", "Server"], "10.0.2.2", "imap-host"),
                (["SMTP server", "Outgoing server"], "10.0.2.2", "smtp-host"),
                (["Username", "User name"], USER, "user"),
                (["Password"], PASS, "pass"),
                (["Give this account a name"], "Parity", "acct-name"),
                (["Type your name"], "Parity", "your-name"),
            ], tag + f"-k9{step}")
            # Port field: label Port with IMAP/SMTP context on screen.
            r2 = dump(tag + f"-k9{step}-portprobe")
            if "Port" in flat(r2):
                port = smtp_port if "SMTP" in flat(r2) or "Outgoing" in flat(r2) else imap_port
                try:
                    set_field(["port"], ["Port"], str(port), tag + f"-k9{step}-port")
                    hide_kb()
                except Exception as e:
                    print("k9 port miss", e, flush=True)
            # Security dropdown -> None (plain local server).
            r2 = dump(tag + f"-k9{step}-secprobe")
            if "Security" in flat(r2) and not exact_nodes(r2, "None"):
                # Dropdown field shows SSL/TLS; tap it, choose None.
                if tap_exact(["SSL/TLS", "STARTTLS", "Security",
                              "Security type"], tag + "-k9-sec"):
                    time.sleep(2)
                    tap_exact(["None", "No encryption"], tag + "-k9-sec-none")
            if tap_exact(["Manual setup", "Manual"], tag + "-k9-manual"):
                continue
            if tap_exact(["Next", "Done", "Save", "Finish", "Sign in",
                          "Continue"], tag + "-k9-next"):
                time.sleep(4); continue
            print("k9: form with no advance", texts(r2), flush=True); break
        # No fields: advance / finish screens.
        if tap_exact(["Manual setup", "Manual", "Set up a new account",
                      "Add account", "Next", "Done", "Finish", "Continue",
                      "OK", "Skip"], tag + "-k9-advance"):
            time.sleep(3); continue
        break
    for i in range(4):
        r = dump(tag + f"-k9-post{i}")
        if "Choose what to allow" in flat(r):
            tap_exact(["Continue", "Allow"], tag + "-k9-post-perm")
            time.sleep(3); continue
        break
    r = dump(tag + "-k9-ready")
    print("K9 READY", texts(r)[:16], flush=True)
    return r

def kashcal_setup(tag, app_url, user=None):
    """KashCal: dismiss Apple sheet, walk drawer/menu -> Settings/
    Accounts -> Add account/CalDAV until a form, then generic login.
    (From kashcal-340 explore 51284051063 route.)"""
    user = user or USER
    r = dismiss_anr(tag + "-kash")
    print("KASHCAL HOME", texts(r)[:14], flush=True)
    tap_exact(["Not Now", "Not now"], tag + "-kash-notnow")
    tried = {}
    for step in range(10):
        r = dump(f"{tag}-kash-route{step}"); r = dismiss_dialogs(r, tag)
        print("KASHCAL ROUTE", step, texts(r)[:16], flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        t = flat(r).lower()
        if edits and any(k in t for k in ("server", "caldav", "url",
                                          "username", "password",
                                          "account", "nextcloud")):
            break
        sig = tuple(texts(r)); done = tried.setdefault(sig, set())
        acted = False
        for lab in ("Calendar Accounts", "Calendar accounts",
                    "Add CalDAV", "Add account", "Add CalDAV account", "CalDAV",
                    "Nextcloud", "Accounts", "Account", "Sync",
                    "Settings", "Connect account", "Connect"):
            if lab not in done and exact_nodes(r, lab):
                done.add(lab); try_tap([], [lab], tag + "-kash-tap")
                time.sleep(2.5); acted = True; break
        if acted:
            continue
        for desc in ("Open drawer", "More menu", "More options", "Settings",
                     "Open navigation drawer"):
            if desc in done:
                continue
            hit = [n for n in nodes(r) if (n.get("content-desc") or "") == desc]
            if hit:
                done.add(desc); tap_node(hit[0]); time.sleep(2.5)
                acted = True; break
        if not acted:
            raise RuntimeError(f"kashcal gate: no route to account form "
                               f"step {step} ui={texts(r)}")
    else:
        raise RuntimeError("kashcal gate: account form never appeared")
    setup_server_login(tag, app_url, user=user)
    for i in range(4):
        r = dump(tag + f"-kash-done{i}")
        print("KASHCAL AFTER", i, texts(r)[:12], flush=True)
        if tap_exact(["Done"], tag + "-kash-done"):
            time.sleep(3); continue
        if "Accounts" in flat(r) or "Connected" in flat(r):
            back(); time.sleep(2); continue
        break

def lespas_setup(tag, port, user=None):
    """LesPas welcome: https:// prefix toggle, host:port only, then
    Nextcloud WebView login/grant chain. (lespas-40 51294259612.)"""
    user = user or USER
    r = dismiss_anr(tag + "-lespas")
    print("LESPAS SETUP UI", texts(r)[:14], flush=True)
    for lab in ("https://", "https"):
        if exact_nodes(r, lab) or find(r, substr=lab):
            try_tap([], [lab], tag + "-lespas-prefix"); time.sleep(1.5); break
    r = dump(tag + "-lespas-prefix2")
    print("LESPAS PREFIX UI", texts(r)[:14], flush=True)
    set_field(["host", "server", "url"], ["Host", "Server", "Address"],
              f"10.0.2.2:{port}", tag + "-lespas-host")
    r = dump(tag + "-lespas-host2"); flat_t = flat(r)
    if "https://10.0.2.2" in flat_t or "http://http" in flat_t:
        raise RuntimeError(f"lespas setup gate: scheme duplication ui={texts(r)}")
    # No submit button: IME enter while host focused (lespas-40 route).
    if not try_tap([], ["Next", "Continue", "Connect", "Log in", "Login"],
                   tag + "-lespas-next"):
        try_tap(["host"], [], tag + "-lespas-refocus"); time.sleep(1)
        adb("shell", "input", "keyevent", "KEYCODE_ENTER")
    time.sleep(6)
    for step in range(16):
        r = dump(f"{tag}-lespas-login{step}"); r = dismiss_dialogs(r, tag)
        print("LESPAS LOGIN UI", step, texts(r)[:14], flush=True)
        if exact_nodes(r, "Set your home folder"):
            tap_exact(["SET", "Set"], tag + "-lespas-home-set")
            time.sleep(5); continue
        if exact_nodes(r, "Grant access"):
            try_tap([], ["Grant access"], tag + "-lespas-grant")
            time.sleep(4); continue
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if len(edits) >= 2 or exact_nodes(r, "Password"):
            try:
                set_field(["username", "user"], ["Username", "User name"],
                          user, tag + "-lespas-user")
            except Exception as e:
                print("lespas user miss", e, flush=True)
            set_field(["password"], ["Password"], PASS, tag + "-lespas-pass")
            hide_kb(); try_tap([], ["Log in", "Login"], tag + "-lespas-submit")
            time.sleep(6); continue
        if exact_nodes(r, "Log in") or exact_nodes(r, "Login"):
            try_tap([], ["Log in", "Login"], tag + "-lespas-entry")
            time.sleep(5); continue
        if "Welcome to Les Pas" in flat(r):
            try_tap(["host"], [], tag + "-lespas-refocus2"); time.sleep(1)
            adb("shell", "input", "keyevent", "KEYCODE_ENTER")
            time.sleep(6); continue
        if "nexuslauncher" in str(texts(r)):
            print("lespas exited to launcher, relaunch", flush=True)
            adb("shell", "monkey", "-p", "site.leos.apps.lespas", "-c",
                "android.intent.category.LAUNCHER", "1"); time.sleep(6)
            continue
        if not texts(r) or "a safe home for all your data" in flat(r) \
                or "WebView" in str(texts(r)):
            time.sleep(5); continue
        break
    r = dump(tag + "-lespas-ready")
    print("LESPAS READY UI", texts(r)[:14], flush=True)
    if "Welcome to Les Pas" in flat(r):
        raise RuntimeError(f"lespas setup gate: still on welcome ui={texts(r)}")
    return r

def davx5_setup(tag, app_url, collections=()):
    """DAVx5: welcome -> Login with URL and user name -> base URL/user/
    pass -> LOGIN -> account creation -> enable collections -> sync."""
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "WRITE_CONTACTS", "POST_NOTIFICATIONS", "GET_ACCOUNTS"):
        adb("shell", "pm", "grant", "at.bitfire.davdroid",
            f"android.permission.{perm}")
    for step in range(16):
        r = dismiss_anr(tag + f"-dav{step}")
        t = flat(r)
        print("DAVX5", step, texts(r)[:16], flush=True)
        if collections and all(c in t for c in collections):
            for c in collections:
                # Tap collection row only if a switch nearby is off:
                # tap_exact on the name toggles in DAVx5 list.
                rr = dump(tag + "-dav-coll")
                hit = exact_nodes(rr, c)
                if hit:
                    print("davx5 collection present", c, flush=True)
            break
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if exact_nodes(r, "Login with URL and user name") and not edits \
                and "Base URL" not in t:
            # Row is a selector; Continue at bottom advances (51301611936).
            # Form screen reuses same title (51304592485): form branch below.
            tap_exact(["Login with URL and user name"], tag + "-dav-entry")
            tap_exact(["Continue"], tag + "-dav-continue"); continue
        if edits or "Base URL" in t:
            if "Base URL" in t:
                # Positional: label-nearest put USER in URL field
                # (51308104773). EditTexts in y order = url,user,pass.
                rr = dump(tag + f"-dav{step}-form")
                eds = sorted([n for n in nodes(rr)
                              if "EditText" in n.get("class", "")],
                             key=lambda n: center(n)[1])
                print("davx5 edits", [(e.get("text"), e.get("bounds"))
                                      for e in eds], flush=True)
                for node, val in zip(eds, [app_url, USER, PASS]):
                    tap_node(node); time.sleep(0.8)
                    clear_field(); type_value(val); hide_kb()
                dump(tag + f"-dav{step}-filled")
            else:
                fill_present([
                    (["Account name"], "Parity DAV", "acct"),
                ], tag + f"-dav{step}")
            if tap_exact(["LOGIN", "Log in", "Login", "Next", "Create account",
                          "Done", "Finish"], tag + "-dav-next"):
                time.sleep(6); continue
            break
        if tap_exact(["Next", "Continue", "Done", "Finish", "OK",
                      "Create account", "Add account"], tag + "-dav-advance"):
            time.sleep(4); continue
        break
    # Enable collections: open account if needed, tap each collection.
    for c in collections:
        r = dump(tag + "-dav-enable-probe")
        if c not in flat(r):
            tap_exact(["Parity DAV", USER], tag + "-dav-open-acct")
            time.sleep(3)
        # CalDAV tab / task lists may need tab tap.
        tap_exact(["CalDAV", "Tasks"], tag + "-dav-tab")
        rr = dump(tag + "-dav-coll2")
        print("DAVX5 collections UI", texts(rr)[:20], flush=True)
        if exact_nodes(rr, c):
            # Only tap if switch unchecked: find checkable near row.
            hit = exact_nodes(rr, c)[0]
            cy = center(hit)[1]
            switches = [n for n in nodes(rr)
                        if (n.get("checkable") == "true" or
                            (n.get("content-desc") or "") ==
                            "synchronize this collection")
                        and abs(center(n)[1] - cy) < 120]
            if switches and switches[0].get("checked") != "true":
                tap_node(switches[0]); time.sleep(2)
                print("davx5 enabled", c, flush=True)
            elif not switches:
                print("davx5 no switch near", c, "(may already sync)",
                      flush=True)
    # 'Additional permissions are required to synchronize these
    # collections' (jtx-1815 51345788781): Manage permissions first.
    r = dump(tag + "-dav-perm-probe")
    if exact_nodes(r, "Manage permissions"):
        tap_exact(["Manage permissions"], tag + "-dav-manage-perm")
        time.sleep(3); r = dump(tag + "-dav-perm-open")
        print("DAVX5 PERM UI", texts(r)[:20], flush=True)
        # App permissions screen: jtx Board switch off = No task sync
        # (51387179230). Tap All-of-below / jtx switch, Allow, back.
        for lab in ["All of the below", "jtx Board permissions"]:
            if exact_nodes(r, lab):
                hit = exact_nodes(r, lab)[0]
                cy = center(hit)[1]
                adb("shell", "input", "tap", "945", str(cy))
                time.sleep(3); r = dump(tag + "-dav-perm-switch")
                print("DAVX5 PERM SWITCH", lab, texts(r)[:16], flush=True)
                # Allow coords: try_tap dismiss_dialogs taps Don't
                # allow on permission dialogs (51389898353).
                if exact_nodes(r, "Allow"):
                    adb("shell", "input", "tap", "540", "1335")
                    time.sleep(3)
                r = dump(tag + "-dav-perm-after-allow")
                if exact_nodes(r, "jtx Board permissions"):
                    continue
                break
        if exact_nodes(dump(tag + "-dav-perm-check"),
                       "App permissions"):
            back(); time.sleep(3)
        dump(tag + "-dav-perm-done")
    tap_exact(["Synchronize now", "Sync", "Refresh"], tag + "-dav-sync")
    time.sleep(10); dump(tag + "-dav-ready")

def tandoor_seed_user_space(compose, user=None):
    """Create made-up Tandoor user+space via venv python in container.
    51297452742: plain `python manage.py` = system python, no Django;
    image venv is ./venv (source venv/bin/activate)."""
    import subprocess
    user = user or USER
    script = (
        "import os;"
        "from django.contrib.auth.models import Group, User;"
        "from django_scopes import scopes_disabled;"
        "ctx = scopes_disabled(); ctx.__enter__();"
        "[Group.objects.get_or_create(name=n) for n in ('guest','user','admin')];"
        "u, _ = User.objects.get_or_create(username=os.environ.get('PARITY_USER','parity'));"
        "u.set_password(os.environ.get('PARITY_PASS','parity-madeup-pass-123'));"
        "u.is_staff = True; u.is_superuser = True; u.save();"
        "from cookbook.models import UserSpace;"
        "print('userspace exists', UserSpace.objects.filter(user=u).exists());"
        "exec(\"if not UserSpace.objects.filter(user=u).exists():\\n"
        "    from cookbook.helper.permission_helper import create_space_for_user\\n"
        "    create_space_for_user(u, name='Parity Space')\");"
        "print('tandoor seed ok')")
    env = dict(os.environ); env["PARITY_USER"] = user; env["PARITY_PASS"] = PASS
    for py in ("venv/bin/python", "/opt/recipes/venv/bin/python", "python"):
        r = subprocess.run(
            ["docker", "compose", "-f", compose, "exec", "-T",
             "-e", "PARITY_USER", "-e", "PARITY_PASS", "web", py,
             "manage.py", "shell", "-c", script],
            capture_output=True, text=True, timeout=240, env=env)
        print("tandoor seed via", py, "rc", r.returncode,
              (r.stdout or "")[-400:], (r.stderr or "")[-400:], flush=True)
        if r.returncode == 0 and "tandoor seed ok" in (r.stdout or ""):
            return True
    return False


def koharia_onboarding(tag):
    """Koharia welcome: theme -> storage folder -> ... -> Next chain."""
    for step in range(8):
        r = dismiss_anr(tag + f"-koh{step}")
        t = flat(r)
        print("KOHARIA ONBOARD", step, texts(r)[:12], flush=True)
        if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            return r
        if "documentsui" in str(texts(r)) or "use this folder" in t:
            # SAF picker: root unusable (Use-this-folder disabled there,
            # 51308179246); open a real folder first, then confirm.
            if "use this folder" in t.lower() and "t use this folder" not in t.lower() \
                    and tap_exact(["Use this folder", "USE THIS FOLDER"],
                                  tag + "-koh-use-folder"):
                time.sleep(3)
                tap_exact(["Allow", "ALLOW"], tag + "-koh-allow")
                time.sleep(3); continue
            if tap_exact(["CREATE NEW FOLDER", "Create new folder"],
                         tag + "-koh-new-folder"):
                time.sleep(2)
                try:
                    set_field(["name"], ["Folder name", "Name"], "Parity",
                              tag + "-koh-folder-name"); hide_kb()
                except Exception as e:
                    print("koh folder name miss", e, flush=True)
                tap_exact(["OK", "Create", "CREATE"], tag + "-koh-folder-ok")
                time.sleep(3); continue
            if tap_exact(["Documents", "Pictures", "Movies",
                          "Music", "Alarms"], tag + "-koh-pick-folder"):
                time.sleep(3); continue
            back(); time.sleep(2); continue
        if "Select a folder" in t and "No storage location set" in t:
            # Try Next first; folder may be optional.
            if tap_exact(["Next"], tag + "-koh-next"):
                r2 = dump(tag + "-koh-after-next")
                if "Select a folder" not in flat(r2):
                    continue
            tap_exact(["Select a folder"], tag + "-koh-folder")
            time.sleep(3); continue
        if tap_exact(["Next", "Continue", "Done", "Skip", "Dismiss",
                      "Not now", "Later", "Ignore", "Close"],
                     tag + "-koh-advance"):
            continue
        return r
    return dump(tag + "-koh-done")

def dismiss_update(tag):
    r = dump(tag + "-upd-probe")
    if "New version is available" in flat(r) or "is available" in flat(r):
        tap_exact(["Dismiss", "Not now", "Later", "Ignore", "Skip"], tag + "-upd-dismiss")


def kitshn_onboarding(tag):
    """kitshn welcome: Next (content-desc) chain to home/bottom nav."""
    for i in range(8):
        r = dump(tag + f"-kit-onboard{i}")
        t = flat(r)
        print("KITSHN ONBOARD", i, texts(r)[:12], flush=True)
        if "Have fun cooking" not in t and "Welcome" not in t:
            return r
        if not tap_exact(["Next", "Continue", "Done", "Skip", "Get started"],
                         tag + "-kit-next"):
            return r
        time.sleep(2)
    return dump(tag + "-kit-home")


def kashcal_open_event(tag, title):
    """Month view hides event chips; switch to Agenda via drawer."""
    import datetime as _dt
    for attempt in range(6):
        r = dump(tag + f"-open-probe{attempt}")
        print("KASHCAL OPEN", attempt, texts(r)[:14], flush=True)
        if exact_nodes(r, title):
            tap_exact([title], tag + "-open-event"); time.sleep(2); return True
        if "notifications" in flat(r).lower():
            tap_exact(["Don’t allow", "Don't allow", "Allow"],
                      tag + "-notif"); time.sleep(2); continue
        if attempt <= 1:
            adb("shell", "input", "tap", "75", "200"); time.sleep(2)
            r2 = dump(tag + "-drawer-open")
            print("KASHCAL DRAWER", texts(r2)[:16], flush=True)
            if tap_exact(["Agenda"], tag + "-agenda"):
                time.sleep(2); continue
            # drawer -> Agenda
            hit = [n for n in nodes(r)
                   if (n.get("content-desc") or "") in
                   ("Open drawer", "Open navigation drawer", "Menu")]
            if hit:
                tap_node(hit[0]); time.sleep(2)
                tap_exact(["Agenda"], tag + "-agenda"); time.sleep(2); continue
            adb("shell", "input", "swipe", "0", "1200", "700", "1200", "300")
            time.sleep(2)
            tap_exact(["Agenda"], tag + "-agenda2"); time.sleep(2); continue
        if attempt == 1:
            tap_exact([str(_dt.date.today().day)], tag + "-today-cell")
            time.sleep(2); continue
        swipe("up", tag + "-open-scroll"); time.sleep(2)
    raise RuntimeError(f"kashcal gate: event {title!r} not openable")


def koharia_setup(tag, app_url, email):
    koharia_onboarding(tag)
    for step in range(10):
        r = dump(tag + f"-koh-setup{step}")
        print("KOHARIA SETUP", step, texts(r)[:16], flush=True)
        t = flat(r)
        if exact_nodes(r, "Connection type"):
            tap_exact(["Komga"], tag + "-koh-komga"); time.sleep(3); continue
        if exact_nodes(r, "Add server") and not exact_nodes(r, "Server address") and not \
                [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            # Older Koharia form title is "Add Server" and also matches;
            # only tap when the form rows are absent (51383047045).
            tap_exact(["Add server"], tag + "-koh-add-server")
            time.sleep(3); continue
        if exact_nodes(r, "Server address"):
            for row, val, nm in [("Server address", app_url, "url"),
                                 ("Username", email, "user"),
                                 ("Password", PASS, "pass")]:
                if not tap_exact([row], tag + "-koh-row-" + nm):
                    continue
                time.sleep(2); r2 = dump(tag + "-koh-dialog-" + nm)
                print("KOHARIA DIALOG", nm, texts(r2)[:12], flush=True)
                eds = [n for n in nodes(r2)
                       if "EditText" in n.get("class", "")]
                if eds:
                    tap_node(eds[0]); time.sleep(0.8)
                    clear_field(); type_value(val)
                    # No hide_kb: Back closes the preference dialog
                    # and discards the value (51387128538).
                    r2b = dump(tag + "-koh-dialog-filled-" + nm)
                    print("KOHARIA DIALOG FILLED", nm,
                          [(n.get("text") or "")[:40] for n in nodes(r2b)
                           if "EditText" in n.get("class", "")], flush=True)
                # OK button coords (dialog bottom-right); tap_exact
                # discarded filled value (51389887346).
                adb("shell", "input", "keyevent", "KEYCODE_ENTER")
                time.sleep(2)
                r_ok = dump(tag + "-koh-dialog-after-enter-" + nm)
                if exact_nodes(r_ok, "Cancel"):
                    adb("shell", "input", "tap", "864", "950")
                    time.sleep(2)
            r3 = dump(tag + "-koh-after-rows")
            print("KOHARIA AFTER ROWS", texts(r3)[:16], flush=True)
            swipe("up", tag + "-koh-rows-scroll"); time.sleep(1.5)
            r4 = dump(tag + "-koh-rows2")
            print("KOHARIA ROWS2", texts(r4)[:16], flush=True)
            if tap_exact(["Save", "Connect", "Done", "Add server"],
                         tag + "-koh-connect"):
                time.sleep(6)
            r6 = dump(tag + "-koh-save-probe")
            if exact_nodes(r6, "Server address"):
                # Save is a top-right floppy icon in old Koharia.
                adb("shell", "input", "tap", "1000", "215")
                time.sleep(6); dump(tag + "-koh-saved")
            back(); time.sleep(3)
            r5 = dump(tag + "-koh-back")
            print("KOHARIA BACK", texts(r5)[:16], flush=True)
            return r5
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits and "Name" in t:
            # Dialog: Name field first, URL below (keyboard may cover).
            try:
                set_field(["name"], ["Name"], "Parity", tag + "-koh-name")
            except Exception as e:
                print("koh name miss", e, flush=True)
            hide_kb(); time.sleep(1)
            if tap_exact(["Add", "Save", "Connect", "Login", "Log in"],
                         tag + "-koh-add"):
                time.sleep(4); continue
            break
        if edits:
            setup_server_login(tag, app_url, user=email); return
        if tap_exact(["Next", "Continue", "Done", "Skip"],
                     tag + "-koh-advance"):
            continue
        break
    r = dump(tag + "-koh-ready")
    print("KOHARIA READY", texts(r)[:16], flush=True)
