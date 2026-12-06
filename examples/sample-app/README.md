# sample-app

A tiny invoice API used to exercise the throughline skills. No dependencies: Node 22.18+ runs the TypeScript directly.

```
npm test      # node --test
npm start     # http://localhost:3000, send the caller as an x-user header (dina or raka)
```

Endpoints: `GET /health`, `GET /workspaces/:id/invoices`, `GET /invoices/:id`.

This app intentionally ships with one bug that no test catches, used to try `throughline-bugfix` from a user's report. Leave it unfixed on `main`. After an experiment, run `./reset.sh` to restore the folder.
