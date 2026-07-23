# Quick publish script for GitHub
# Run this after creating your GitHub repository

param(
    [Parameter(Mandatory=$true)]
    [string]$GitHubUsername,
    
    [Parameter(Mandatory=$false)]
    [string]$RepoName = "fm-indoor-positioning"
)

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "         Publishing to GitHub" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check if git is initialized
if (-not (Test-Path ".git")) {
    Write-Host "[ERROR] Git repository not initialized!" -ForegroundColor Red
    Write-Host "Run: git init" -ForegroundColor Yellow
    exit 1
}

Write-Host "[OK] Git repository found" -ForegroundColor Green

# Stage all files
Write-Host "`nStaging files..." -ForegroundColor Yellow
git add .

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to stage files" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Files staged" -ForegroundColor Green

# Commit
Write-Host "`nCreating commit..." -ForegroundColor Yellow
git commit -m "Initial commit: FM indoor positioning system

- Complete Python implementation  
- CLI and web interfaces
- Visualization tools
- Comprehensive documentation
- Demo data included"

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to commit" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Commit created" -ForegroundColor Green

# Add remote
$remoteUrl = "https://github.com/$GitHubUsername/$RepoName.git"
Write-Host "`nAdding remote: $remoteUrl" -ForegroundColor Yellow

git remote add origin $remoteUrl 2>$null

if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARN] Remote already exists, updating..." -ForegroundColor Yellow
    git remote set-url origin $remoteUrl
}

Write-Host "[OK] Remote configured" -ForegroundColor Green

# Rename to main
Write-Host "`nSetting up main branch..." -ForegroundColor Yellow
git branch -M main

Write-Host "[OK] Branch configured" -ForegroundColor Green

# Push
Write-Host "`nPushing to GitHub..." -ForegroundColor Yellow
Write-Host "[INFO] You may need to enter your GitHub credentials:" -ForegroundColor Yellow
Write-Host "  Username: Your GitHub username" -ForegroundColor Cyan
Write-Host "  Password: Your Personal Access Token (not your password!)" -ForegroundColor Cyan
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[ERROR] Push failed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "1. Repository doesn't exist on GitHub" -ForegroundColor White
    Write-Host "   -> Create it at: https://github.com/new" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "2. Wrong credentials" -ForegroundColor White
    Write-Host "   -> Use Personal Access Token, not password" -ForegroundColor Cyan
    Write-Host "   -> Create at: https://github.com/settings/tokens" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "3. Remote already has commits" -ForegroundColor White
    Write-Host "   -> Try: git pull origin main --allow-unrelated-histories" -ForegroundColor Cyan
    Write-Host "   -> Then: git push -u origin main" -ForegroundColor Cyan
    exit 1
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "              SUCCESS!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Your repository is live at:" -ForegroundColor White
Write-Host "  https://github.com/$GitHubUsername/$RepoName" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Visit your repository and verify everything looks good" -ForegroundColor White
Write-Host "  2. Add repository description and topics" -ForegroundColor White
Write-Host "  3. Star your own repository" -ForegroundColor White
Write-Host "  4. Share it with the world!" -ForegroundColor White
Write-Host ""
Write-Host "================================================" -ForegroundColor Green
