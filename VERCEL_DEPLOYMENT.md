# Static companion deployment

Run `npm run build` with Node.js 22+. Publish only `dist/` with the supplied `vercel.json`. The build uses an explicit six-file allowlist, not the whole `public/` folder.

The static companion has no API, accounts, SMTP, database, recognition server or camera access. Never upload the training data, databases, `.env` or Python environment as part of this demo.

For full mode differences and local backend setup, see [README.md](README.md).
