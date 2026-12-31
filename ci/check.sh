#!/usr/bin/env bash
# This runs in a disposable container without GitHub credentials.
set -euo pipefail
export CI=true
manager=$(node -p 'require("./package.json").packageManager')
[[ $manager =~ ^pnpm@[0-9]+\.[0-9]+\.[0-9]+$ ]]
npm install --global "$manager"
pnpm install --frozen-lockfile --store-dir /work/.pnpm-store \
  --filter=@t3tools/desktop... --filter=t3... --filter=@t3tools/web... --filter=@t3tools/monorepo --filter=@t3tools/scripts
cd apps/web
node node_modules/playwright/cli.js install --with-deps --only-shell chromium
pnpm exec vp test run --project unit src/components/j3 src/components/chat/ThreadDetails \
  src/components/chat/threadDetails src/components/chat/compaction src/theme \
  src/hooks/useDefaultTheme src/hooks/useSettings src/providerInstances \
  src/components/sidebar/subchatTree src/components/chat/ModelPicker \
  src/components/chat/ComposerAttachmentStrip src/lib/contextWindow vite/desktopFrontend
pnpm exec vp build
pnpm exec effect-tsgo tsc --noEmit -p .
pnpm exec vp test run --project browser src/components/chat/J3GlassPreview.browser.test.tsx
# Timeline tests measure scroll position on each frame. Avoid other suites competing for frames.
pnpm exec vp test run --project browser src/components/chat/MessagesTimeline
pnpm exec vp test run --project browser src/components/j3 src/themeCss src/hooks/useTheme \
  src/components/chat/ComposerCommandMenu \
  src/components/chat/ThreadDetails src/components/Sidebar
