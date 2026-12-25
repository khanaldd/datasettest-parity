#!/usr/bin/env python3
"""dhis2-58142 seed/reset/readback (LOCAL PREP, NOT RUN, NOT PROVEN).

Blank-DB DHIS2 2.40.3 (admin/district, created by DHIS2 on first boot)
+ fixed-UID metadata via POST /api/metadata:
  org unit, ATTRIBUTE category "Implementing partner" (Partner A/B),
  non-default category combo on a WITH_REGISTRATION tracker program,
  4 TEI attributes, 1 stage with 4 tracker data elements.
Program categoryCombo != default is the whole case: an event saved
without a valid attribute option combo is rejected at sync with
'Valid attribute option combo must be specified since program does
not have the default category combo' (reporter, community.dhis2.org
t/58142; fix ANDROAPP-6160 in app 2.9.1.1).

Every step is verified fail-closed and printed (explore evidence):
metadata import status, generated category option combos (maintenance
update, explicit-import fallback), program->categoryCombo link, and
admin org-unit assignment (without it the app/web see no program).
Made-up disposable accounts only; admin/district is DHIS2's public
blank-DB default, not a personal credential.
"""
import base64
import json
import os
import re
import time
import urllib.error
import urllib.request

BASE = os.environ.get("DHIS2_URL", "http://127.0.0.1:12942").rstrip("/")
APP_URL = os.environ.get("DHIS2_APP_URL", "http://10.0.2.2:12942")
USER = os.environ.get("DHIS2_USER", "admin")
PASS = os.environ.get("DHIS2_PASS", "district")

# Fixed 11-char UIDs (letter + 10 alphanumerics) so re-seeding every
# arm is CREATE_AND_UPDATE on the same objects, never duplicates.
OU = "ParityOU581"
CO_A, CO_B = "ParityPA581", "ParityPB581"          # category options
CAT = "ParityCat58"                                # Implementing partner
CC = "ParityCC581"                                 # category combo (AOC)
COC_A, COC_B = "ParityCOA58", "ParityCOB58"        # fallback COC ids
TET = "ParityTET58"
TEA_FIRST, TEA_LAST = "ParityFN581", "ParityLN581"
TEA_AGE, TEA_VILLAGE = "ParityAge58", "ParityVil58"
DE_REASON, DE_WEIGHT = "ParityDE158", "ParityDE258"
DE_TEMP, DE_NOTES = "ParityDE358", "ParityDE458"
PROGRAM, STAGE = "ParityPrg58", "ParityStg58"
for _uid in (OU, CO_A, CO_B, CAT, CC, COC_A, COC_B, TET, TEA_FIRST,
             TEA_LAST, TEA_AGE, TEA_VILLAGE, DE_REASON, DE_WEIGHT,
             DE_TEMP, DE_NOTES, PROGRAM, STAGE):
    assert re.fullmatch(r"[A-Za-z][A-Za-z0-9]{10}", _uid), _uid

OU_NAME = "Parity Org Unit"
PROGRAM_NAME = "Parity Tracker 58142"
STAGE_NAME = "Parity Visit"
CATEGORY_NAME = "Implementing partner"
PARTNER_A, PARTNER_B = "Parity Partner A", "Parity Partner B"
LAST_NAME, AGE, VILLAGE = "Case58142", "34", "Parity Village"
DE_VALUES = {"Visit reason": "Parity visit", "Weight kg": "70",
             "Temperature": "37", "Visit notes": "Parity notes 58142"}
RIGHT = {"attribute_option_combo": PARTNER_A}
WRONG = {"attribute_option_combo": None}
SHARE = {"publicAccess": "rwrw----", "externalAccess": False}


def req(method, path, body=None, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, method=method, data=data)
    r.add_header("Authorization", "Basic " + base64.b64encode(
        f"{USER}:{PASS}".encode()).decode())
    if data:
        r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            code, txt = resp.status, resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        code, txt = e.code, e.read().decode("utf-8", "ignore")
    except Exception as e:  # connection refused while DHIS2 boots
        print("http", method, path, "ERR", e, flush=True)
        return 0, ""
    print("http", method, path, code, txt[:900], flush=True)
    try:
        return code, json.loads(txt)
    except Exception:
        return code, txt


def wait_health(timeout=900):
    """DHIS2 first boot (schema + default metadata) takes minutes."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        code, d = req("GET", "/api/system/info", timeout=30)
        if code == 200 and isinstance(d, dict):
            print("dhis2 system/info version", d.get("version"),
                  "revision", d.get("revision"), flush=True)
            return d
        time.sleep(10)
    raise RuntimeError(f"DHIS2 not healthy in {timeout}s "
                       "(check docker logs; harness failure, no verdict)")


def _tea(uid, name, value_type):
    return {"id": uid, "name": name, "shortName": name,
            "valueType": value_type, "aggregationType": "NONE",
            "unique": False, "orgunitScope": False,
            "displayInListNoProgram": True, "confidential": False, **SHARE}


def _de(uid, name, value_type):
    return {"id": uid, "name": name, "shortName": name,
            "valueType": value_type, "domainType": "TRACKER",
            "aggregationType": "NONE", **SHARE}


def metadata_payload():
    pteas = [{"id": f"ParityPT{i}58",
              "trackedEntityAttribute": {"id": uid},
              "mandatory": True, "searchable": True,
              "displayInList": True, "sortOrder": i}
             for i, uid in enumerate(
                 (TEA_FIRST, TEA_LAST, TEA_AGE, TEA_VILLAGE), start=1)]
    psdes = [{"id": f"ParityPS{i}58", "dataElement": {"id": uid},
              "compulsory": True, "sortOrder": i,
              "displayInReports": True}
             for i, uid in enumerate(
                 (DE_REASON, DE_WEIGHT, DE_TEMP, DE_NOTES), start=1)]
    return {
        "organisationUnits": [{
            "id": OU, "name": OU_NAME, "shortName": OU_NAME,
            "openingDate": "2020-01-01"}],
        "categoryOptions": [
            {"id": CO_A, "name": PARTNER_A, "shortName": "Partner A",
             **SHARE},
            {"id": CO_B, "name": PARTNER_B, "shortName": "Partner B",
             **SHARE}],
        "categories": [{
            "id": CAT, "name": CATEGORY_NAME, "shortName": CATEGORY_NAME,
            "dataDimensionType": "ATTRIBUTE",
            "categoryOptions": [{"id": CO_A}, {"id": CO_B}], **SHARE}],
        "categoryCombos": [{
            "id": CC, "name": "Parity Partner Combo",
            "dataDimensionType": "ATTRIBUTE",
            "categories": [{"id": CAT}], **SHARE}],
        "trackedEntityTypes": [{
            "id": TET, "name": "Parity Person", "shortName": "Parity Person",
            "allowAuditLog": False, **SHARE}],
        "trackedEntityAttributes": [
            _tea(TEA_FIRST, "First name", "TEXT"),
            _tea(TEA_LAST, "Last name", "TEXT"),
            _tea(TEA_AGE, "Age years", "NUMBER"),
            _tea(TEA_VILLAGE, "Village", "TEXT")],
        "dataElements": [
            _de(DE_REASON, "Visit reason", "TEXT"),
            _de(DE_WEIGHT, "Weight kg", "NUMBER"),
            _de(DE_TEMP, "Temperature", "NUMBER"),
            _de(DE_NOTES, "Visit notes", "TEXT")],
        "programs": [{
            "id": PROGRAM, "name": PROGRAM_NAME, "shortName": PROGRAM_NAME,
            "programType": "WITH_REGISTRATION", "accessLevel": "OPEN",
            "trackedEntityType": {"id": TET},
            "categoryCombo": {"id": CC},
            "organisationUnits": [{"id": OU}],
            "programTrackedEntityAttributes": pteas,
            "programStages": [{"id": STAGE}],
            "displayIncidentDate": False,
            "selectEnrollmentDatesInFuture": True,
            "selectIncidentDatesInFuture": True,
            "onlyEnrollOnce": False,
            "useFirstStageDuringRegistration": False,
            "minAttributesRequiredToSearch": 0,
            "maxTeiCountToReturn": 50,
            "enrollmentDateLabel": "Enrollment date", **SHARE}],
        "programStages": [{
            "id": STAGE, "name": STAGE_NAME, "program": {"id": PROGRAM},
            "sortOrder": 1, "repeatable": False,
            "autoGenerateEvent": False, "openAfterEnrollment": False,
            "validationStrategy": "ON_UPDATE_AND_INSERT",
            "programStageDataElements": psdes, **SHARE}],
    }


def import_metadata(payload, what):
    code, d = req("POST", "/api/metadata?importStrategy=CREATE_AND_UPDATE"
                          "&atomicMode=ALL", payload)
    status = d.get("status") if isinstance(d, dict) else None
    stats = (d.get("stats") if isinstance(d, dict) else None)
    print("metadata import", what, "code", code, "status", status,
          "stats", stats, flush=True)
    if code not in (200, 201) or status not in ("OK", None):
        raise RuntimeError(f"seed gate: metadata import {what} failed "
                           f"code={code} body={str(d)[:1500]}")
    return d


def ensure_cocs():
    """Category option combos must exist for Partner A/B or neither
    app nor web can offer/store the AOC. DHIS2 normally generates
    them from the combo; maintenance update forces it; explicit
    import is the fallback. Verified by readback either way."""
    for path in ("/api/maintenance/categoryOptionComboUpdate",
                 "/api/maintenance/categoryOptionComboUpdate.json"):
        code, _ = req("POST", path)
        if code in (200, 201, 204):
            break
    def fetch():
        code, d = req("GET", "/api/categoryOptionCombos"
                             f"?filter=categoryCombo.id:eq:{CC}"
                             "&fields=id,name,categoryOptions[id,name]"
                             "&paging=false")
        return d.get("categoryOptionCombos", []) if isinstance(d, dict) else []
    cocs = fetch()
    print("cocs after maintenance", cocs, flush=True)
    if not any(PARTNER_A in (c.get("name") or "") for c in cocs):
        import_metadata({"categoryOptionCombos": [
            {"id": COC_A, "name": PARTNER_A,
             "categoryCombo": {"id": CC},
             "categoryOptions": [{"id": CO_A}]},
            {"id": COC_B, "name": PARTNER_B,
             "categoryCombo": {"id": CC},
             "categoryOptions": [{"id": CO_B}]}]}, "explicit-cocs")
        cocs = fetch()
        print("cocs after explicit import", cocs, flush=True)
    a = next((c for c in cocs if PARTNER_A in (c.get("name") or "")), None)
    if not a:
        raise RuntimeError(f"seed gate: no COC for {PARTNER_A}; cocs={cocs}")
    return cocs


def assign_admin_ou():
    """Admin needs the OU in capture scope or app/web show no program.
    PUT full user (password omitted = preserved in DHIS2), JSON-Patch
    fallback; verified via /api/me + auth still working afterwards."""
    scopes = ("organisationUnits", "dataViewOrganisationUnits",
              "teiSearchOrganisationUnits")
    code, me = req("GET", "/api/me?fields=id,username,"
                          + ",".join(f"{k}[id]" for k in scopes))
    if code != 200:
        raise RuntimeError(f"seed gate: /api/me code={code} (blank-DB "
                           "admin/district assumption wrong?)")
    print("admin OU scopes before",
          {k: [o.get("id") for o in me.get(k) or []] for k in scopes},
          flush=True)
    if all(any(o.get("id") == OU for o in me.get(k) or [])
           for k in scopes):
        print("admin already assigned OU (all scopes)", flush=True)
        return
    uid = me["id"]
    code, user = req("GET", f"/api/users/{uid}?fields=:owner")
    if code == 200 and isinstance(user, dict):
        for key in ("organisationUnits", "dataViewOrganisationUnits",
                    "teiSearchOrganisationUnits"):
            user[key] = [{"id": OU}]
        code, d = req("PUT", f"/api/users/{uid}", user)
        print("assign OU via PUT user code", code, flush=True)
    code, me = req("GET", "/api/me?fields=id,"
                          + ",".join(f"{k}[id]" for k in scopes))
    if not all(any(o.get("id") == OU for o in me.get(k) or [])
               for k in scopes):
        # JSON Patch fallback (metadata PATCH support in 2.40).
        patch = [{"op": "replace", "path": f"/{k}",
                  "value": [{"id": OU}]}
                 for k in ("organisationUnits",
                           "dataViewOrganisationUnits",
                           "teiSearchOrganisationUnits")]
        r = urllib.request.Request(BASE + f"/api/users/{uid}",
                                   method="PATCH",
                                   data=json.dumps(patch).encode())
        r.add_header("Authorization", "Basic " + base64.b64encode(
            f"{USER}:{PASS}".encode()).decode())
        r.add_header("Content-Type", "application/json-patch+json")
        try:
            with urllib.request.urlopen(r, timeout=60) as resp:
                print("assign OU via PATCH code", resp.status,
                      resp.read().decode("utf-8", "ignore")[:500],
                      flush=True)
        except Exception as e:
            print("assign OU PATCH failed", e, flush=True)
        code, me = req("GET", "/api/me?fields=id,"
                              + ",".join(f"{k}[id]" for k in scopes))
    print("admin OU scopes after",
          {k: [o.get("id") for o in me.get(k) or []]
           for k in scopes} if isinstance(me, dict) else me,
          flush=True)
    if code != 200 or not all(
            any(o.get("id") == OU for o in me.get(k) or [])
            for k in scopes):
        raise RuntimeError(f"seed gate: admin OU assignment failed me={me}")
    code, _ = req("GET", "/api/system/info")
    if code != 200:
        raise RuntimeError("seed gate: auth broken after user update "
                           "(password not preserved?)")
    print("admin OU assignment verified", flush=True)


def _instances(d, key):
    # Tracker API in 2.40 returns {"instances": [...]}, not
    # {"trackedEntities"/"events": [...]} (CI 51720725075 log:
    # trackedEntities GET returned the website TEI under
    # "instances" while get_state reported tei_present=False).
    # Reading only the legacy key made _teis/get_state always
    # empty: reset() silently no-opped and every readback --
    # including a correctly saved event -- verdicts as absent.
    if not isinstance(d, dict):
        return []
    return d.get("instances") or d.get(key) or []


def _teis(first_name=None):
    # orgUnit is mandatory on this endpoint in 2.40: without it the
    # call 409s ("At least one organisation unit must be specified",
    # CI 51716034039), _teis silently returns [], reset() no-ops and
    # get_state() can never see the TEI/event it must verdict on.
    code, d = req("GET", f"/api/tracker/trackedEntities?program={PROGRAM}"
                         f"&orgUnit={OU}"
                         "&fields=trackedEntity,attributes[attribute,value],"
                         "enrollments[enrollment]&paging=false")
    teis = _instances(d, "trackedEntities")
    if first_name is None:
        return teis
    return [t for t in teis if any(
        a.get("attribute") == TEA_FIRST and a.get("value") == first_name
        for a in t.get("attributes") or [])]


def reset(first_name):
    """Delete this arm's TEI/enrollments/events (unique first name per
    arm, so a reset miss cannot contaminate another arm's readback)."""
    teis = _teis(first_name)
    if teis:
        payload = {"trackedEntities": [{"trackedEntity": t["trackedEntity"]}
                                       for t in teis]}
        code, d = req("POST", "/api/tracker?importStrategy=DELETE"
                              "&async=false", payload)
        print("reset delete", first_name, code, str(d)[:600], flush=True)
    left = _teis(first_name)
    if left:
        raise RuntimeError(f"seed gate: reset left TEIs for "
                           f"{first_name}: {left}")
    print("reset clean", first_name, flush=True)


def server_counts(first_name=None):
    """Unfiltered server counts (51767251377 diagnostic): TEIs in
    program+OU with NO first-name filter, TEIs in OU alone (no
    program), events in program, and admin OU scopes. Separates
    'never uploaded' (all zero) from 'uploaded but filtered
    readback missed it' (count >0, name mismatch). orgUnit stays
    on TEI queries: without it 2.40 409s (see _teis)."""
    def teis(query):
        code, d = req("GET", "/api/tracker/trackedEntities?" + query
                             + "&fields=trackedEntity,"
                               "attributes[attribute,value]"
                               "&paging=false")
        rows = _instances(d, "trackedEntities")
        names = [next((a.get("value") for a in t.get("attributes")
                       or [] if a.get("attribute") == TEA_FIRST),
                      None) for t in rows]
        return code, len(rows), names
    c1, n_prog, names_prog = teis(f"program={PROGRAM}&orgUnit={OU}")
    c2, n_ou, names_ou = teis(f"orgUnit={OU}")
    code, d = req("GET", f"/api/tracker/events?program={PROGRAM}"
                         "&fields=event,status,orgUnit,"
                         "attributeOptionCombo&paging=false")
    events = _instances(d, "events")
    scopes = ("organisationUnits", "dataViewOrganisationUnits",
              "teiSearchOrganisationUnits")
    code_me, me = req("GET", "/api/me?fields=id,username,"
                             + ",".join(f"{k}[id]" for k in scopes))
    counts = {
        "tei_program_ou": n_prog, "tei_program_ou_names": names_prog,
        "tei_ou_only": n_ou, "tei_ou_only_names": names_ou,
        "events_program": len(events),
        "event_statuses": [e.get("status") for e in events],
        "event_org_units": [e.get("orgUnit") for e in events],
        "first_name": first_name,
        "first_name_on_server": bool(
            first_name and first_name in names_prog),
        "admin_scopes": {k: [o.get("id") for o in me.get(k) or []]
                         for k in scopes}
        if isinstance(me, dict) else None,
        "codes": [c1, c2, code, code_me]}
    print("SERVER COUNTS", counts, flush=True)
    return counts


def get_state(first_name):
    """Canonical verdict state + detail. Wrong manifestation is either
    no server event at all (sync rejected) or an event whose AOC is
    null; both canonicalize to WRONG, detail keeps them distinct."""
    teis = _teis(first_name)
    enrollments = {e["enrollment"] for t in teis
                   for e in t.get("enrollments") or []}
    code, d = req("GET", f"/api/tracker/events?program={PROGRAM}"
                         "&fields=event,attributeOptionCombo,"
                         "attributeCategoryOptions,status,orgUnit,"
                         "enrollment,trackedEntity,"
                         "dataValues[dataElement,value]&paging=false")
    events = [e for e in _instances(d, "events")
              if e.get("enrollment") in enrollments
              or e.get("trackedEntity") in {t["trackedEntity"] for t in teis}]
    detail = {"tei_present": bool(teis), "event_present": bool(events),
              "events_raw": events}
    if not events:
        return dict(WRONG), detail
    aoc_uid = events[0].get("attributeOptionCombo")
    detail["aoc_uid"] = aoc_uid
    detail["status"] = events[0].get("status")
    if not aoc_uid:
        return dict(WRONG), detail
    code, coc = req("GET", f"/api/categoryOptionCombos/{aoc_uid}"
                           "?fields=id,name")
    name = coc.get("name") if isinstance(coc, dict) else None
    detail["aoc_name"] = name
    # COC name may be 'Parity Partner A' exactly (single category).
    if name and PARTNER_A in name:
        return dict(RIGHT), detail
    return {"attribute_option_combo": name}, detail


def seed(first_name):
    wait_health()
    import_metadata(metadata_payload(), "case-metadata")
    cocs = ensure_cocs()
    code, prog = req("GET", f"/api/programs/{PROGRAM}"
                            "?fields=id,name,accessLevel,"
                            "categoryCombo[id,name],"
                            "organisationUnits[id],"
                            "programStages[id,name]")
    if (code != 200 or (prog.get("categoryCombo") or {}).get("id") != CC):
        raise RuntimeError(f"seed gate: program categoryCombo link "
                           f"wrong prog={str(prog)[:800]}")
    if OU not in [o.get("id") for o in
                  prog.get("organisationUnits") or []]:
        raise RuntimeError(f"seed gate: program not linked to OU "
                           f"{OU} prog={str(prog)[:800]}")
    print("program access", prog.get("accessLevel"),
          "orgUnits", prog.get("organisationUnits"), flush=True)
    print("program verified", prog, "cocs", [c.get("name") for c in cocs],
          flush=True)
    assign_admin_ou()
    reset(first_name)
    before, detail = get_state(first_name)
    print("seed before", first_name, before, detail, flush=True)
    if before != WRONG:
        raise RuntimeError(f"seed gate: before state not empty {before}")
    return before


if __name__ == "__main__":
    import sys
    name = sys.argv[1] if len(sys.argv) > 1 else "ParitySeed58142"
    print(seed(name))
