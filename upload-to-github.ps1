Write-Host "=== GitHub Auto Upload Script ==="

# Check Git
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Git is not installed."
    exit 1
}

# Initialize repo if needed
if (-not (Test-Path ".git")) {
    Write-Host "Initializing Git repo..."
    git init
} else {
    Write-Host "Git repo already exists."
}

# Remote repo setup
try {
    $currentRemote = git remote get-url origin 2>$null
} catch {}

if ($currentRemote) {
    Write-Host "Current remote: $currentRemote"
    $choice = Read-Host "Keep this remote? (Y/n)"
    if ($choice -match "^[Nn]$") {
        $newRemote = Read-Host "Enter new GitHub repo URL"
        git remote set-url origin $newRemote
    }
} else {
    $newRemote = Read-Host "Enter GitHub repo URL"
    git remote add origin $newRemote
}

# Branch
$currentBranch = (git branch --show-current 2>$null)
if (-not $currentBranch) { $currentBranch = "main" }

$branch = Read-Host "Branch to push to [$currentBranch]"
if (-not $branch) { $branch = $currentBranch }

# Add files
git add .

# Commit
$commitMsg = Read-Host "Commit message [Auto commit]"
if (-not $commitMsg) { $commitMsg = "Auto commit" }

git commit -m "$commitMsg" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "No new changes to commit."
}

# Push
git branch -M $branch
git push -u origin $branch

Write-Host "🎉 Upload completed successfully!"
