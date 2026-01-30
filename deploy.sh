#!/bin/bash
git init
git add .
git commit -m "Bulk PWA Indexer v1.0"
git branch -M main
git remote add origin https://github.com/Deep1897/Deep-index.git
git push -u origin main
echo "🚀 Deployed to GitHub!"