# Deployment Guide — Stock Analysis App

> Backend → Render (free) | Frontend → Vercel (free)

---

## Step 1 — Place config files in your project

Copy the three files into your project root (same level as `backend/` and `frontend/`):

```
your-project/
├── backend/
├── frontend/
├── render.yaml        ← copy here
├── vercel.json        ← copy here
└── .gitignore         ← copy here (or merge with your existing one)
```

---

## Step 2 — Update your frontend API base URL

In production, Vercel proxies `/api` to Render via `vercel.json`, so your frontend
fetch calls using `/api/...` will work automatically.

But **double-check** your frontend's Vite config. In `frontend/vite.config.ts`:
- The `proxy` block (pointing to localhost:8000) is for **dev only** — keep it as is.
- In production, Vercel's `vercel.json` rewrites handle it — no code change needed.

---

## Step 3 — Push to GitHub

```bash
# In your project root:
git init
git add .
git commit -m "Initial commit"

# Create a new repo at https://github.com/new (name it e.g. stock-analysis-app)
# Then:
git remote add origin https://github.com/YOUR_USERNAME/stock-analysis-app.git
git branch -M main
git push -u origin main
```

---

## Step 4 — Deploy Backend on Render

1. Go to https://render.com and sign up (free, use GitHub login)
2. Click **New → Web Service**
3. Click **Connect a repository** → select your GitHub repo
4. Render will auto-detect `render.yaml` and pre-fill settings
5. Click **Create Web Service**
6. Wait ~3 minutes for the first build to finish
7. Your backend URL will be something like:
   `https://stock-analysis-api.onrender.com`
   Test it: `https://stock-analysis-api.onrender.com/api/health`

**Set secret env vars in Render Dashboard:**
- Go to your service → **Environment**
- Add `CORS_ORIGINS` = `https://your-app.vercel.app` (you'll get this URL in Step 5)
- Add `FINNHUB_API_KEY` if you have one

---

## Step 5 — Deploy Frontend on Vercel

1. Go to https://vercel.com and sign up (free, use GitHub login)
2. Click **Add New → Project**
3. Import your GitHub repo
4. Set **Root Directory** to `frontend`
5. Vercel auto-detects Vite — confirm these settings:
   - Framework: **Vite**
   - Build Command: `npm run build`
   - Output Directory: `dist`
6. Click **Deploy**
7. Your frontend URL will be something like:
   `https://stock-analysis-app.vercel.app`

---

## Step 6 — Update CORS on Render

Now that you have your Vercel URL:

1. Go to Render Dashboard → your service → **Environment**
2. Set `CORS_ORIGINS` = `https://stock-analysis-app.vercel.app`
3. Click **Save Changes** — Render will redeploy automatically

Also update `vercel.json` in your repo: replace the placeholder Render URL with your real one:
```json
"destination": "https://YOUR-REAL-SERVICE.onrender.com/api/:path*"
```
Then `git push` — Vercel will auto-redeploy.

---

## Step 7 — Verify everything works

| Check | URL |
|-------|-----|
| Backend health | `https://your-service.onrender.com/api/health` |
| Search endpoint | `https://your-service.onrender.com/api/search?q=AAPL` |
| Full frontend | `https://your-app.vercel.app` |

---

## Free Tier Limits (good to know)

| Platform | Limit |
|----------|-------|
| Render | Spins down after 15 min inactivity; first request ~30s cold start |
| Vercel | 100GB bandwidth/month, unlimited deploys |

**Tip:** To avoid Render cold starts, set up a free uptime monitor at
https://uptimerobot.com to ping `/api/health` every 14 minutes.

---

## Future upgrades

- Add a custom domain (free on both Render and Vercel)
- Enable Render's persistent disk if you want to cache SEC data locally
- Upgrade to Render Starter ($7/mo) to eliminate cold starts
