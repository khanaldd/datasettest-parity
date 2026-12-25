# Seed wger-1197
Made-up test account only (harness common USER/PASS defaults), registered via
POST /api/v2/register/, token via POST /api/v2/token (in memory only).
Seed deletes any existing Parity1197 nutrition plans (reset per arm) and runs
one-time `docker compose exec -T web ./manage.py setup-powersync-storage`
+ powersync restart (idempotent; required for app 2.0 sync).
No plan is seeded: creation is part of the agent journey. Check reads
GET /api/v2/nutritionplan/ goal_* fields.
