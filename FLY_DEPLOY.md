# Deploying Meal Planner to Fly.io

Fly.io runs your app on servers around the world with **no cold starts** - your app is always ready to respond instantly.

## What is Docker?

Docker is like a shipping container for software. It packages your app with everything it needs to run (Python, libraries, etc.) into a single "container" that runs the same way everywhere.

**Dockerfile** = Instructions for building the container
**Image** = The built container (like a snapshot)
**Container** = A running instance of an image

## Files We Created

| File | What It Does |
|------|--------------|
| `Dockerfile` | Instructions to build your app container |
| `fly.toml` | Fly.io configuration (region, resources, etc.) |
| `.dockerignore` | Files to exclude from the container |

---

## Step 1: Install Fly.io CLI

### On Mac (using Homebrew):
```bash
brew install flyctl
```

### Or using the install script:
```bash
curl -L https://fly.io/install.sh | sh
```

After installing, verify it works:
```bash
fly version
```

---

## Step 2: Create a Fly.io Account

```bash
fly auth signup
```

This opens your browser to create an account. You can sign up with GitHub or email.

Already have an account? Log in instead:
```bash
fly auth login
```

---

## Step 3: Launch Your App

Navigate to your project folder and run:

```bash
cd /Users/safe/Documents/meal-planner
fly launch
```

Fly.io will ask you some questions:

1. **Choose an app name**: Press Enter to accept the suggested name, or type your own
   - This becomes your URL: `your-app-name.fly.dev`

2. **Choose a region**: Select a region close to you
   - `sea` = Seattle (US West)
   - `lax` = Los Angeles
   - `ord` = Chicago
   - `iad` = Virginia (US East)

3. **Would you like to set up a PostgreSQL database?**: Type `N` (we're using SQLite)

4. **Would you like to set up an Upstash Redis database?**: Type `N`

5. **Would you like to deploy now?**: Type `N` (we need to set up storage first)

---

## Step 4: Create Persistent Storage

This creates a "volume" to store your SQLite database. Without this, your data would be lost on every deploy.

```bash
fly volumes create meal_planner_data --size 1 --region sea
```

- `meal_planner_data` = Name of the volume (matches fly.toml)
- `--size 1` = 1 GB of storage (plenty for meal data)
- `--region sea` = Same region as your app

---

## Step 5: Set Your Secret Key

Never put secrets in code! Set them securely:

```bash
fly secrets set SECRET_KEY=$(openssl rand -hex 32)
```

This generates a random 64-character secret key and stores it securely.

---

## Step 6: Deploy!

```bash
fly deploy
```

This will:
1. Build your Docker container (takes 2-3 minutes first time)
2. Push it to Fly.io
3. Start your app

Watch the output for any errors. When you see:
```
--> v1 deployed successfully
```

Your app is live!

---

## Step 7: Open Your App

```bash
fly open
```

This opens your app in the browser at `https://your-app-name.fly.dev`

---

## Useful Commands

### Check app status:
```bash
fly status
```

### View logs (helpful for debugging):
```bash
fly logs
```

### SSH into your running container:
```bash
fly ssh console
```

### Restart your app:
```bash
fly apps restart
```

### Check your database file:
```bash
fly ssh console -C "ls -la /data"
```

---

## Making Updates

When you change your code:

```bash
# Add and commit changes to git
git add .
git commit -m "Description of changes"

# Deploy to Fly.io
fly deploy
```

Each deploy takes about 1-2 minutes.

---

## Monitoring & Costs

### Free Tier Includes:
- 3 shared-cpu-1x VMs with 256MB RAM
- 3GB persistent storage total
- 160GB outbound bandwidth

Your meal planner easily fits in the free tier!

### Check your usage:
```bash
fly dashboard
```

---

## Troubleshooting

### "Error: could not find a running VM"
Your app might have stopped. Start it:
```bash
fly apps restart
```

### "Health check failed"
Check the logs for errors:
```bash
fly logs
```

### Database is empty after deploy
Make sure you created the volume (Step 4) and it's mounted correctly:
```bash
fly volumes list
```

### App is slow to start
First deploy takes longer because Docker builds the image. Subsequent deploys are faster.

---

## Comparison: Fly.io vs Render

| Feature | Fly.io | Render (Free) |
|---------|--------|---------------|
| Cold starts | None (always running) | 30-60 seconds after idle |
| Data persistence | Yes (with volumes) | No (resets on deploy) |
| Deploy time | ~1-2 minutes | ~3-5 minutes |
| Free tier | More generous | Limited |
| Complexity | Slightly more setup | Easier |

---

## Need Help?

- Fly.io docs: https://fly.io/docs
- Fly.io community: https://community.fly.io
- Status page: https://status.fly.io

Enjoy your always-on meal planner! 🍽️
