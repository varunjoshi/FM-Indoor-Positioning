# Publishing to GitHub - Complete Guide

Follow these steps to publish your FM Indoor Positioning System to GitHub.

## Prerequisites

- GitHub account ([Sign up here](https://github.com/join))
- Git installed ([Download here](https://git-scm.com/downloads))

## Step 1: Initialize Git Repository

Open PowerShell in your project directory and run:

```powershell
# Initialize git repository
git init

# Check what files will be committed
git status
```

## Step 2: Configure Git (First Time Only)

```powershell
# Set your name and email
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Check configuration
git config --list
```

## Step 3: Create Repository on GitHub

1. Go to [GitHub](https://github.com)
2. Click the **+** icon → **New repository**
3. Fill in:
   - **Repository name**: `fm-indoor-positioning` (or your choice)
   - **Description**: "GPS-free indoor positioning using FM radio signals"
   - **Visibility**: Public (recommended) or Private
   - **DO NOT** initialize with README (we already have one)
4. Click **Create repository**

## Step 4: Prepare Files for Commit

```powershell
# Add all files to staging
git add .

# Check what's staged
git status

# If you see files you don't want to commit, they should be in .gitignore
```

## Step 5: Make Initial Commit

```powershell
# Commit all files
git commit -m "Initial commit: FM indoor positioning system

- Complete Python implementation
- CLI and web interfaces
- Visualization tools
- Comprehensive documentation
- Demo data included"
```

## Step 6: Connect to GitHub

Replace `YOUR-USERNAME` with your actual GitHub username:

```powershell
# Add remote repository
git remote add origin https://github.com/YOUR-USERNAME/fm-indoor-positioning.git

# Verify remote
git remote -v
```

## Step 7: Push to GitHub

```powershell
# Push to main branch
git branch -M main
git push -u origin main
```

If prompted for credentials:
- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (not your GitHub password)

### Creating a Personal Access Token

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click **Generate new token (classic)**
3. Give it a name: "FM Positioning Project"
4. Select scopes: **repo** (full control of private repositories)
5. Click **Generate token**
6. **Copy the token** (you won't see it again!)
7. Use this token as your password when pushing

## Step 8: Verify Upload

1. Go to `https://github.com/YOUR-USERNAME/fm-indoor-positioning`
2. You should see all your files!
3. Check that README.md displays correctly

## Step 9: Add Repository Description and Topics

On your GitHub repository page:

1. Click **About** (gear icon)
2. Add description: "GPS-free indoor positioning using FM radio signals"
3. Add topics (tags):
   - `indoor-positioning`
   - `fm-radio`
   - `rtl-sdr`
   - `python`
   - `gps-alternative`
   - `fingerprinting`
   - `location`
4. Save

## Step 10: Enable GitHub Pages (Optional)

To create a project website:

1. Go to repository → Settings → Pages
2. Source: Deploy from a branch → main → /docs (if you add docs)
3. Save

## Future Updates

When you make changes:

```powershell
# Check what changed
git status

# Add changes
git add .

# Commit with message
git commit -m "Description of changes"

# Push to GitHub
git push
```

## Common Git Commands

```powershell
# See commit history
git log --oneline

# Create a new branch
git checkout -b feature-name

# Switch branches
git checkout main

# See differences
git diff

# Undo changes (careful!)
git reset --hard HEAD
```

## Troubleshooting

### "Permission denied (publickey)"
Use HTTPS instead of SSH, or set up SSH keys.

### "Large files" warning
Some files might be too large. Add them to .gitignore:
```bash
echo "large-file.ext" >> .gitignore
git rm --cached large-file.ext
```

### "Merge conflicts"
```powershell
git pull origin main
# Fix conflicts in files
git add .
git commit -m "Resolved merge conflicts"
git push
```

### Files not ignored properly
```powershell
# Remove from git but keep locally
git rm --cached filename
git commit -m "Remove cached file"
```

## Making Your Repository Professional

### 1. Add Shields/Badges (Already in README)
- License badge
- Python version badge
- Build status (if you add CI/CD)

### 2. Create Releases
1. Go to Releases → Create a new release
2. Tag: v1.0.0
3. Title: "Initial Release - FM Indoor Positioning v1.0"
4. Describe features
5. Publish

### 3. Add GitHub Actions (CI/CD)
Create `.github/workflows/python-app.yml`:
```yaml
name: Python Application

on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.8
    - name: Install dependencies
      run: pip install -r requirements.txt
    - name: Run tests
      run: python diagnostic.py
```

### 4. Add Project Board
GitHub → Projects → Create project board for tracking features/bugs

### 5. Enable Discussions
Settings → Features → Discussions (for community questions)

## Sharing Your Project

### Get the word out:
1. **Reddit**: r/python, r/RTLSDR, r/programming
2. **Hacker News**: news.ycombinator.com
3. **Twitter**: Tweet with #Python #RTLSDR #IndoorPositioning
4. **Dev.to**: Write an article about it
5. **LinkedIn**: Share your project

### Write a Blog Post
Topics to cover:
- Why you built it
- How it works
- Challenges you faced
- Results and accuracy
- Future plans

## Maintaining Your Repository

### Good Practices:
- Respond to issues promptly
- Review pull requests
- Keep documentation updated
- Release updates regularly
- Tag versions properly
- Write clear commit messages

### Commit Message Format:
```
Type: Brief description

Detailed explanation of changes.

- Bullet points for specific changes
- Reference issues: Fixes #123
```

Types: feat, fix, docs, style, refactor, test, chore

## Security

### Don't Commit:
- API keys
- Passwords
- Personal data
- Large binary files
- Temporary files

Already protected by .gitignore:
- `venv/`
- `*.pyc`
- `radio_map.json` (contains your data)
- `*.log`
- `*.png` (generated files)

## Next Steps

1. ✅ Push to GitHub
2. ⭐ Ask friends to star your repository
3. 📝 Write detailed documentation
4. 🎥 Create a demo video
5. 📢 Share on social media
6. 🤝 Welcome contributors
7. 🚀 Add new features

## Your Repository URL

After setup, your project will be at:
```
https://github.com/YOUR-USERNAME/fm-indoor-positioning
```

Share this URL to let others discover your project!

---

**Need Help?**
- GitHub Docs: https://docs.github.com
- Git Documentation: https://git-scm.com/doc
- GitHub Community: https://github.community

**Congratulations on publishing your project! 🎉**
