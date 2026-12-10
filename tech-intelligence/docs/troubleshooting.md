# Troubleshooting

| Symptom | Cause | What to do |
| - | - | - |
| `error: set FIRMABLE_API_KEY ...` | `--live` without a key in the environment | `export FIRMABLE_API_KEY=fbl_dev_...` |
| `error: --live needs --max-credits` | Live runs need a credit limit | Add `--max-credits 10` or a limit that suits the plan |
| Exit code 2 | Bad arguments, input or configuration, found before any request is sent. Examples are empty required columns, repeated `row_id`s, repeated column names or invalid JSON in the input file, and a `--max-credits` or `--timeout` value that is not a finite number | Fix what the message lists; every row problem is reported at once |
| Exit code 3 | The run stopped early because of a bad key (`unauthorized`), no credits (`insufficient_credits`), the credit limit (`budget_exceeded`) or a blocked redirect (`redirect_blocked`). Partial results are still written | Read the message in the report under "The run stopped early", fix that cause and run again |
| `Unknown configuration key(s)` | A typo in the configuration | Compare with `config.example.json` |
| `Decision tool '...' is not in the current tool list` | The tool was renamed or switched off | Run `curl/requests.sh` or `GET /decisions` to see current tools |
| `budget_exceeded` (the run stops with `Stopped before calling ...`) | The next request would pass `--max-credits`, so it was not sent and nothing was charged. The run stops with exit code 3 | Raise the limit, or reduce rows or checks; results so far are written |
| `HTTP 401` (`unauthorized`) | Invalid or revoked key | Create a new key in the developer portal |
| `HTTP 402` (`insufficient_credits`) | Not enough credits | Buy credits in the developer portal, or wait for monthly free credits |
| `HTTP 403` (`forbidden`) | The key cannot use this endpoint | Check the key in the developer portal, or create a new one |
| `HTTP 429` (`rate_limited`) | Over 15 requests a second | Wait for the `retry-after` seconds and run again; the client paces requests, so this is rare |
| `HTTP 400` (`bad_request`) | The API refused the request. A 400 response means nothing was charged | Check the input values and configuration for that row; sending the same request again gives the same answer |
| `HTTP 404` (`not_found`) | The API has nothing at that path or for that identifier. A 404 response means nothing was charged | Check the identifier in the input row |
| `HTTP 500` to `599` (`server_error`) | The API failed while handling the request. On a billable endpoint the charge may be uncertain, because the docs do not say whether work was done | Check **Usage** in the developer portal and see the "Requests with an uncertain charge" row below; run again later |
| Any other HTTP status (`unexpected_status`) | The client does not map this status to a known meaning. On a billable endpoint the charge may be uncertain | Check **Usage** in the developer portal and see the "Requests with an uncertain charge" row below; the message and `code` in the report show what the API said |
| `timeout` | No response arrived within `--timeout` seconds. On a billable endpoint the charge may be uncertain | Check **Usage** in the developer portal and see the "Requests with an uncertain charge" row below; raise `--timeout` if the API is slow |
| `transport_error` | The client could not reach the API, for example a network or DNS failure. The client does not treat the charge as uncertain | Check the network connection, then run again |
| `redirect_blocked` | The API answered with a redirect. Redirects are not followed, so the key is never sent to another host (see [SECURITY.md](../../SECURITY.md)). The run stops with exit code 3. On a billable endpoint the charge may be uncertain | Nothing was sent to the redirect target. Check **Usage** in the developer portal and see the "Requests with an uncertain charge" row below; report the response if it persists |
| `invalid_response` | The API returned a success status with a body that is not the expected JSON. On a billable endpoint the charge may be uncertain | Check **Usage** in the developer portal and see the "Requests with an uncertain charge" row below; report the response if it persists |
| "Requests with an uncertain charge" above 0 | A `timeout`, a 5xx response, `unexpected_status`, `invalid_response` or `redirect_blocked` on a paid call | Check **Usage** in the developer portal before re-running |
| `command not found: firmable-...` | Python package not installed, or the virtual environment is not active | `source .venv/bin/activate` and `pip install -r requirements-dev.txt` |
| `Cannot find module .../dist/src/cli.js` | TypeScript not built | `npm ci && npm run build` from the `tech-intelligence` folder |
