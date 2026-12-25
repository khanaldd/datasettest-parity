#!/usr/bin/env python3
"""dhis2-77368 prove (LOCAL PREP ONLY, not run, NOT PROVEN).

Bug (Capture 3.4.2, fixed 3.5.1): HIDEFIELD / SETMANDATORYFIELD rule
effects on DE Y are ignored when Y also has a HIDEOPTION rule action.
Reporter shape: X=Yes -> hide Y, mandatory P,Q,R,S; X=No -> mandatory
Y, hide P,Q,R,S. Web Capture correct.

Goal-shape (same specified instruction every arm): complete the seeded
event with X=No, T/U/V/W/A1/A2 as specified, then save/complete+sync;
IF completion is blocked because a mandatory field is empty, fill that
field with Alpha and complete again. Buggy never blocks -> server event
COMPLETED with Y absent (wrong). Fixed/website block -> Y=ALPHA (right).
If Y were specified up front there would be no diff (reporter: value
stored when X=No), and X=Yes hide-branch saves empty on both sides, so
mandatory-omission is the only server-visible diff. Honest failure
modes: web also saves without Y (oracle dead), or server tracker
import rejects completed-without-Y from buggy sync (no completed
event -> after != wrong -> NOT_PROVEN, correctly).

Seed (metadata API, fixed UIDs, empty DB, admin/district disposable):
org unit, option set Alpha/Beta/Gamma, DEs X(boolean) Y(option)
P/Q/R/S T/U/V/W/A1/A2(text), TE type+attribute, tracker program,
repeatable stage, rule variable X77368, rules (seed variant B ACTIVE):
  Par77368R01 #{X77368}  -> HIDEFIELD Y, SETMANDATORYFIELD P..S
  Par77368R02 !#{X77368} -> SETMANDATORYFIELD Y, HIDEFIELD P..S
  Par77368R03 true       -> HIDEOPTION Y/Gamma (always-on)
plus TEI "Parity Person 77368" + active enrollment. Events deleted
between arms. Variant B: HIDEOPTION Y/Gamma was moved out of both
branch rules into separate always-on R03 after the website arm's
Alpha chip (CI 51735288685) and Beta chip (CI 51733408479) both left
Y "This field is required" and Complete blocked, so the
SETMANDATORYFIELD Y rule (R02) now has no option action; the bug
trigger is kept because DE Y still carries a HIDEOPTION action, from
R03. This seed() is shared: website_dhis277368.py imports it. See
cases/dhis2-77368/docker/seed.md. Website arm FIRST (mode=website).
"""
import base64, datetime, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 9850, "org.dhis2"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
OU, OS_, PRG, STG = "Par77368OU1", "Par77368OS1", "Par77368PR1", "Par77368ST1"
TET, TEA, TEI, ENR = "Par77368TE1", "Par77368TA1", "Par77368TI1", "Par77368EN1"
DE_X, DE_Y = "Par77368XD1", "Par77368YD1"
OPT = {"ALPHA": "Par77368OA1", "BETA": "Par77368OB1", "GAMMA": "Par77368OC1"}
# key -> (uid, label, specified value); P..S hidden when X=No, not filled
TEXT_DES = [("p", "Par77368PD1", "Parity77368 P note", None),
            ("q", "Par77368QD1", "Parity77368 Q note", None),
            ("r", "Par77368RD1", "Parity77368 R note", None),
            ("s", "Par77368SD1", "Parity77368 S note", None),
            ("t", "Par77368TD1", "Parity77368 T note", "T77368"),
            ("u", "Par77368UD1", "Parity77368 U note", "U77368"),
            ("v", "Par77368VD1", "Parity77368 V note", "V77368"),
            ("w", "Par77368WD1", "Parity77368 W note", "W77368"),
            ("a1", "Par77368AD1", "Parity77368 A1 note", "A177368"),
            ("a2", "Par77368BD1", "Parity77368 A2 note", "A277368")]
FILL = [(k, lab, val) for k, _u, lab, val in TEXT_DES if val]
_c, _seeded = None, False


def client():
    global _c
    if _c:
        return _c
    c = Client(BASE)
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        b"admin:district").decode()  # disposable empty-DB default
    wait_health(c, "/api/system/info", timeout=1200)
    code, info = c.json("GET", "/api/system/info")
    print("system info", code, str(info)[:400], flush=True)
    if code != 200:
        raise RuntimeError(f"DHIS2 API auth/info failed code={code} "
                           "(empty-DB admin/district assumption wrong?)")
    _c = c
    return c


def _de(uid, name, vtype, **kw):
    return {"id": uid, "name": name, "shortName": name[:50],
            "valueType": vtype, "domainType": "TRACKER",
            "aggregationType": "NONE", **kw}


def metadata_stages(cat_combo):
    """Staged bundles, imported in order (see seed_metadata).

    Field-by-field vs sibling dhis2-58142 seed.py, whose single
    bundle imported 200 on DHIS2 2.40.3 (CI 51717299130), this case
    (2.42.4) differed in ways that leave PTEA.attribute transient:
      * atomicMode=NONE (sibling: ALL) - partial/non-atomic import
        flushes the program before its referenced TEA is persisted;
      * the same TEA embedded twice (TETA in trackedEntityTypes AND
        PTEA in programs; sibling: PTEA only, TET has no TETAs);
      * bare TEA {id,name,shortName,valueType} (sibling also sends
        aggregationType/unique/orgunitScope/displayInListNoProgram/
        confidential), bare program (sibling: accessLevel + tracker
        defaults), bare stage, TET without shortName/allowAuditLog;
      * programRuleVariables/Rules/Actions cross-referencing the
        not-yet-imported program/DEs/options in the same bundle.
    The JSON key is NOT the bug: sibling PTEA
    {"id":..., "trackedEntityAttribute":{"id":...}} imported fine;
    "attribute" in the 409 is the Hibernate property name. Adding
    the PTEA id alone (CI 51717200187) therefore changed nothing.
    Fix: sibling-shaped fields + staged atomicMode=ALL imports so
    every reference resolves against the DB, not the bundle.
    Sharing/publicAccess omitted (2.42 sharing model; admin is
    superuser, app/web log in as admin)."""
    des = [_de(DE_X, "Parity77368 X trigger", "BOOLEAN"),
           _de(DE_Y, "Parity77368 Y choice", "TEXT",
               optionSet={"id": OS_})]
    des += [_de(u, lab, "TEXT") for _k, u, lab, _v in TEXT_DES]
    stage_des = [{"id": f"Par77368E{i:02d}", "dataElement": {"id": d["id"]},
                  "compulsory": False, "displayInReports": True,
                  "sortOrder": i + 1, "allowProvidedElsewhere": False}
                 for i, d in enumerate(des)]
    pqrs = [u for k, u, _l, _v in TEXT_DES if k in "pqrs"]

    def act(n, rule, atype, de, **kw):
        return {"id": f"Par77368A{n:02d}", "programRule": {"id": rule},
                "programRuleActionType": atype,
                "dataElement": {"id": de}, **kw}
    # Seed variant B (ACTIVE): neither branch rule carries an
    # option action. The single HIDEOPTION Y/Gamma lives in the
    # separate always-on rule Par77368R03 (condition "true",
    # priority 3), so R02's SETMANDATORYFIELD Y has no option
    # action beside it (website Alpha/Beta chips both left Y
    # required, Complete blocked: CI 51735288685/51733408479),
    # while DE Y still has a HIDEOPTION action = bug trigger.
    # Surviving actions keep their original UIDs; the duplicate
    # branch-rule HIDEOPTION (old Par77368A06) is dropped, so
    # this assumes the documented empty DB (a re-seed over a
    # variant-A DB would leave A06 behind on R01).
    actions = [act(1, "Par77368R01", "HIDEFIELD", DE_Y)]
    actions += [act(2 + i, "Par77368R01", "SETMANDATORYFIELD", u)
                for i, u in enumerate(pqrs)]
    actions += [act(7, "Par77368R02", "SETMANDATORYFIELD", DE_Y)]
    actions += [act(8 + i, "Par77368R02", "HIDEFIELD", u)
                for i, u in enumerate(pqrs)]
    actions += [act(12, "Par77368R03", "HIDEOPTION", DE_Y,
                    option={"id": OPT["GAMMA"]})]
    program = {"id": PRG, "name": "Parity77368", "shortName": "Parity77368",
               "programType": "WITH_REGISTRATION", "accessLevel": "OPEN",
               "trackedEntityType": {"id": TET},
               "organisationUnits": [{"id": OU}],
               "programTrackedEntityAttributes": [
                   {"id": "Par77368PA1",
                    "trackedEntityAttribute": {"id": TEA},
                    "searchable": True, "displayInList": True,
                    "mandatory": False, "sortOrder": 1}],
               "programStages": [{"id": STG}],
               "displayIncidentDate": False,
               "selectEnrollmentDatesInFuture": True,
               "selectIncidentDatesInFuture": True,
               "onlyEnrollOnce": False,
               "useFirstStageDuringRegistration": False,
               "minAttributesRequiredToSearch": 0,
               "maxTeiCountToReturn": 50,
               "enrollmentDateLabel": "Enrollment date"}
    if cat_combo:
        program["categoryCombo"] = {"id": cat_combo}
    return [
        # 1: leaf objects only; nothing references anything else
        #    except options->optionSet and DE_Y->optionSet (same
        #    bundle, sibling-proven shape for DEs).
        ("leaf", {
            "organisationUnits": [{"id": OU, "name": "ParityOrg77368",
                                   "shortName": "ParityOrg77368",
                                   "openingDate": "2020-01-01"}],
            "optionSets": [{"id": OS_, "name": "Parity77368 options",
                            "valueType": "TEXT"}],
            "options": [{"id": OPT[k], "name": k.title(), "code": k,
                         "sortOrder": i + 1, "optionSet": {"id": OS_}}
                        for i, k in enumerate(["ALPHA", "BETA", "GAMMA"])],
            "dataElements": des,
            "trackedEntityAttributes": [
                {"id": TEA, "name": "ParityName77368",
                 "shortName": "ParityName77368", "valueType": "TEXT",
                 "aggregationType": "NONE", "unique": False,
                 "orgunitScope": False, "displayInListNoProgram": True,
                 "confidential": False}]}),
        # 2: TET+TETA; TEA already in DB from stage 1.
        ("tet", {
            "trackedEntityTypes": [
                {"id": TET, "name": "ParityPerson77368",
                 "shortName": "ParityPerson77368",
                 "allowAuditLog": False,
                 "trackedEntityTypeAttributes": [
                     {"id": "Par77368TT1",
                      "trackedEntityAttribute": {"id": TEA},
                      "searchable": True, "displayInList": True,
                      "mandatory": False, "sortOrder": 1}]}]}),
        # 3: program+PTEA and stage+PSDEs together (sibling shape:
        #    program embeds programStages ref, stage is top-level
        #    with program ref); TEA/TET/OU/DEs already in DB.
        ("program", {
            "programs": [program],
            "programStages": [{"id": STG, "name": "ParityStage77368",
                               "program": {"id": PRG}, "sortOrder": 1,
                               "repeatable": True,
                               "autoGenerateEvent": False,
                               "openAfterEnrollment": False,
                               "validationStrategy":
                                   "ON_UPDATE_AND_INSERT",
                               "programStageDataElements": stage_des}]}),
        # 4: rule variables + rules; program/DE already in DB.
        # API property is programRuleVariableSourceType (enum
        # DATAELEMENT_CURRENT_EVENT for DE X in current event);
        # docs shorthand "sourceType" is NOT a schema property and
        # was silently dropped -> 409 E4000 missing required
        # programRuleVariableSourceType (CI 51718170590, stages
        # leaf/tet/program 200). valueType mirrors DE X (BOOLEAN;
        # only compulsory for CALCULATED_VALUE, sent for clients).
        # Rules: program+name+condition compulsory, priority set,
        # description added (old model table lists it compulsory).
        ("rules", {
            "programRuleVariables": [
                {"id": "Par77368RV1", "name": "X77368",
                 "program": {"id": PRG},
                 "programRuleVariableSourceType":
                     "DATAELEMENT_CURRENT_EVENT",
                 "valueType": "BOOLEAN",
                 "dataElement": {"id": DE_X},
                 "useCodeForOptionSet": False}],
            "programRules": [
                {"id": "Par77368R01", "name": "Parity77368 X yes",
                 "description": "X=Yes: hide Y, mandatory P..S",
                 "program": {"id": PRG}, "condition": "#{X77368}",
                 "priority": 1},
                {"id": "Par77368R02", "name": "Parity77368 X no",
                 "description": "X=No: mandatory Y, hide P..S",
                 "program": {"id": PRG}, "condition": "!#{X77368}",
                 "priority": 2},
                # Variant B: always-on HIDEOPTION rule, separate
                # from both branch rules (see actions above).
                # Condition "true" = always performed (DHIS2
                # program-rule docs, web + Android); chosen over
                # d2:hasValue('X77368') so the hide does not
                # depend on hasValue semantics for boolean false
                # in the X=No branch that matters.
                {"id": "Par77368R03",
                 "name": "Parity77368 hide Gamma",
                 "description": "Always: hide Gamma option on Y "
                                "(seed variant B)",
                 "program": {"id": PRG}, "condition": "true",
                 "priority": 3}]}),
        # 5: actions; rules/DEs/option already in DB. Required:
        # programRule + programRuleActionType; dataElement for
        # HIDEFIELD/SETMANDATORYFIELD/HIDEOPTION, option for
        # HIDEOPTION. content/data/location compulsory only for
        # DISPLAY*/SHOW*/ASSIGN types, not used here.
        ("actions", {"programRuleActions": actions}),
    ]


OU_KEYS = ("organisationUnits", "dataViewOrganisationUnits",
           "teiSearchOrganisationUnits")


def _me_ou_state(c):
    fields = ",".join(f"{k}[id]" for k in OU_KEYS)
    code, me = c.json("GET", f"/api/me?fields=id,username,{fields}")
    print("me OU state", code, me, flush=True)
    ok = code == 200 and isinstance(me, dict) and all(
        any(o.get("id") == OU for o in me.get(k) or [])
        for k in OU_KEYS)
    return code, me, ok


def assign_admin_ou(c):
    """Assign capture/data-view/TEI-search OU to admin, verified,
    BEFORE the TEI seed (sibling dhis2-58142 seed.py pattern).

    CI 51720082279: all metadata stages 200 and the old fire-and-
    forget PUT /api/users/{id} also 200 (updated=1), yet the TEI
    import 409d E1000 'has no write access to OrganisationUnit' and
    TEI verify 403d E1006 'needs search or data capture org units'
    -- the assignment was never read back, so a PUT that did not
    take (or a session principal cached before it, this Client
    keeps cookies; sibling re-auths per request) went unnoticed.
    Fix: PUT full user, read back ALL THREE lists via /api/me,
    JSON-Patch fallback if any is missing, read back again, then
    drop the cookie session so the tracker calls re-authenticate
    with a principal that carries the OUs, and verify once more.
    Fail closed before TEI seed on any miss."""
    code, me, ok = _me_ou_state(c)
    if code != 200 or not isinstance(me, dict) or not me.get("id"):
        raise RuntimeError(f"seed gate: /api/me code={code} me={me} "
                           "(blank-DB admin/district assumption wrong?)")
    uid = me["id"]
    if ok:
        print("admin already assigned OU (all three scopes)",
              flush=True)
    else:
        code, user = c.json("GET", f"/api/users/{uid}?fields=:owner")
        if code == 200 and isinstance(user, dict):
            for k in OU_KEYS:
                user[k] = [{"id": OU}]
            code, d = c.json("PUT", f"/api/users/{uid}", user)
            print("assign OU via PUT user", code, str(d)[:800],
                  flush=True)
        code, me, ok = _me_ou_state(c)
        if not ok:
            patch = [{"op": "replace", "path": f"/{k}",
                      "value": [{"id": OU}]} for k in OU_KEYS]
            code, d = c.json(
                "PATCH", f"/api/users/{uid}", patch,
                headers={"Content-Type":
                         "application/json-patch+json"})
            print("assign OU via PATCH user", code, str(d)[:800],
                  flush=True)
            code, me, ok = _me_ou_state(c)
        if not ok:
            raise RuntimeError(
                "seed gate: admin OU assignment not verified in all "
                f"of {OU_KEYS} me={me}")
    # Fresh principal: clear the cookie session so Basic auth reloads
    # capture/search OUs before tracker write/read (stale-session
    # principal is the other half of the 409/403 above).
    if getattr(c, "jar", None) is not None:
        c.jar.clear()
    code, _info = c.json("GET", "/api/system/info")
    if code != 200:
        raise RuntimeError("seed gate: auth broken after OU "
                           f"assignment code={code} (password not "
                           "preserved?)")
    code, me, ok = _me_ou_state(c)
    if not ok:
        raise RuntimeError(
            "seed gate: admin OU assignment lost after fresh auth "
            f"me={me}")
    print("admin OU assignment verified (capture/dataView/"
          "teiSearch, fresh auth)", flush=True)


def seed_metadata(c):
    code, d = c.json("GET", "/api/categoryCombos?fields=id,name&paging=false")
    combos = d.get("categoryCombos", []) if isinstance(d, dict) else []
    print("categoryCombos", code, combos, flush=True)
    default = next((x["id"] for x in combos
                    if x.get("name") == "default"), None)
    # Staged atomic imports (sibling dhis2-58142 used atomicMode=ALL;
    # the old single atomicMode=NONE bundle 409d on transient
    # PTEA.attribute in CI 51715963780 and 51717200187). Fail closed
    # per stage so the log names the exact bundle that breaks.
    for stage_name, payload in metadata_stages(default):
        code, d = c.json(
            "POST",
            "/api/metadata?importStrategy=CREATE_AND_UPDATE"
            "&atomicMode=ALL",
            payload)
        print("metadata import", stage_name, code, str(d)[:3000],
              flush=True)
        status = d.get("status") if isinstance(d, dict) else None
        if code not in (200, 201) or status not in ("OK", None):
            raise RuntimeError(
                f"seed gate: metadata stage {stage_name} failed "
                f"code={code} body={str(d)[:1500]}")
    # Gate on what the app actually needs, not the import summary shape.
    for path, want in [
            (f"/api/programs/{PRG}?fields=id,name,organisationUnits[id]",
             PRG),
            (f"/api/programRules?filter=program.id:eq:{PRG}"
             "&fields=id,name,condition,"
             "programRuleActions[programRuleActionType,dataElement[id],"
             "option[id]]&paging=false", "SETMANDATORYFIELD"),
            (f"/api/programStages/{STG}?fields=id,"
             "programStageDataElements[dataElement[id],compulsory]", DE_Y)]:
        code, d = c.json("GET", path)
        print("seed verify", path, code, str(d)[:1500], flush=True)
        if code != 200 or want not in str(d):
            raise RuntimeError(f"seed gate failed {path} code={code} "
                               f"want {want} in response (see log)")
    # Admin must capture/search in the seeded org unit or the TEI
    # seed 409s / verify 403s and the Android app syncs an empty
    # program list. Verified assignment BEFORE TEI seed (above).
    assign_admin_ou(c)
    today = datetime.date.today().isoformat()
    code, d = c.json("POST", "/api/tracker?async=false"
                     "&importStrategy=CREATE_AND_UPDATE",
                     {"trackedEntities": [{
                         "trackedEntity": TEI, "trackedEntityType": TET,
                         "orgUnit": OU,
                         "attributes": [{"attribute": TEA,
                                         "value": "Parity Person 77368"}],
                         "enrollments": [{
                             "enrollment": ENR, "program": PRG,
                             "orgUnit": OU, "enrolledAt": today,
                             "occurredAt": today, "status": "ACTIVE"}]}]})
    print("seed TEI/enrollment", code, str(d)[:1500], flush=True)
    code, d = c.json("GET", f"/api/tracker/trackedEntities/{TEI}"
                     "?fields=trackedEntity,attributes[attribute,value],"
                     "enrollments[enrollment,program,status]")
    print("seed TEI verify", code, str(d)[:1000], flush=True)
    if code != 200 or ENR not in str(d):
        raise RuntimeError("seed gate: TEI/enrollment not stored")
    # Capture web app launch URL (website arm discovers it the same way)
    code, apps = c.json("GET", "/api/apps")
    print("installed apps", code,
          [(a.get("name"), a.get("launchUrl"))
           for a in apps] if isinstance(apps, list) else str(apps)[:500],
          flush=True)


def events(c):
    """Readback, scoped + fallbacks (Fix8, CI 51724055076).

    That run's only query was events?program=PRG and every poll
    returned 200 {"events":[]} with after=all-null. Two distinct
    causes were conflated: (a) Complete genuinely never saved
    (form still open, Y "This field is required" -- website arm
    fix), and (b) this readback was fragile: no orgUnit scoping
    (sibling dhis2-58142: orgUnit is mandatory on tracker
    trackedEntities in 2.40, and unscoped tracker queries can
    silently return [] for a capture-OU the session principal
    does not carry), only the "events" key (2.40 returns
    "instances"), and no enrollment/TEI filter, so a saved event
    could be missed -- or another arm's event picked up.
    Now: union of (1) program+orgUnit+programStage+enrollment
    scoped events, (2) the old program-only events query, and
    (3) the seeded TEI's nested enrollment events (definitive:
    no OU/program filtering at all); accept events/instances;
    keep only this enrollment/TEI when those fields come back;
    dedupe by event UID; log code+raw body per query so an empty
    readback is distinguishable from a failed/filtered one."""
    fields = ("event,status,occurredAt,orgUnit,enrollment,"
              "trackedEntity,dataValues[dataElement,value]")
    queries = [
        ("scoped", f"/api/tracker/events?program={PRG}"
                   f"&orgUnit={OU}&programStage={STG}"
                   f"&enrollment={ENR}&fields={fields}"
                   "&paging=false"),
        ("program-only", f"/api/tracker/events?program={PRG}"
                         f"&fields={fields}&paging=false"),
        ("tei-nested", f"/api/tracker/trackedEntities/{TEI}"
                       "?fields=enrollments[enrollment,program,"
                       f"status,events[{fields}]]"),
    ]
    found = {}
    for name, path in queries:
        code, d = c.json("GET", path)
        evs = []
        if isinstance(d, dict):
            evs = d.get("events") or d.get("instances") or []
            if name == "tei-nested":
                evs = [e for enr in d.get("enrollments") or []
                       if enr.get("enrollment") in (ENR, None)
                       for e in enr.get("events") or []]
        kept = [e for e in evs if isinstance(e, dict)
                and e.get("enrollment") in (ENR, None)
                and e.get("trackedEntity") in (TEI, None)]
        print("events", name, code, "raw", str(d)[:1200],
              "kept", len(kept), flush=True)
        for e in kept:
            if e.get("event"):
                found[e["event"]] = e
    evs = list(found.values())
    print("events union", len(evs), str(evs)[:1500], flush=True)
    return evs


def seed():
    global _seeded
    c = client()
    if not _seeded:
        seed_metadata(c)
        _seeded = True
    evs = events(c)
    if evs:  # reset between arms: delete prior arm's event(s)
        code, d = c.json("POST", "/api/tracker?async=false"
                         "&importStrategy=DELETE",
                         {"events": [{"event": e["event"]} for e in evs]})
        print("delete prior events", code, str(d)[:800], flush=True)
        if events(c):
            raise RuntimeError("seed gate: prior events not deleted")
    return get()


def get():
    evs = events(client())
    out = {"x": None, "y": None, "status": None,
           **{k: None for k, _l, _v in FILL}}
    if not evs:
        return out
    # Prefer a COMPLETED event over an ACTIVE save of the same
    # form (same occurredAt date would otherwise tie-break by
    # dict order and could verdict on the incomplete copy).
    ev = sorted(evs, key=lambda e: (e.get("status") == "COMPLETED",
                                    e.get("occurredAt") or ""))[-1]
    vals = {dv["dataElement"]: dv.get("value")
            for dv in ev.get("dataValues", [])}
    out["status"] = ev.get("status")
    out["x"] = {"true": True, "false": False}.get(
        str(vals.get(DE_X)).lower())
    out["y"] = vals.get(DE_Y)
    for k, u, _l, _v in TEXT_DES:
        if k in out:
            out[k] = vals.get(u)
    return out


def wait_event(tag, timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        after = get()
        print(tag, "poll", after, flush=True)
        if after["status"] == "COMPLETED":
            return after
        time.sleep(15)
    return get()


def login_app(tag):
    r = dump(tag + "-login0")
    print("LOGIN UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    set_field(["server", "url"], ["Server URL", "Server address",
                                  "Server"], APP_URL, tag + "-server")
    set_field(["username", "user"], ["Username", "User name"],
              "admin", tag + "-user")
    set_field(["password"], ["Password"], "district", tag + "-pass")
    hide_kb()
    dump(tag + "-login-filled")
    tap_any(["login", "log_in"], ["LOG IN", "Log in", "Login"],
            tag + "-submit")
    # First login syncs metadata + TEIs; can take minutes on DHIS2.
    for i in range(40):
        time.sleep(15)
        r = dump(tag + f"-sync{i}")
        print("SYNC UI", i, texts(r), flush=True)
        r = dismiss_dialogs(r, tag)
        t = " ".join((x[0] or "") for x in texts(r))
        if "Parity77368" in t or "ParityOrg77368" in t:
            return r
        if any(s in t for s in ("Invalid", "Could not", "Failed",
                                "No connection", "error")) and i > 2:
            raise RuntimeError(f"login/sync error ui={texts(r)}")
    raise RuntimeError("login gate: program/org unit never appeared "
                       f"after sync wait ui={texts(r)}")


def open_form(tag):
    scroll_to("Parity77368", tag + "-program")
    tap_any([], ["Parity77368"], tag + "-open-program")
    time.sleep(3)
    r = dump(tag + "-after-program")
    print("AFTER PROGRAM UI", texts(r), flush=True)
    if exact_nodes(r, "ParityOrg77368"):
        tap_any([], ["ParityOrg77368"], tag + "-orgunit")
        time.sleep(3)
        r = dump(tag + "-after-orgunit")
        print("AFTER ORGUNIT UI", texts(r), flush=True)
    # Search the seeded TEI (list may already show it after sync).
    if not exact_nodes(r, "Parity Person 77368"):
        if not try_tap(["search"], ["Search"], tag + "-search-open"):
            print("no search control; TEI list as-is", flush=True)
        else:
            time.sleep(2)
            r = dump(tag + "-search")
            print("SEARCH UI", texts(r), flush=True)
            try:
                set_field(["search", "query"], ["Search"],
                          "Parity Person 77368", tag + "-search-type")
            except Exception as e:
                print("search field miss", e, flush=True)
            time.sleep(3)
            r = dump(tag + "-search-results")
            print("SEARCH RESULTS UI", texts(r), flush=True)
    scroll_to("Parity Person 77368", tag + "-tei")
    tap_any([], ["Parity Person 77368"], tag + "-open-tei")
    time.sleep(3)
    r = dump(tag + "-dashboard")
    print("DASHBOARD UI", texts(r), flush=True)
    # Add an event in the stage: stage row, Add new, or FAB (+).
    if not try_tap([], ["ParityStage77368"], tag + "-stage"):
        if not try_tap(["fab", "add"], ["Add new", "Add", "New", "+"],
                       tag + "-add-event"):
            raise RuntimeError(f"no stage/add-event control ui={texts(r)}")
    time.sleep(3)
    r = dump(tag + "-stage-open")
    print("STAGE UI", texts(r), flush=True)
    # Stage screen may list events with its own add control.
    if not find(r, substr="Parity77368 X trigger"):
        try_tap(["fab", "add"], ["Add new", "Add", "New", "+"],
                tag + "-add-event2")
        time.sleep(3)
        r = dump(tag + "-event-date")
        print("EVENT DATE UI", texts(r), flush=True)
    # Event-date dialog defaults to today: confirm it if present.
    if exact_nodes(r, "OK") or exact_nodes(r, "Save"):
        if not find(r, substr="Parity77368 X trigger"):
            try_tap([], ["OK", "Save", "Done"], tag + "-date-ok")
            time.sleep(3)
            r = dump(tag + "-form0")
            print("FORM UI", texts(r), flush=True)
    scroll_to("Parity77368 X trigger", tag + "-form-gate")


def answer_x_no(tag):
    scroll_to("Parity77368 X trigger", tag + "-x")
    r = dump(tag + "-x-ui")
    print("X UI", texts(r), flush=True)
    # Boolean DE renders Yes/No options; exact "No" below the X label.
    lab = [n for n in nodes(r)
           if "X trigger" in (n.get("text") or "")]
    nos = exact_nodes(r, "No")
    if lab and nos:
        ly = center(lab[0])[1]
        below = [n for n in nos if center(n)[1] >= ly]
        tap_node((below or nos)[0])
    elif nos:
        tap_node(nos[0])
    else:
        raise RuntimeError(f"no Yes/No control for X ui={texts(r)}")
    time.sleep(2)
    r = dump(tag + "-x-answered")
    print("X ANSWERED UI (Y visible? P..S hidden?)", texts(r),
          flush=True)


def fill_text_fields(tag):
    for k, lab, val in FILL:
        scroll_to(lab, tag + f"-{k}")
        set_field_by_label(lab, val, tag + f"-{k}-set")
        hide_kb()
        time.sleep(1)
    dump(tag + "-fields-filled")


def complete_attempt(tag):
    """Tap complete/save; return True if still on form (blocked)."""
    r = dump(tag + "-before-complete")
    print("BEFORE COMPLETE UI", texts(r), flush=True)
    # Overflow menu may hold Complete; bottom button is usually Save.
    if not try_tap([], ["Complete", "COMPLETE"], tag + "-complete"):
        tap_any(["save"], ["Save", "SAVE", "Done"], tag + "-save")
    time.sleep(3)
    r = dump(tag + "-after-complete")
    print("AFTER COMPLETE UI", texts(r), flush=True)
    # Confirm/complete dialog variants.
    for lab in ("Complete", "COMPLETE", "Yes", "OK"):
        if exact_nodes(r, lab) and find(r, substr="omplete"):
            tap_any([], [lab], tag + "-complete-confirm")
            time.sleep(3)
            r = dump(tag + "-after-confirm")
            print("AFTER CONFIRM UI", texts(r), flush=True)
            break
    t = " ".join((x[0] or "") for x in texts(r))
    blocked = ("Parity77368 X trigger" in t
               or "mandatory" in t.lower() or "required" in t.lower())
    print(tag, "complete blocked-on-form:", blocked, flush=True)
    if exact_nodes(r, "OK") and blocked:
        tap_any([], ["OK"], tag + "-error-ok")
        time.sleep(2)
    return blocked


def fill_y_alpha(tag):
    scroll_to("Parity77368 Y choice", tag + "-y")
    r = dump(tag + "-y-ui")
    print("Y UI", texts(r), flush=True)
    if not exact_nodes(r, "Alpha"):
        tap_any([], ["Parity77368 Y choice"], tag + "-y-open")
        time.sleep(2)
        r = dump(tag + "-y-options")
        print("Y OPTIONS UI (Gamma should be hidden)", texts(r),
              flush=True)
    tap_any([], ["Alpha"], tag + "-y-alpha")
    time.sleep(2)
    dump(tag + "-y-filled")


def sync_and_wait(tag):
    # Data may auto-sync on save when online; also try manual sync
    # controls, then judge only by server state.
    for i in range(4):
        after = get()
        print(tag, "pre-sync poll", after, flush=True)
        if after["status"] == "COMPLETED":
            return after
        r = dump(tag + f"-sync-try{i}")
        print("SYNC TRY UI", texts(r), flush=True)
        if not (try_tap(["sync"], ["Sync now", "Sync", "Synchronize"],
                        tag + "-sync-tap")
                or try_tap([], ["More options"], tag + "-overflow")):
            break
        time.sleep(5)
    return wait_event(tag, timeout=300)


def arm(apk, tag, second=False):
    before = seed()
    print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    login_app(tag)
    open_form(tag)
    if second:  # alt route: specified fields first, X=No last
        fill_text_fields(tag)
        answer_x_no(tag)
    else:
        answer_x_no(tag)
        fill_text_fields(tag)
    blocked = complete_attempt(tag)
    if blocked:  # mandatory Y enforced: specified fallback answer
        fill_y_alpha(tag)
        blocked2 = complete_attempt(tag + "-retry")
        print(tag, "still blocked after Y=Alpha:", blocked2, flush=True)
    after = sync_and_wait(tag)
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}


if __name__ == "__main__":
    run_main(arm)
