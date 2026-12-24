# Seed draft — Waterfly #795 (NOT YET RUN)

No secrets in this file. Passwords/tokens are created at validation time and kept out of files.

1. Start compose draft (port 127.0.0.1:9402), register first user via web UI.
2. Create a Personal Access Token in web UI (Profile > OAuth / Personal Access Tokens — exact menu UNKNOWN, confirm). Use it for API seeding and check.json; never write it to disk in this folder.
3. Seed via API (Bearer token) or web UI, in order:
   - POST /api/v1/accounts {name:"Parity Default Checking", type:"asset", account_role:"defaultAsset", currency_code:"USD", opening_balance:"1000", opening_balance_date:"<first of current month>"}
   - POST /api/v1/accounts {name:"Parity Cash Wallet", type:"asset", account_role:"cashWalletAsset", currency_code:"USD", opening_balance:"500", opening_balance_date:"<first of current month>"}
     - If cashWalletAsset role is rejected, use defaultAsset (report says both types affected).
   - POST /api/v1/accounts {name:"Parity Groceries Store", type:"expense"}
   - POST /api/v1/categories {name:"Parity Food"}
   - POST /api/v1/budgets {name:"Parity Monthly Food"} then POST /api/v1/budgets/{id}/limits {start:"<first of current month>", end:"<last of current month>", amount:"400", currency_code:"USD"}
     - Exact limit payload UNKNOWN; confirm against API docs/response at validation.
   - Tag "parity-d-795" is created implicitly by transaction if API allows; otherwise POST /api/v1/tags {tag:"parity-d-795"}.
4. In Waterfly app: connect to http://10.0.2.2:9402 with PAT/OAuth (method UNKNOWN — follow app login screen), set default source account to "Parity Default Checking" if the app exposes that setting (path UNKNOWN). Record exact steps taken; they become part of the journey setup, not counted actions.
5. Reset between runs: delete transactions with description "Parity D795 weekly shop" via API, or restore DB volume snapshot. Keep accounts/budget/category.
6. Fixed transaction date: use a date inside the budget-limit month (e.g. 15th of current month) for all three runs (before app, after app, website).
