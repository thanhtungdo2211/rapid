#!/bin/bash
# Script to upgrade Node.js using nvm (Node Version Manager)

echo "Current Node.js version: $(node --version)"
echo ""
echo "Installing/Updating nvm..."

# Install or update nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash

# Load nvm
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"

echo ""
echo "Installing Node.js 18 LTS..."
nvm install 18
nvm use 18
nvm alias default 18

echo ""
echo "New Node.js version: $(node --version)"
echo "npm version: $(npm --version)"

echo ""
echo "✅ Node.js upgraded successfully!"
echo ""
echo "Now run these commands:"
echo "  cd /home/mqs/disk2/tungdt/rapid/frontend"
echo "  rm -rf node_modules package-lock.json"
echo "  npm install"
echo "  npm run dev"
