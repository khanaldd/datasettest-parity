# Seed — connectyou-104 (prove harness built, NOT YET RUN, NOT PROVEN)
- Host http://127.0.0.1:11020; emulator http://10.0.2.2:11020 (DAVx5 base URL http://10.0.2.2:11020/remote.php/dav). Made-up accounts only (harness common.py defaults); admin parityadmin via compose.
- Per-arm seed in harness/prove_connectyou104.py seed(): ensure user parity, enable Contacts app (version unpinned, NC26-compatible from appstore), delete any prior Parity Connect104 vCard from ALL address books. No seed.py needed (API seed in harness, etar/jtx pattern).
- Per-arm device reset: uninstall ConnectYou + DAVx5, best-effort raw_contacts purge (wrong-account contact lives in ContactsProvider), fresh installs, DAVx5 login + Contacts collection enabled + sync before the task.
- Check: CardDAV PROPFIND all address books, GET .vcf, match FN/email; after = {present, fn, tel(digits), email, address, note} compared exactly to case.json wrong/right by harness/verdict.py.
- Order: website mode first (oracle kill-check), then explore (label lock), then full.
