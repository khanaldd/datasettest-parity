#!/usr/bin/env python3
"""connectyou-104 prove (LOCAL PREP ONLY, not run, NOT PROVEN).

Bug (you-apps/ConnectYou#104, v2.3): new contact created with the
DAVx5 account selected is saved under accountType as account *name*
(DeviceContactsHelper.createContact getCreateAction(type, type)),
so it lands in a different/new account and never syncs to the
CardDAV server. Fixed v2.4 (a8bbb938a4: accountName ?: "DEVICE").
Verdict shape: buggy x3 after == wrong (contact absent from every
server address book), fixed x3 + website after == right (present
with FN/TEL/EMAIL/ADR/NOTE), second-route = edit-save on buggy
(reopen, plain re-save; edit editor has no account selector):
still absent -> PROVEN, present -> ROUTE-DEPENDENT.

Explore 51726204243 failure, root-caused from log + v2.3 source:
the create FAB tap (955,2225) hit the Local bottom-nav tab (FAB
sits above the 80dp NavigationBar, centre ~(965,2075)); the editor
never opened, set_field's label fallback (ui.set_field_by_label:
edits[0]) typed all six fields into the Search EditText in turn,
and select_davx5_account then tapped the Device tab text. There
was no account picker on screen at all. Fixes here:
- open_editor taps the FAB *node* above the bottom bar and gates
  on real editor labels (First name/Last Name/Phone/E-mail)
  before typing anything; never types into Search.
- fill_contact_fields maps each exact label to the EditText whose
  bounds contain it (no edits[0] fallback), verifies the value
  landed in that field AND every earlier field still holds its
  value (anti-overwrite). Exact v2.3 labels: First name,
  Last Name, Phone, E-mail, Address, Note. There is NO
  organization field in v2.3/v2.4, so the judged field set is
  FN/TEL/EMAIL/ADR/NOTE (address replaces org everywhere).
- Account visibility: ConnectYou derives the account list ONLY
  from existing contacts (ContactsModel
  .getAvailableAccountTypesAndNames over contacts.orEmpty()),
  and hides the 'Account type' button when that list is empty.
  An empty address book therefore shows no DAVx5 row even with
  DAVx5 set up correctly. seed() PUTs a distinct seed contact
  into the server address book (harness seeding, not an agent
  step) so the DAVx5 sync pulls a raw contact in the DAVx5
  account; verify_seed_synced gates on that raw-contact row
  (proves collection enabled + contacts permissions + sync)
  before the editor is opened. The picker row text is the
  account *name* (e.g. 'parity' / 'parity: Contacts'), not
  'DAVx5'.
- ensure_carddav_enabled reads the 'synchronize this
  collection' switch state and toggles only if checked=false
  (the old code found no checkable node, printed 'already
  enabled / no switch' and returned without verifying).

Full-agent steps incl login (~21 claimed, verified pending
locked run): DAVx5 login-with-URL, Continue, type URL/user/pass,
Login, Finish, enable Contacts collection, sync (9); ConnectYou
tap +, type first/last/phone/email/address/note, tap Account
type, select DAVx5 account row, Save, open DAVx5, sync (12).
Seed-contact PUT/pull and raw-contact checks are harness
seeding/verification, not agent steps.

Modes via run_main: explore (1 buggy arm), full (buggy x3,
fixed x3, second-route). Website arm is separate
(website_connectyou104.py) and should run FIRST (mode=website).
Made-up account/contacts only."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, verify_app,
                       dav, hrefs, ensure_trusted_and_app)
from davx5_common import setup_davx5, davx5_sync

PORT = 11020
APP_URL = f"http://10.0.2.2:{PORT}"
PKG = "com.bnyro.contacts"
DAVX5_PKG = "at.bitfire.davdroid"
FIRST, LAST = "Parity", "Connect104"
FN = f"{FIRST} {LAST}"
PHONE, EMAIL = "5550104104", "parity104@example.com"
ADDRESS, NOTE = "104 Parity Street", "Note 104"
# Distinct seed contact: makes the DAVx5 account visible in
# ConnectYou (account list comes from existing contacts only).
SEED_FN, SEED_EMAIL = "Seed Contact104", "seed104@example.com"
SEED_HREF_NAME = "parity-seed-104.vcf"
ABSENT = {"present": False, "fn": None, "tel": None,
          "email": None, "address": None, "note": None}
EDITOR_LABELS = ("First name", "Last Name", "Phone", "E-mail")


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


def _address(vcf):
    """ADR street component; app FORMATTED_ADDRESS and website
    street input both land there, but accept the value anywhere
    in ADR (component placement is DAVx5/NC serialization)."""
    adr = _field(vcf, "ADR")
    if not adr:
        return None
    if ADDRESS.lower() in adr.lower():
        return ADDRESS
    parts = [p.strip() for p in adr.split(";")]
    if len(parts) > 2 and parts[2]:
        return parts[2]
    return next((p for p in parts if p), None)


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
            "address": _address(vcf),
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
    # Seed contact (harness seeding, not an agent step): without a
    # pre-existing contact in the DAVx5 account, ConnectYou's
    # account list is empty and no 'Account type' button/row is
    # offered at all. PUT into the default 'contacts' book so the
    # DAVx5 Contacts collection sync pulls it. Distinct FN/EMAIL
    # so get() never matches it.
    books = [b for b in _books(cu) if b.rstrip("/").endswith("/contacts")]
    if not books:
        raise RuntimeError("seed gate: no default 'contacts' address "
                           "book to PUT seed contact into")
    seed_vcf = ("BEGIN:VCARD\r\nVERSION:3.0\r\n"
                f"FN:{SEED_FN}\r\nN:Contact104;Seed;;;\r\n"
                f"EMAIL:{SEED_EMAIL}\r\nUID:parity-seed-104\r\n"
                "END:VCARD\r\n")
    code, _ = cu.req("PUT", books[0].rstrip("/") + "/" + SEED_HREF_NAME,
                     seed_vcf.encode(),
                     {"Content-Type": "text/vcard; charset=utf-8"})
    print("seed contact PUT", code, flush=True)
    if code not in (200, 201, 204):
        raise RuntimeError(f"seed gate: seed contact PUT failed {code}")
    return get()


def _grant(pkg, perms):
    for perm in perms:
        out = adb("shell", "pm", "grant", pkg,
                  f"android.permission.{perm}")
        print("grant", pkg, perm,
              (out.stdout + out.stderr).strip()[:200], flush=True)


def ensure_carddav_enabled(tag):
    """Make sure the DAVx5 Contacts collection switch is ON, by
    state, not by tapping the label. setup_davx5's collection
    walk taps the 'Contacts' label when no checkable node is
    exposed, which may toggle either way; this re-checks the
    'synchronize this collection' switch (checked attr) and
    toggles only if it is off. Downstream verify_seed_synced is
    the hard gate that contacts sync actually pulled."""
    _grant(DAVX5_PKG, ("READ_CONTACTS", "WRITE_CONTACTS",
                       "GET_ACCOUNTS", "POST_NOTIFICATIONS"))
    launch(DAVX5_PKG, tag + "-carddav")
    time.sleep(2)
    for attempt in range(5):
        r = dump(f"{tag}-carddav{attempt}")
        r = dismiss_dialogs(r, tag)
        print("CARDDAV UI", attempt, texts(r), flush=True)
        hit = exact_nodes(r, "Contacts")
        if hit:
            ly = center(hit[0])[1]
            switches = [n for n in nodes(r)
                        if (n.get("content-desc") or "")
                        == "synchronize this collection"
                        and abs(center(n)[1] - ly) < 160]
            if not switches:
                switches = [n for n in nodes(r)
                            if n.get("checkable") == "true"
                            and abs(center(n)[1] - ly) < 160]
            if not switches:
                raise RuntimeError(
                    "carddav gate: Contacts row has no sync switch "
                    f"ui={texts(r)}")
            sw = min(switches, key=lambda n: abs(center(n)[1] - ly))
            print("carddav Contacts switch checked=",
                  sw.get("checked"), "checkable=", sw.get("checkable"),
                  "clickable=", sw.get("clickable"),
                  sw.get("bounds"), flush=True)
            if sw.get("checked") == "true":
                print("carddav Contacts already enabled", flush=True)
                dump(tag + "-carddav-done")
                return
            # checked=false (or attr absent): tap the switch itself,
            # then re-dump and verify state before returning.
            tap_node(sw); time.sleep(2)
            r = dump(tag + "-carddav-toggled")
            hit = exact_nodes(r, "Contacts")
            if hit:
                ly = center(hit[0])[1]
                now = [n for n in nodes(r)
                       if (n.get("content-desc") or "")
                       == "synchronize this collection"
                       and abs(center(n)[1] - ly) < 160]
                state = now[0].get("checked") if now else None
                print("carddav Contacts switch after tap checked=",
                      state, flush=True)
                if state == "true":
                    dump(tag + "-carddav-done")
                    return
                if sw.get("checked") in (None, "") and state in (None, ""):
                    # Switch state not exposed in dump; do not tap
                    # again (would toggle back off). The seed-pull
                    # gate downstream decides.
                    print("carddav switch state unexposed; relying on "
                          "seed-pull verification", flush=True)
                    dump(tag + "-carddav-done")
                    return
            continue
        if try_tap([], ["CARDDAV", "CardDAV"], tag + "-carddav-tab"):
            time.sleep(2); continue
        # account list: open the parity account row
        rows = [n for n in nodes(r)
                if USER in (n.get("text") or "")
                or "10.0.2.2" in (n.get("text") or "")]
        if rows:
            tap_node(rows[0]); time.sleep(3); continue
        break
    raise RuntimeError("carddav gate: Contacts collection not enabled "
                       f"ui={texts(dump(tag + '-carddav-gate'))}")


def _raw_contacts():
    out = adb("shell", "content", "query", "--uri",
              "content://com.android.contacts/raw_contacts",
              "--projection", "_id:display_name:account_name:account_type")
    print("raw_contacts", (out.stdout + out.stderr).strip()[:2000],
          flush=True)
    return out.stdout


def verify_seed_synced(tag):
    """Gate: a DAVx5 raw contact (the seed) must exist on device
    before ConnectYou is opened, else its account list is empty.
    This is the contacts-sync-enabled + permissions proof; if it
    fails, name the state instead of typing into Search."""
    for i in range(3):
        raw = _raw_contacts()
        if "davdroid" in raw:
            print("seed synced: DAVx5 raw contact present", flush=True)
            return raw
        print("seed not pulled yet, resync", i, flush=True)
        davx5_sync(f"{tag}-seed-resync{i}")
    acct = adb("shell", "dumpsys", "account").stdout
    print("dumpsys account (davdroid lines)",
          [ln.strip() for ln in acct.splitlines()
           if "davdroid" in ln or "parity" in ln][:20], flush=True)
    raise RuntimeError(
        "account-visibility gate: no DAVx5 raw contact after sync "
        "(Contacts collection disabled, contacts permission denied, "
        "or sync adapter off); ConnectYou would show no account "
        "row. See raw_contacts/dumpsys above.")


def _bounds(n):
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds") or "")
    return tuple(map(int, m.groups())) if m else (0, 0, 0, 0)


def _edits(r):
    return [n for n in nodes(r) if "EditText" in (n.get("class") or "")]


def _editor_ready(r):
    labels = {(n.get("text") or "").strip() for n in nodes(r)}
    return all(lab in labels for lab in EDITOR_LABELS) \
        and len(_edits(r)) >= 5


def _tap_fab(r, tag, y_lo, y_hi, fallback):
    """Tap an unlabeled Compose FAB: smallest clickable node in
    the bottom-right region. y_hi excludes the bottom NavigationBar
    on the list screen (51726204243 tapped Local tab instead)."""
    cands = [n for n in nodes(r) if n.get("clickable") == "true"
             and center(n)[0] > 800 and y_lo < center(n)[1] < y_hi
             and (_bounds(n)[2] - _bounds(n)[0]) < 300
             and (_bounds(n)[3] - _bounds(n)[1]) < 300]
    if cands:
        cands.sort(key=lambda n: (_bounds(n)[2] - _bounds(n)[0])
                   * (_bounds(n)[3] - _bounds(n)[1]))
        print("FAB node", tag, cands[0].get("bounds"), flush=True)
        tap_node(cands[0])
    else:
        print("FAB fallback coord", tag, fallback, flush=True)
        adb("shell", "input", "tap", str(fallback[0]), str(fallback[1]))
    time.sleep(2)


def open_editor(tag):
    """From the Device contact list, tap + and gate on the editor.
    Returns the editor dump. Never proceeds on the list/Search UI."""
    r = dump(tag + "-list")
    print("LIST", texts(r), flush=True)
    # Device tab must be the active helper, else the editor is a
    # Local contact with no Account type button. Tap it only if
    # the dump says it is not selected.
    dev = exact_nodes(r, "Device")
    if dev and dev[0].get("selected") != "true" \
            and exact_nodes(r, "Local"):
        # selected attr may live on the parent nav item; only tap
        # when some node reports selected and it is not Device's row.
        sel = [n for n in nodes(r) if n.get("selected") == "true"]
        if sel and abs(center(sel[0])[1] - center(dev[0])[1]) < 160 \
                and center(sel[0])[0] > 540:
            print("switching to Device tab", flush=True)
            tap_node(dev[0]); time.sleep(2)
            r = dump(tag + "-list-device")
            print("LIST DEVICE", texts(r), flush=True)
    if exact_nodes(r, "Nothing here."):
        raise RuntimeError(
            "account-visibility gate: Device list empty ('Nothing "
            "here.') although seed raw contact exists; contacts "
            f"permission/list load failed ui={texts(r)}")
    for attempt in range(2):
        _tap_fab(r, tag + f"-fab{attempt}", y_lo=1500, y_hi=2190,
                 fallback=(965, 2075))
        r = dump(tag + f"-editor{attempt}")
        print("EDITOR", attempt, texts(r), flush=True)
        if _editor_ready(r):
            return r
        if exact_nodes(r, "Search") or exact_nodes(r, "Device"):
            print("still on list after FAB tap, retry", flush=True)
            continue
    raise RuntimeError(f"editor gate: editor never opened ui={texts(r)}")


def _field_edit(r, label):
    """EditText whose bounds contain the label (Compose
    OutlinedTextField label sits inside/on the field), nearest by
    vertical centre. No edits[0] fallback: that typed every field
    into Search in 51726204243."""
    labs = exact_nodes(r, label)
    if not labs:
        return None
    lx, ly = center(labs[0])
    cands = []
    for e in _edits(r):
        x1, y1, x2, y2 = _bounds(e)
        if x1 - 20 <= lx <= x2 and y1 - 60 <= ly <= y2 + 20:
            cands.append(e)
    if not cands:
        return None
    return min(cands, key=lambda e: abs(center(e)[1] - ly))


def fill_contact_fields(tag):
    """Type the six genuine v2.3 editor fields by exact label,
    verifying each value and that no earlier field was
    overwritten. Scrolls only if a label is off-screen."""
    fields = [("First name", FIRST), ("Last Name", LAST),
              ("Phone", PHONE), ("E-mail", EMAIL),
              ("Address", ADDRESS), ("Note", NOTE)]
    filled = []
    for i, (label, val) in enumerate(fields):
        edit = None
        for scroll in range(4):
            r = dump(f"{tag}-field{i}-probe{scroll}")
            if not _editor_ready(r) and scroll == 0 and i == 0:
                raise RuntimeError(
                    f"editor gate: not in editor before fill ui={texts(r)}")
            edit = _field_edit(r, label)
            if edit is not None:
                break
            print("field label off-screen, scroll", label, flush=True)
            adb("shell", "input", "swipe", "540", "1700", "540", "900",
                "300")
            time.sleep(1.5)
        if edit is None:
            raise RuntimeError(
                f"field gate: no EditText for label {label!r} "
                f"ui={texts(r)}")
        print("field", label, "edit bounds", edit.get("bounds"),
              flush=True)
        tap_node(edit); time.sleep(0.8)
        clear_field(); type_value(val)
        hide_kb(); time.sleep(0.5)
        r = dump(f"{tag}-field{i}-check")
        vals = [(n.get("text") or "") for n in _edits(r)]
        print("FIELD CHECK", label, "want", repr(val),
              "edits", vals, flush=True)
        filled.append(val)
        missing = [v for v in filled if v not in vals]
        if missing:
            # A filled field may be scrolled off-screen after the
            # keyboard padded the editor; scroll back to top and
            # re-check before declaring an overwrite.
            adb("shell", "input", "swipe", "540", "900", "540", "1800",
                "300")
            time.sleep(1.5)
            r = dump(f"{tag}-field{i}-recheck")
            vals = [(n.get("text") or "") for n in _edits(r)]
            print("FIELD RECHECK", label, "edits", vals, flush=True)
            missing = [v for v in filled if v not in vals]
        if missing:
            raise RuntimeError(
                f"field gate: {label} fill lost {missing} "
                f"(overwrite/splice) edits={vals}")
    dump(tag + "-fields-filled")


def select_davx5_account(tag):
    """Tap 'Account type' (bottom of editor, only shown for a new
    Device contact when >=1 account exists among current
    contacts), then pick the DAVx5 account-name row."""
    r = None
    for scroll in range(5):
        r = dump(f"{tag}-acct-probe{scroll}")
        print("ACCT PROBE", scroll, texts(r), flush=True)
        if exact_nodes(r, "Account type"):
            break
        adb("shell", "input", "swipe", "540", "1700", "540", "900",
            "300")
        time.sleep(1.5)
    else:
        raise RuntimeError(
            "account-selector gate: no 'Account type' button "
            "(empty account list = seed contact not in Device list, "
            f"or Local tab editor) ui={texts(r)}")
    tap_node(exact_nodes(r, "Account type")[0]); time.sleep(2)
    r = dump(tag + "-acct-picker")
    print("ACCT PICKER", texts(r), flush=True)
    rows = [n for n in nodes(r)
            if (n.get("text") or "").strip()
            and (n.get("text") or "").strip()
            not in ("Account type", "Cancel")]
    print("account rows", [(n.get("text"), n.get("bounds"))
                            for n in rows], flush=True)
    for key in ("davdroid", "davx5", "carddav", USER, "contacts"):
        hit = [n for n in rows
               if key in (n.get("text") or "").lower()]
        if hit:
            print("picking account row", key, hit[0].get("text"),
                  flush=True)
            tap_node(hit[0]); time.sleep(2)
            r = dump(tag + "-acct-picked")
            print("ACCT PICKED", texts(r), flush=True)
            if exact_nodes(r, "Cancel"):
                raise RuntimeError(
                    f"account-picker gate: dialog still open ui={texts(r)}")
            return
    if len(rows) == 1:
        print("picking sole account row", rows[0].get("text"),
              flush=True)
        tap_node(rows[0]); time.sleep(2)
        dump(tag + "-acct-picked")
        return
    raise RuntimeError(
        f"account-picker gate: no DAVx5 row rows="
        f"{[n.get('text') for n in rows]} ui={texts(r)}")


def save_contact(tag):
    """Save FAB (icon, no desc) bottom-right of the fullscreen
    editor; gate on the editor actually closing."""
    r = dump(tag + "-before-save")
    print("BEFORE SAVE", texts(r), flush=True)
    _tap_fab(r, tag + "-save", y_lo=1900, y_hi=2400,
             fallback=(965, 2285))
    time.sleep(3)
    r = dump(tag + "-after-save")
    print("AFTER SAVE", texts(r), flush=True)
    if _editor_ready(r):
        raise RuntimeError(
            f"save gate: editor still open after Save tap ui={texts(r)}")


def create_contact(tag):
    launch(PKG, tag + "-app")
    time.sleep(2)
    r = dump(tag + "-app-ready"); r = dismiss_dialogs(r, tag)
    print("APP READY", texts(r), flush=True)
    open_editor(tag)
    fill_contact_fields(tag)
    select_davx5_account(tag)
    save_contact(tag)


def edit_save_route(tag):
    """Second route: reopen the just-saved contact, edit, plain
    re-save. The edit editor offers no account selector
    (isCreatingNewDeviceContact=false), so the wrong account
    cannot be corrected here."""
    launch(PKG, tag + "-app")
    time.sleep(2)
    r = dump(tag + "-list"); print("LIST", texts(r), flush=True)
    if not try_tap([], [FN, FIRST], tag + "-open-contact"):
        raise RuntimeError(f"second-route gate: contact not in list "
                           f"ui={texts(r)}")
    time.sleep(2); r = dump(tag + "-detail")
    print("DETAIL", texts(r), flush=True)
    if not try_tap([], ["Edit", "Edit contact"], tag + "-edit"):
        # Unlabeled icon row Call/Message/Edit/Share/Delete:
        # small clickable nodes sharing a row in the upper half;
        # Edit is the middle (3rd of 5).
        icons = [n for n in nodes(r) if n.get("clickable") == "true"
                 and center(n)[1] < 1400
                 and (_bounds(n)[2] - _bounds(n)[0]) < 220
                 and (_bounds(n)[3] - _bounds(n)[1]) < 220]
        rows = {}
        for n in icons:
            rows.setdefault(center(n)[1] // 80, []).append(n)
        row = max(rows.values(), key=len) if rows else []
        row.sort(key=lambda n: center(n)[0])
        print("detail icon row",
              [(n.get("bounds"), center(n)) for n in row], flush=True)
        if len(row) < 3:
            raise RuntimeError(
                f"second-route gate: no edit affordance ui={texts(r)}")
        tap_node(row[len(row) // 2]); time.sleep(2)
    r = dump(tag + "-edit-editor")
    print("EDIT EDITOR", texts(r), flush=True)
    if not _editor_ready(r):
        raise RuntimeError(
            f"second-route gate: edit editor never opened ui={texts(r)}")
    save_contact(tag + "-edit")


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
    for pkg in (PKG, DAVX5_PKG):
        adb("uninstall", pkg)
    out = adb("shell", "content", "delete", "--uri",
              "content://com.android.contacts/raw_contacts")
    print("raw_contacts purge", out.stdout, out.stderr, flush=True)
    _raw_contacts()
    pkg = install_discover(apk, tag, PKG)
    # Manifest declares only READ/WRITE_CONTACTS; granting
    # undeclared GET_ACCOUNTS/POST_NOTIFICATIONS just errors.
    _grant(pkg, ("READ_CONTACTS", "WRITE_CONTACTS"))
    # DAVx5 account setup (login steps counted in the journey);
    # setup_davx5 grants DAVx5 contacts/calendar permissions.
    setup_davx5(tag, APP_URL + "/remote.php/dav",
                collections=["Contacts"])
    ensure_carddav_enabled(tag)
    davx5_sync(tag + "-pre-sync")
    verify_seed_synced(tag)
    create_contact(tag)
    _raw_contacts()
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
