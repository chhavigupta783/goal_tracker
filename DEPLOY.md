# 🚀 Goal & Life Tracker — Deployment Guide

## Project Structure
```
goal_tracker/
├── app.py            ← Full Streamlit application
├── requirements.txt  ← Python dependencies
└── DEPLOY.md         ← This file
```

---

## Step 1 — Get Your MongoDB Atlas URI

1. Go to [https://cloud.mongodb.com](https://cloud.mongodb.com) and sign in (free tier is enough).
2. Create a **Cluster** (free M0 tier works fine).
3. Click **Connect → Drivers → Python** and copy your connection string. It looks like:
   ```
   mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/
   ```
4. Replace `<username>` and `<password>` with your Atlas credentials.
5. Make sure your IP (`0.0.0.0/0` = allow all) is whitelisted under **Network Access**.

---

## Step 2 — Local Testing

```bash
# Install dependencies
pip install -r requirements.txt

# Set your MONGO_URI (Windows PowerShell)
$env:MONGO_URI = "mongodb+srv://user:pass@cluster.mongodb.net/"

# Run the app
streamlit run app.py
```

The app will open at **http://localhost:8501**  
Passphrase: **51027**

---

## Step 3 — Deploy to Render (Free Tier)

### 3a. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit — Goal & Life Tracker"
git remote add origin https://github.com/YOUR_USERNAME/goal-tracker.git
git push -u origin main
```

### 3b. Create a Render Web Service
1. Go to [https://render.com](https://render.com) → **New → Web Service**.
2. Connect your GitHub repo.
3. Set the following:

| Field             | Value                                                        |
|-------------------|--------------------------------------------------------------|
| **Runtime**       | Python 3                                                     |
| **Build Command** | `pip install -r requirements.txt`                            |
| **Start Command** | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0` |

### 3c. Add Environment Variable on Render
Under your service → **Environment** tab → **Add Environment Variable**:

| Key         | Value                                           |
|-------------|-------------------------------------------------|
| `MONGO_URI` | `mongodb+srv://user:pass@cluster.mongodb.net/`  |

Click **Save Changes** — Render will auto-redeploy.

---

## Step 4 — Streamlit Cloud (Alternative)

If you prefer **Streamlit Community Cloud** ([https://streamlit.io/cloud](https://streamlit.io/cloud)):

1. Push repo to GitHub.
2. Click **New app** → select your repo → `app.py`.
3. Under **Advanced settings → Secrets**, add:
   ```toml
   MONGO_URI = "mongodb+srv://user:pass@cluster.mongodb.net/"
   ```
4. Click **Deploy**.

---

## Notes

- **Data Persistence:** All data lives in MongoDB Atlas — survives Render restarts and spin-downs.
- **Password:** The app unlock passphrase is `51027` (hardcoded in `app.py`).
- **Backups:** Use the **Export JSON Backup** button on the Home page anytime to download a local copy.
- **Import:** Use the **Import JSON Backup** uploader on Home page to restore from a `.json` backup file.

