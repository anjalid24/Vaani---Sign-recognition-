# Vercel Frontend Deployment Guide

## Overview
This guide helps you deploy the VAANI frontend to Vercel while the backend runs on Render.

---

## Step 1: Update Frontend API URL

Before deploying, update the API endpoint in your JavaScript files to point to your Render backend.

### Location: `backend/templates/frontend/index.html`

Find this line (around line 600):
```javascript
const apiUrl = window.location.protocol === 'file:'
    ? 'http://127.0.0.1:5000/api/practice/start'
    : '/api/practice/start';
```

**Replace with:**
```javascript
const apiUrl = 'https://vaani-xxxxx.onrender.com/api/practice/start';
```
(Replace `vaani-xxxxx` with your actual Render URL)

---

## Step 2: Prepare Frontend Files

Copy your frontend files to the `public/` folder:

```bash
# Copy HTML
cp backend/templates/frontend/index.html public/

# Copy CSS
cp backend/templates/frontend/style.css public/

# Copy JavaScript files
mkdir -p public/js
cp backend/templates/frontend/js/* public/js/

# Copy Assets
mkdir -p public/assets
cp backend/templates/frontend/assets/* public/assets/
```

Or manually:
1. Create `public/` folder at root
2. Copy `backend/templates/frontend/index.html` → `public/index.html`
3. Copy `backend/templates/frontend/style.css` → `public/style.css`
4. Create `public/js/` and copy all JS files
5. Create `public/assets/` and copy all images

---

## Step 3: Deploy to Vercel

### Option A: Via Vercel CLI (Recommended)
```bash
npm install -g vercel
vercel login
vercel deploy
```

### Option B: Via GitHub (Easier)
1. Push your code to GitHub:
   ```bash
   git add .
   git commit -m "Add Vercel setup files"
   git push origin main
   ```

2. Go to [vercel.com](https://vercel.com)
3. Sign in with GitHub
4. Click "Add New" → "Project"
5. Select your `Vaani-Sign-recognition` repository
6. Click "Deploy"

---

## Step 4: Add Environment Variables (Optional)

In Vercel dashboard:
1. Go to your project → **Settings** → **Environment Variables**
2. Add (if needed):
   ```
   REACT_APP_API_URL = https://vaani-xxxxx.onrender.com
   ```

---

## Step 5: Update All API Calls

Make sure ALL JavaScript files that call APIs use the Render URL:

Files to check:
- `backend/templates/frontend/js/dictionary.js`
- `backend/templates/frontend/js/recognize.js`
- `backend/templates/frontend/js/events.js`
- `backend/templates/frontend/js/ngo.js`

Look for `.fetch(` calls and replace:
```javascript
// OLD (local)
fetch('/api/dictionary')

// NEW (Render backend)
fetch('https://vaani-xxxxx.onrender.com/api/dictionary')
```

---

## Your Deployment URLs

Once deployed:
- **Frontend (Vercel)**: `https://vaani-salt7n32a.vercel.app` (auto-generated)
- **Backend (Render)**: `https://vaani-xxxxx.onrender.com`

---

## Troubleshooting

### 404 errors on page load
- Check that `public/index.html` exists in Vercel
- Verify all asset paths are correct

### API calls failing
- Confirm Render deployment is complete
- Check CORS settings in Render backend (should already be enabled)
- Update API URLs to use full Render domain

### Assets not loading
- Make sure CSS, JS, and image files are in `public/` folder
- Verify file paths in HTML are relative (e.g., `./assets/image.jpg`)

