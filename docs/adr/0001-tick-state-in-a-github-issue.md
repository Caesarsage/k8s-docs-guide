# Keep tick state in a GitHub issue, not a database

Each release's progress lives in a public Tracking issue in this repo, ticked only by that cycle's
Lead (a temporary collaborator). The Plan page mirrors it read-only through the public GitHub API.
We chose this over a hosted database (Supabase, Cloudflare D1, PocketBase) and over committing
`[x]` to the repo because it needs no service to run or pay for, reuses GitHub sign-in and
permissions, keeps a public history of every tick, and costs no commit per tick.

## Considered Options

- **Hosted database (Supabase and similar):** ticks on the page itself, but adds an account,
  auth rules and a service that outlives each Lead.
- **`[x]` committed to the repo (v1.38 practice):** one commit and push per tick, which kept
  stalling during release week.
- **Browser storage:** nobody sees anyone else's progress.

## Consequences

- Shadows can't tick; they report in Slack and the Lead ticks.
- The generator owns the issue body and keeps ticks by hidden task ids; notes go in comments.
- Moving to a database later means migrating every past release's issue state.
