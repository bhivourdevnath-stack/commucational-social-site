# Frontend + Worker + D1 migration baseline

The existing Flask application remains in `app/`. The new React/Vite frontend is in `frontend/`, the Cloudflare Worker API is in `worker/`, and D1 schema migrations are in the root `migrations/` directory.

## Local development

### Worker and D1

1. Install Node.js, then run `cd worker && npm install`.
2. Create a Cloudflare account and run `npx wrangler login` from `worker/`.
3. Create the production database with `npx wrangler d1 create microblog-prod`; copy its database ID into `worker/wrangler.jsonc`.
4. Create a separate development database and update a local Wrangler environment/config before applying migrations. Avoid pointing local development at production.
5. Apply the initial schema locally with `npx wrangler d1 migrations apply microblog-prod --local`.
6. Copy `.dev.vars.example` to `.dev.vars`, then set `JWT_SECRET` to a long random value. Keep the local `CORS_ORIGIN` as `http://localhost:5173`. Do not commit `.dev.vars`.
7. Start the API with `npm run dev`.

Before production, add the secret with `npx wrangler secret put JWT_SECRET` and replace the example `CORS_ORIGIN` in `worker/wrangler.jsonc` with the exact deployed frontend origin.

## Frontend

1. In another terminal, run `cd frontend && npm install`.
2. Copy `.env.example` to `.env.local` and set `VITE_API_BASE_URL` to the local Worker URL (usually `http://localhost:8787`).
3. Run `npm run dev` and open the Vite URL (usually `http://localhost:5173`).

The first UI/API milestone includes register, login, current-user lookup, profile bio update endpoint, feed listing, post creation, user listing, and follow/unfollow endpoints. The interface currently exposes authentication, posting, and the signed-in feed.

## Deploy

1. Create a D1 database, replace the placeholder `database_id` in `worker/wrangler.jsonc` with the generated ID, and apply the migration remotely: `npx wrangler d1 migrations apply microblog-prod --remote`.
2. Set the Worker's `JWT_SECRET` secret and production `CORS_ORIGIN`, then run `npm run deploy` from `worker/`.
3. Import the repository into Vercel with the project root set to `frontend/`. Set `VITE_API_BASE_URL` to the deployed Worker API URL and deploy.
4. Set the Worker `CORS_ORIGIN` to the exact Vercel production origin. Add preview origins separately if you want preview deployments to call the API.

## Important migration notes

- This is a new database schema; it does not copy the data from `app.db`.
- Existing Werkzeug password hashes are not automatically compatible with the Worker password verifier. Plan a password reset or a deliberate hash migration before moving existing accounts.
- Login currently issues a one-hour bearer token; the starter frontend stores it in local storage. For a public production launch, prefer an HttpOnly secure cookie or another reviewed session/token storage approach.
- Search, direct messages, notification polling, password reset email, translation, exports, Redis/RQ tasks, and Elasticsearch are not migrated in this first milestone.
- Vercel and Cloudflare should use separate project settings/secrets. Never place Cloudflare credentials or signing secrets in `VITE_*` variables.
