# Deploying Meal Planner to Render

This guide walks you through deploying your app to the internet, step by step.

## What You'll Need

- A GitHub account (free)
- A Render account (free)
- About 15 minutes

---

## Part 1: Push Your Code to GitHub

### Step 1: Create a GitHub Account (if you don't have one)

1. Go to https://github.com
2. Click **Sign up**
3. Follow the prompts to create your account
4. Verify your email address

### Step 2: Install Git (if you don't have it)

Open Terminal and type:
```bash
git --version
```

If you see a version number, you're good! If not:
- **Mac**: It will prompt you to install Xcode Command Line Tools. Click **Install**.
- Or download from https://git-scm.com/downloads

### Step 3: Configure Git with Your Name and Email

Run these commands in Terminal (replace with your info):
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### Step 4: Create a New Repository on GitHub

1. Go to https://github.com
2. Click the **+** button in the top right → **New repository**
3. Fill in:
   - **Repository name**: `meal-planner`
   - **Description**: "A family meal planning app"
   - **Visibility**: Public (or Private if you prefer)
4. **DO NOT** check "Add a README file" (we already have one)
5. Click **Create repository**
6. You'll see a page with setup instructions - keep this page open!

### Step 5: Push Your Code to GitHub

Open Terminal and run these commands one at a time:

```bash
# Navigate to your project folder
cd /Users/safe/Documents/meal-planner

# Initialize git repository
git init

# Add all files
git add .

# Create your first commit
git commit -m "Initial commit: Meal Planner app"

# Connect to GitHub (replace YOUR-USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR-USERNAME/meal-planner.git

# Push your code
git branch -M main
git push -u origin main
```

If prompted for a password, you'll need to use a Personal Access Token instead:
1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click **Generate new token (classic)**
3. Give it a name like "meal-planner"
4. Check the **repo** scope
5. Click **Generate token**
6. Copy the token and use it as your password

**Success!** Your code is now on GitHub. Refresh the repository page to see your files.

---

## Part 2: Deploy to Render

### Step 1: Create a Render Account

1. Go to https://render.com
2. Click **Get Started for Free**
3. Sign up with your GitHub account (easiest option!)
4. Authorize Render to access your GitHub

### Step 2: Create a New Web Service

1. From your Render dashboard, click **New +** → **Web Service**
2. Connect your GitHub repository:
   - If you signed up with GitHub, you'll see your repositories
   - Find and click **meal-planner**
   - Click **Connect**

### Step 3: Configure Your Service

Fill in these settings:

| Setting | Value |
|---------|-------|
| **Name** | `meal-planner` (or any name you like) |
| **Region** | Choose the closest to you |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |
| **Instance Type** | `Free` |

### Step 4: Add Environment Variables

Scroll down to **Environment Variables** and click **Add Environment Variable**:

| Key | Value |
|-----|-------|
| `SECRET_KEY` | Click "Generate" to create a random value |
| `FLASK_DEBUG` | `false` |
| `PYTHON_VERSION` | `3.11.0` |

### Step 5: Deploy!

1. Click **Create Web Service**
2. Wait for the build (takes 2-5 minutes)
3. Watch the logs - you'll see it installing packages and starting up
4. When you see "Your service is live", you're done!

### Step 6: Visit Your App

Click the URL at the top of the page (something like `https://meal-planner-xxxx.onrender.com`)

🎉 **Congratulations! Your app is live on the internet!**

---

## Important Notes

### About the Database

Your app uses SQLite, which stores data in a file. On Render's free tier:
- **Data resets when you redeploy** (this is normal for free tier)
- Each time you push new code, the database starts fresh
- Use the "Add Sample Meals" button to quickly populate test data

For a production app with persistent data, you'd upgrade to:
- Render's paid tier with a disk, OR
- A PostgreSQL database (Render offers free PostgreSQL too)

### Making Updates

When you want to update your app:

```bash
cd /Users/safe/Documents/meal-planner

# Add your changes
git add .

# Commit with a description
git commit -m "Description of what you changed"

# Push to GitHub (Render auto-deploys!)
git push
```

Render automatically redeploys when you push to GitHub.

### Sharing Your App

Share your Render URL with family! They can:
- Access it from any device
- Use it on their phones
- No installation needed

---

## Troubleshooting

### "Build failed"
- Check the build logs in Render for error messages
- Make sure `requirements.txt` exists and is spelled correctly

### "Application error" when visiting the site
- Check the logs in Render dashboard
- Make sure `gunicorn` is in your requirements.txt

### Can't push to GitHub
- Make sure you're using a Personal Access Token, not your password
- Check that you replaced YOUR-USERNAME with your actual username

### App is slow to load
- Free tier apps "sleep" after 15 minutes of inactivity
- First visit after sleep takes 30-60 seconds to "wake up"
- Subsequent visits are fast

---

## Next Steps (Optional)

Once you're comfortable, you could:

1. **Add a custom domain**: In Render settings, you can connect your own domain name

2. **Add persistent storage**: Upgrade to keep data between deploys

3. **Set up PostgreSQL**: For production-grade database storage

4. **Add user accounts**: So each family member has their own login

Enjoy your meal planner! 🍽️
