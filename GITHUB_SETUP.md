# GitHub Setup Guide

This guide will help you push the Data Pipeline Automation project to GitHub.

## Prerequisites

- Git installed on your system
- GitHub account created
- SSH key configured (optional but recommended)

## Step-by-Step Instructions

### 1. Create a New GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click the "+" icon in the top right corner
3. Select "New repository"
4. Fill in the details:
   - **Repository name**: `Data-Pipeline-Automation`
   - **Description**: "A robust Python data processing pipeline for cleaning, merging, and transforming datasets"
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click "Create repository"

### 2. Initialize Local Git Repository

Open a terminal in the project directory and run:

```bash
# Navigate to project directory
cd "c:\Users\kesarivishnu\source\Sai\Data-Pipeline-Automation"

# Initialize Git repository (if not already initialized)
git init

# Check current status
git status
```

### 3. Configure Git (if not already configured)

```bash
# Set your name and email
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Verify configuration
git config --global --list
```

### 4. Add Files to Git

```bash
# Add all files to staging area
git add .

# Verify files are staged
git status

# Commit the files
git commit -m "Initial commit: Complete data pipeline automation project with documentation, examples, and tests"
```

### 5. Connect to GitHub Repository

Replace `yourusername` with your actual GitHub username:

```bash
# Add remote repository (HTTPS)
git remote add origin https://github.com/yourusername/Data-Pipeline-Automation.git

# OR using SSH (if you have SSH keys configured)
git remote add origin git@github.com:yourusername/Data-Pipeline-Automation.git

# Verify remote was added
git remote -v
```

### 6. Push to GitHub

```bash
# Push to main branch
git push -u origin main

# If your default branch is 'master', use:
git push -u origin master
```

**Note**: If you get an error about the branch name, create the main branch first:

```bash
# Rename current branch to main
git branch -M main

# Then push
git push -u origin main
```

### 7. Verify Upload

1. Go to your GitHub repository: `https://github.com/yourusername/Data-Pipeline-Automation`
2. Verify all files are present
3. Check that README is displayed properly

## Common Git Commands

### Daily Workflow

```bash
# Check status
git status

# Add specific files
git add filename.py

# Add all changes
git add .

# Commit changes
git commit -m "Descriptive message about changes"

# Push to GitHub
git push

# Pull latest changes
git pull
```

### Branching

```bash
# Create new branch
git checkout -b feature-name

# Switch branches
git checkout main

# List branches
git branch

# Merge branch into main
git checkout main
git merge feature-name

# Delete branch
git branch -d feature-name
```

### Viewing History

```bash
# View commit history
git log

# View compact history
git log --oneline

# View changes
git diff
```

## Setting Up GitHub Actions (CI/CD)

The project includes GitHub Actions workflows in `.github/workflows/`. These will automatically:

1. **CI Pipeline** (`ci.yml`):
   - Run tests on multiple Python versions
   - Check code formatting
   - Generate coverage reports
   - Run linters

2. **Release Pipeline** (`release.yml`):
   - Create GitHub releases
   - Build distribution packages
   - Publish to PyPI (optional)

### Enable GitHub Actions

1. Go to your repository on GitHub
2. Click on "Actions" tab
3. GitHub Actions should be enabled by default
4. Workflows will run automatically on push/PR

### Create a Release

To create a release:

```bash
# Create and push a tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
```

This will trigger the release workflow.

## Customizing for Your GitHub Username

After pushing, update the following files with your actual GitHub username:

### 1. setup.py
```python
url="https://github.com/yourusername/Data-Pipeline-Automation",
```

### 2. pyproject.toml
```toml
Homepage = "https://github.com/yourusername/Data-Pipeline-Automation"
```

### 3. README.md
Update badge URLs:
```markdown
[![GitHub Issues](https://img.shields.io/github/issues/yourusername/Data-Pipeline-Automation)]
```

Then commit and push the changes:
```bash
git add .
git commit -m "Update repository URLs with actual GitHub username"
git push
```

## Protecting Your Data

The `.gitignore` file is configured to exclude:
- Raw data files (`data/raw/*`)
- Processed data files (`data/processed/*`)
- Log files (`logs/*.log`)
- Generated reports (`reports/*`)
- Virtual environments
- Python cache files

**Sample data** in `data/sample/` will be included for demonstration purposes.

## Adding Collaborators

1. Go to repository Settings
2. Click "Collaborators and teams"
3. Click "Add people"
4. Enter their GitHub username or email
5. Choose permission level (Read, Write, Admin)

## Repository Settings Recommendations

### Topics
Add these topics to make your repo more discoverable:
- `python`
- `data-pipeline`
- `pandas`
- `etl`
- `data-processing`
- `automation`
- `data-cleaning`

To add topics:
1. Go to your repository main page
2. Click the gear icon next to "About"
3. Add topics

### Branch Protection

To protect the main branch:
1. Go to Settings → Branches
2. Add rule for `main` branch
3. Enable:
   - Require pull request reviews
   - Require status checks to pass
   - Include administrators

## Troubleshooting

### Authentication Issues

If you have authentication problems:

**Using HTTPS:**
```bash
# GitHub removed password authentication
# Use Personal Access Token instead
# Generate at: https://github.com/settings/tokens
```

**Using SSH (Recommended):**
```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your.email@example.com"

# Copy public key
cat ~/.ssh/id_ed25519.pub

# Add to GitHub: Settings → SSH and GPG keys → New SSH key
```

### Large Files

If you have large files (>100MB):
```bash
# Install Git LFS
git lfs install

# Track large files
git lfs track "*.csv"
git lfs track "*.xlsx"

# Commit .gitattributes
git add .gitattributes
git commit -m "Configure Git LFS for large files"
```

### Undo Last Commit (not pushed)

```bash
# Undo commit but keep changes
git reset --soft HEAD~1

# Undo commit and changes
git reset --hard HEAD~1
```

## Next Steps

After pushing to GitHub:

1. ✅ **Enable GitHub Actions** (if not automatically enabled)
2. ✅ **Add repository description and topics**
3. ✅ **Create first release** (v1.0.0)
4. ✅ **Add badges** to README (CI status, coverage, etc.)
5. ✅ **Create project board** for issue tracking
6. ✅ **Set up branch protection** rules
7. ✅ **Add documentation** to GitHub Wiki (optional)
8. ✅ **Enable Discussions** for community support

## Additional Resources

- [GitHub Docs](https://docs.github.com)
- [Git Documentation](https://git-scm.com/doc)
- [GitHub Actions](https://docs.github.com/en/actions)
- [Choose a License](https://choosealicense.com/)

---

**Need Help?**
- Check [GitHub Community Forum](https://github.community/)
- Read [Git Book](https://git-scm.com/book/en/v2)
- Ask questions in [Stack Overflow](https://stackoverflow.com/questions/tagged/git)
