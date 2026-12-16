# Profile refresh worker

GitHub's `schedule` trigger is best-effort and can run hours late or drop a run.
This Worker calls the repository's `repository_dispatch` endpoint every 30 minutes
(at :17 and :47),
which starts `.github/workflows/update-stats.yml` immediately.

## Setup

1. Create a fine-grained personal access token limited to `meetreloot/meetreloot`
   with **Contents: read and write** (metadata read is included automatically).
2. If you have not deployed yet, create the Worker and store the token:

   ```bash
   cd scripts/refresh-worker
   npx wrangler deploy
   npx wrangler secret put GITHUB_TOKEN
   ```

3. The cron in `wrangler.toml` runs the refresh every 30 minutes. To check it
   manually, open the Worker URL; the `fetch` handler triggers the same dispatch.

The workflow must be on the default branch for `repository_dispatch` to start it.
The GitHub Actions schedule stays enabled as a fallback.
