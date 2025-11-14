# 🚀 GitHub Repository Upload Guide

## Step 1: Initialize Git Repository

Open PowerShell in the `github-repo` directory:

```powershell
cd "C:\Users\tao\Documents\1-1我的论文\MIMIC数据库\ehr-blockchain\github-repo"

# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Privacy-Preserving EHR System on Hyperledger Fabric"
```

## Step 2: Create GitHub Repository

### Option A: Using GitHub Website

1. Go to https://github.com/new
2. **Repository name**: `ehr-blockchain` (or `privacy-preserving-ehr-fabric`)
3. **Description**: "Privacy-Preserving Electronic Health Records Management on Hyperledger Fabric - Validated with MIMIC-IV Data"
4. **Visibility**: Choose **Public** (required for academic paper)
5. **DO NOT** initialize with README (we already have one)
6. Click "Create repository"

### Option B: Using GitHub CLI (gh)

```powershell
# Install GitHub CLI first: winget install GitHub.cli

# Login
gh auth login

# Create repository
gh repo create ehr-blockchain --public --description "Privacy-Preserving EHR System on Hyperledger Fabric"
```

## Step 3: Connect and Push to GitHub

After creating the repository on GitHub, you'll see a URL like:
`https://github.com/YOUR_USERNAME/ehr-blockchain.git`

```powershell
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/ehr-blockchain.git

# Verify remote
git remote -v

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 4: Verify Upload

1. Go to your repository: `https://github.com/YOUR_USERNAME/ehr-blockchain`
2. Check that all files are uploaded
3. Verify README.md displays correctly

## Step 5: Add Repository URL to Paper

Once uploaded, add the GitHub link to your IEEE JBHI submission:

**In the submission system, under "Code Availability":**

```
The source code for this study is publicly available at:
https://github.com/YOUR_USERNAME/ehr-blockchain

The repository includes:
- Smart contract (chaincode) implementation in Go
- Data preprocessing scripts for MIMIC-IV
- Performance testing scripts
- Experimental results and visualizations

Note: The MIMIC-IV dataset is not included due to data use restrictions. 
Researchers can obtain access through PhysioNet (https://physionet.org/content/mimiciv/).
```

## Step 6: Optional - Add Topics and Badges

On your GitHub repository page:

### Add Topics:
- blockchain
- hyperledger-fabric
- electronic-health-records
- privacy-preserving
- mimic-iv
- healthcare-data
- cp-abe
- smart-contracts

### Add Badges (in README.md - already included):
- License badge
- Hyperledger Fabric version
- Go version
- Python version

## Common Issues and Solutions

### Issue 1: Large Files

If you have large files (>100MB), GitHub will reject them.

**Solution**: Ensure `.gitignore` is configured correctly (already done)

### Issue 2: Authentication

If git push asks for username/password:

```powershell
# Use Personal Access Token instead of password
# Generate token at: https://github.com/settings/tokens

# Or use SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"
# Add key to GitHub: https://github.com/settings/keys
```

### Issue 3: Commit Shows Wrong Author

```powershell
# Set your name and email
git config --global user.name "Lintao Tu"
git config --global user.email "20230702023@stdmail.gxust.edu.cn"

# Amend last commit
git commit --amend --reset-author
```

## Step 7: Add DOI (After Paper Acceptance)

After your paper is accepted:

1. Link repository to Zenodo: https://zenodo.org/
2. Get a DOI for the code
3. Add DOI badge to README
4. Update paper with code DOI

## Quick Command Summary

```powershell
# Full workflow
cd "C:\Users\tao\Documents\1-1我的论文\MIMIC数据库\ehr-blockchain\github-repo"
git init
git add .
git commit -m "Initial commit: Privacy-Preserving EHR System"
git remote add origin https://github.com/YOUR_USERNAME/ehr-blockchain.git
git branch -M main
git push -u origin main
```

## Repository Checklist

Before pushing, verify:

- [ ] README.md is complete and well-formatted
- [ ] LICENSE file is present
- [ ] .gitignore excludes sensitive data
- [ ] No MIMIC-IV data files included
- [ ] No credentials or keys committed
- [ ] All scripts have proper documentation
- [ ] requirements.txt is accurate
- [ ] Go modules (go.mod) is present

## After Upload

Update your IEEE JBHI submission with:

1. **Code Availability Statement**:
   ```
   The source code is available at: https://github.com/YOUR_USERNAME/ehr-blockchain
   ```

2. **README Badge** (add to README.md):
   ```markdown
   [![DOI](https://img.shields.io/badge/Paper-IEEE_JBHI-blue)](URL_AFTER_PUBLICATION)
   ```

3. **Citation** (update in README.md after publication):
   ```bibtex
   @article{tu2025privacy,
     title={Privacy-Preserving Electronic Health Records Management Based on Hyperledger Fabric: A Prototype Validation with Real MIMIC-IV Data},
     author={Tu, Lintao},
     journal={IEEE Journal of Biomedical and Health Informatics},
     year={2025},
     url={https://github.com/YOUR_USERNAME/ehr-blockchain}
   }
   ```

---

**Need Help?**

If you encounter any issues:
1. Check Git documentation: https://git-scm.com/doc
2. GitHub Guides: https://guides.github.com/
3. Ask me for assistance!

**Ready to upload? Start with Step 1!**
