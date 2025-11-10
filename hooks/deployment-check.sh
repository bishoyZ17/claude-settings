#!/bin/bash
# Deployment Check: Verifies deployment readiness before PR creation

# Only run if we detect PR-related keywords in environment
if [ -n "$PR_CREATION_TRIGGER" ]; then
  echo "🚀 Checking deployment readiness..."

  # Check for environment variables
  if [ -f ".env.example" ] && [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env.example exists but no .env file found"
    echo "💡 You may need to configure environment variables"
  fi

  # Check for Vercel project
  if [ -f "vercel.json" ] || [ -d ".vercel" ]; then
    echo "🔍 Vercel project detected"

    if ! command -v vercel &> /dev/null; then
      echo "💡 Tip: Install Vercel CLI for deployment: npm i -g vercel"
    else
      echo "✅ Vercel CLI ready for deployment"
    fi
  fi

  # Check for package.json build script
  if [ -f "package.json" ]; then
    if grep -q '"build"' package.json; then
      echo "📦 Running production build check..."
      if npm run build > /dev/null 2>&1; then
        echo "✅ Production build successful"
      else
        echo "❌ Production build failed - Claude will fix this"
        exit 1
      fi
    fi
  fi
fi

exit 0
