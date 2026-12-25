#!/usr/bin/env python3
"""connectyou-104 prove (LOCAL PREP ONLY, not run, NOT PROVEN).

Bug (you-apps/ConnectYou#104, v2.3): new contact created with the
DAVx5 account selected is saved to a different/new local account, so
it never syncs to the CardDAV server. Fixed v2.4 (a8bbb938a4).
Verdict shape (verdict.py): buggy x3 after == wrong (contact absent
from every server address book), fixed x3 + website after == right
(present with FN/TEL/EMAIL/ORG/NOTE), second-route = edit-save route
on buggy (reopen saved contact, re-select DAVx5 account if offered,
save again, sync): still absent -> PROVEN, present -> ROUTE-DEPENDENT.

Full-agent steps incl login (~21 claimed, verified pending locked
run): DAVx5 login-with-URL, Continue, type URL/user/pass, Login,
Finish, enable Contacts collection, sync (9); ConnectYou tap +,
type first/last/phone/email/org/note, tap account selector, select
DAVx5 account, Save, open DAVx5, sync (12).

Modes via run_main: explore (1 buggy arm, label discovery dumps),
full (buggy x3, fixed x3, second-route). Website arm is separate
(website_connectyou104.py) and should run FIRST (mode=website) to
prove the NC Contacts oracle can produce the right vCard.
Made-up account/contact only."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, verify_app,
                       dav, hrefs, ensure_trusted_and_app)
from davx5_common import setup_davx5, davx5_sync

PORT = 11020
APP_URL = f"http://10.0.2.2:{PORT}"
PKG = "com.bnyro.contacts"  # assumed; verify from workflow badging
FIRST, LAST = "Parity", "Connect104"
FN = f"{FIRST} {LAST}"
PHONE, EMAIL = "5550104104", "parity104@example.com"
ORG, NOTE = "Parity Org 104", "Note 104"
ABSENT = {"present": False, "fn": None, "tel": None,
          "email": None, "org": None, "note": None}


def _books(c):
    """All address-book hrefs for USER (default 'contacts' + any other,
    so the check does not depend on the book's internal name)."""
    code, txt = dav(c, "PROPFIND",
                    f"/remote.php/dav/addressbooks/users/{USER}/",
                    body=b'<?xml version="1.0"?>'
                         b'<d:propfind xmlns:d="DAV:" '
                         b'xmlns:card="urn:ietf:params:xml:ns:carddav">'
                         b"<d:prop><d:resourcetype/><d:displayname/>"
                         b"</d:prop></d:propfind>", depth=1)
    print("addressbooks propfind", code, flush=True)
    books = []
    for block in re.findall(r"<d:response>(.*?)</d:response>", txt, re.S):
        if "addressbook" in block:
            h = re.findall(r"<d:href>([^<]+)</d:href>", block)
            if h:
                books.append(h[0])
    print("address books", books, flush=True)
    return books


def _vcards(c):
    """Yield (href, vcard_text) for every .vcf in every address book."""
    for book in _books(c):
        code, txt = dav(c, "PROPFIND", book, depth=1,
                        body=b'<?xml version="1.0"?>'
                             b'<d:propfind xmlns:d="DAV:"><d:prop>'
                             b"<d:getetag/></d:prop></d:propfind>")
        print("book propfind", book, code, flush=True)
        for h in hrefs(txt):
            if h.endswith(".vcf"):
                code2, vcf = c.req("GET", h)
                if code2 == 200:
                    yield h, vcf


def _field(vcf, name):
    # unfold continuation lines, then NAME[;params]:value
    flat = re.sub(r"\r?\n[ \t]", "", vcf or "")
    m = re.search(rf"^{name}(?:;[^:\r\n]*)?:([^\r\n]+)", flat, re.M | re.I)
    return m.group(1).strip() if m else None


def get():
    c = nc_client(PORT)
    hits = []
    for h, vcf in _vcards(c):
        if FN in vcf or EMAIL in vcf:
            hits.append((h, vcf))
    print("matching vcards", [h for h, _ in hits], flush=True)
    if not hits:
        return dict(ABSENT)
    vcf = hits[-1][1]
    print("vcard raw", vcf[:1200], flush=True)
    tel = _field(vcf, "TEL") or ""
    return {"present": True,
            "fn": _field(vcf, "FN"),
            "tel": re.sub(r"\D", "", tel) or None,
            "email": (_field(vcf, "EMAIL") or "").lower() or None,
            "org": (_field(vcf, "ORG") or "").split(";")[0] or None,
            "note": _field(vcf, "NOTE")}


def seed(require_contacts=False):
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    # enable_app verifies after every route (enabled-list / explicit
    # enabled flag / live GET /apps/contacts/ not 'Page not found')
    # and itself falls through to occ app:install+enable; a route's
    # HTTP 200 alone (51717238489 legacy-settings
    # {'update_required': False}) no longer counts as enabled.
    if not enable_app(c, "contacts"):
        # 51715853152: contacts is not bundled in nextcloud:26.0.2-
        # apache and every HTTP enable route failed, so the website
        # arm hit 'Page not found' at /apps/contacts/. occ install+
        # enable again at seed level (deck-204/notes pattern), then
        # verify again as admin before proceeding.
        print("contacts enable unverified; occ install/enable fallback",
              flush=True)
        ensure_trusted_and_app(PORT, "contacts")
        if not verify_app(nc_client(PORT, "parityadmin"), "contacts",
                          attempts=3):
            if require_contacts:
                raise RuntimeError(
                    "seed gate: NC Contacts app not verified enabled "
                    "after API + occ routes (enabled-list/app-info/"
                    "GET /apps/contacts/ check failed); website "
                    "oracle impossible (see verify_app/occ log above)")
            print("WARN contacts app enable unconfirmed; CardDAV may "
                  "still work (dav app), website arm will gate",
                  flush=True)
        else:
            print("contacts verified enabled via seed occ fallback",
                  flush=True)
    cu = nc_client(PORT)
    for h, vcf in list(_vcards(cu)):
        if FN in vcf or EMAIL in vcf:
            print("delete prior", h, cu.req("DELETE", h)[0], flush=True)
    return get()


def ensure_carddav_enabled(tag):
    """davx5_common enables collections but only tries the CALDAV tab;
    for CardDAV make sure the Contacts collection switch is on.
    Defensive: dump every screen, raise a named gate if the Contacts
    row cannot be found (explore evidence), never toggle blindly."""
    launch("at.bitfire.davdroid", tag + "-carddav")
    time.sleep(2)
    for attempt in range(4):
        r = dump(f"{tag}-carddav{attempt}")
        r = dismiss_dialogs(r, tag)
        print("CARDDAV UI", attempt, texts(r), flush=True)
        hit = exact_nodes(r, "Contacts")
        if hit:
            ly = center(hit[0])[1]
            checks = [n for n in nodes(r) if n.get("checkable") == "true"
                      and abs(center(n)[1] - ly) < 140]
            if checks and checks[0].get("checked") != "true":
                tap_node(checks[0]); time.sleep(2)
                print("carddav Contacts enabled", flush=True)
            else:
                print("carddav Contacts already enabled / no switch",
                      flush=True)
            dump(tag + "-carddav-done")
            return
        if try_tap([], ["CARDDAV", "CardDAV"], tag + "-carddav-tab"):
            time.sleep(2); continue
        # account list: open the parity account row
        rows = [n for n in nodes(r)
                if USER in (n.get("text") or "")
                or "10.0.2.2" in (n.get("text") or "")]
        if rows:
            tap_node(rows[0]); time.sleep(3); continue
        break
    raise RuntimeError("carddav gate: Contacts collection row not found "
                       f"ui={texts(dump(tag + '-carddav-gate'))}")


def fill_contact_fields(tag):
    """Type the six genuine contact fields; scroll between groups so
    off-screen Compose fields are reachable. Labels are explore-lock
    candidates (v2.3 strings unverified)."""
    fields = [
        (["first_name", "firstname"], ["First name", "First Name"], FIRST),
        (["last_name", "lastname"], ["Last name", "Last Name", "Surname"], LAST),
        (["phone", "phone_number"], ["Phone number", "Phone", "Mobile"], PHONE),
        (["email", "email_address"], ["Email address", "Email", "E-mail"], EMAIL),
        (["organization", "organisation", "company"],
         ["Organization", "Organisation", "Company"], ORG),
        (["note", "notes"], ["Note", "Notes"], NOTE),
    ]
    for i, (rids, labels, val) in enumerate(fields):
        try:
            set_field(rids, labels, val, f"{tag}-field{i}")
        except Exception as e:
            print("field miss, scroll+retry", labels, e, flush=True)
            swipe("up", f"{tag}-field{i}-scroll")
            set_field(rids, labels, val, f"{tag}-field{i}b")
        hide_kb()
    dump(tag + "-fields-filled")


def select_davx5_account(tag):
    """Tap the account selector, then pick the DAVx5/CardDAV row.
    Raises a named gate with the picker UI if no such row exists --
    that is explore evidence, not a verdict."""
    r = dump(tag + "-acct-probe")
    print("ACCT PROBE", texts(r), flush=True)
    opened = False
    for lab in ("Account", "Account type", "Kontotyp", "Save to",
                "Device", "Local", "Phone"):
        if exact_nodes(r, lab) or find(r, substr=lab):
            opened = try_tap([], [lab], tag + "-acct-selector")
            if opened:
                break
    if not opened:
        # selector may show the current account name directly
        rows = [n for n in nodes(r)
                if any(k in (n.get("text") or "").lower()
                       for k in ("davdroid", "davx5", "carddav"))]
        if rows:
            tap_node(rows[0]); opened = True
    if not opened:
        raise RuntimeError(f"account-selector gate: no selector ui={texts(r)}")
    time.sleep(2)
    r = dump(tag + "-acct-picker")
    print("ACCT PICKER", texts(r), flush=True)
    for key in ("davdroid", "davx5", "carddav", "10.0.2.2", USER,
                "contacts"):
        rows = [n for n in nodes(r)
                if key in ((n.get("text") or "") + " " +
                           (n.get("content-desc") or "")).lower()
                and (n.get("text") or "").strip().lower()
                not in ("device", "local", "phone")]
        if rows:
            print("picking account row", key,
                  rows[0].get("text"), flush=True)
            tap_node(rows[0]); time.sleep(2)
            dump(tag + "-acct-picked")
            return
    raise RuntimeError(f"account-picker gate: no DAVx5 row ui={texts(r)}")


def create_contact(tag):
    launch(PKG, tag + "-app")
    time.sleep(2)
    r = dump(tag + "-app-ready"); r = dismiss_dialogs(r, tag)
    print("APP READY", texts(r), flush=True)
    # decline any default-SMS-role prompt without leaving the app
    try_tap([], ["Cancel", "No thanks", "Not now"], tag + "-sms-decline")
    if not try_tap(["fab", "add", "create"],
                   ["Create contact", "New contact", "Add contact", "+"],
                   tag + "-new-contact"):
        adb("shell", "input", "tap", "955", "2225")  # FAB bottom-right
        time.sleep(2)
    r = dump(tag + "-editor"); print("EDITOR", texts(r), flush=True)
    fill_contact_fields(tag)
    select_davx5_account(tag)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")


def edit_save_route(tag):
    """Second route: reopen the just-saved contact, edit, re-select
    the DAVx5 account if the editor offers it, save again."""
    launch(PKG, tag + "-app")
    time.sleep(2)
    r = dump(tag + "-list"); print("LIST", texts(r), flush=True)
    if not try_tap([], [FN, FIRST], tag + "-open-contact"):
        raise RuntimeError(f"second-route gate: contact not in list "
                           f"ui={texts(r)}")
    time.sleep(2); dump(tag + "-detail")
    if not try_tap(["edit"], ["Edit", "Edit contact"], tag + "-edit"):
        adb("shell", "input", "tap", "955", "2225")  # edit FAB
        time.sleep(2)
    r = dump(tag + "-edit-editor")
    print("EDIT EDITOR", texts(r), flush=True)
    try:
        select_davx5_account(tag + "-edit")
    except Exception as e:
        print("second-route: no account selector in edit, plain "
              "re-save", e, flush=True)
    dump(tag + "-edit-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-edit-save")
    time.sleep(3); dump(tag + "-edit-after-save")


def sync_and_poll(tag, want_present):
    davx5_sync(tag + "-sync")
    state = get(); print(tag, "after sync", state, flush=True)
    for i in range(4):
        if state["present"] == want_present and (
                not want_present or state["fn"] == FN):
            break
        time.sleep(5)
        davx5_sync(f"{tag}-resync{i}")
        state = get(); print(tag, "poll", i, state, flush=True)
    return state


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    # fresh device state: uninstall both apps + best-effort purge of
    # leftover raw contacts (wrong-account contact from a prior arm
    # lives in ContactsProvider, not in either app's data).
    for pkg in (PKG, "at.bitfire.davdroid"):
        adb("uninstall", pkg)
    out = adb("shell", "content", "delete", "--uri",
              "content://com.android.contacts/raw_contacts")
    print("raw_contacts purge", out.stdout, out.stderr, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_CONTACTS", "WRITE_CONTACTS", "GET_ACCOUNTS",
                 "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    # DAVx5 account setup (login steps counted in the journey)
    setup_davx5(tag, APP_URL + "/remote.php/dav",
                collections=["Contacts"])
    ensure_carddav_enabled(tag)
    davx5_sync(tag + "-pre-sync")
    create_contact(tag)
    # buggy expectation is absent; poll briefly either way so a
    # present contact is caught, absence is not a sync-timing flake:
    # two full syncs minimum before recording absent.
    after = sync_and_poll(tag, want_present=True)
    if not after["present"]:
        davx5_sync(tag + "-confirm-sync")
        after = get()
        print(tag, "absence confirmed after extra sync", after,
              flush=True)
    if second:
        edit_save_route(tag + "-second")
        after = sync_and_poll(tag + "-second", want_present=True)
        if not after["present"]:
            davx5_sync(tag + "-second-confirm-sync")
            after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}


if __name__ == "__main__":
    run_main(arm)
