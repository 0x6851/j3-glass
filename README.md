# J3 Glass

An unofficial custom frontend for **T3 Desktop 0.1.18**. This community build is independent of T3 Tools, Inc. and the J3 Code author. Neither maintains or endorses it.

[Download J3-Glass-0.1.18-11ab8cac29a5983aea61.zip](https://github.com/0x6851/j3-glass/releases/download/v0.1.18-glass.11ab8cac29a5983aea61/J3-Glass-0.1.18-11ab8cac29a5983aea61.zip) · [Screenshots and setup](https://0x6851.github.io/j3-glass/) · [SHA-256](https://github.com/0x6851/j3-glass/releases/download/v0.1.18-glass.11ab8cac29a5983aea61/J3-Glass-0.1.18-11ab8cac29a5983aea61.zip.sha256)

![J3 Glass with a sample conversation, project sidebar and example provider usage](docs/glass.png)

**Opening long threads.** J3 skips the scroll through old messages when switching threads or catching up on replies. If you scroll up to read, new messages leave your place alone. To roll back, select your previous J3 folder in the frontend picker.

**Follow-up behavior.** J3 uses your saved T3 setting. The default is **Steer** when the active run can accept input. If you previously chose **Queue** only in J3, check that setting after switching. Messages already queued stay in place.

## Windows setup

Check **About T3 Code** for version **0.1.18**. This build has been checked in Chromium on Linux. Its Windows Desktop session is still unverified.

1. Download **J3-Glass-0.1.18-11ab8cac29a5983aea61.zip** under [release assets](https://github.com/0x6851/j3-glass/releases/tag/v0.1.18-glass.11ab8cac29a5983aea61). GitHub’s automatic “Source code” archives are for developers.
2. Use **Extract All…** and keep the folder. If upgrading, extract into a new folder. Save any unsent drafts.
3. Inside T3 Desktop press **Ctrl+K → Custom frontend → Configure…**. Alternatively, tap **Alt** to reveal **View → Use Custom Frontend…**.
4. Choose **Browse…** and select the folder that directly contains `index.html`. Choose **Trust and Use** only if you trust this build and future changes to the folder.

**A custom frontend runs with your desktop permissions.** It can read conversations, access connected environments and run commands. The Pages URL is a guide. The [desktop URL option](https://github.com/pingdotgg/t3code/blob/v0.1.18/docs/user/custom-frontends.md) needs a compatible development server. This release uses local files.

**Switch back before upgrading T3 or deleting the folder.** Use **Ctrl+K → Custom frontend → Restore bundled frontend**. If the frontend is unresponsive, tap **Alt** and use **View → Restore Bundled Frontend**.

## What changes

- **Appearance** includes J3 Glass and an opaque J3 theme. The frosted surface blurs an in-app wallpaper. Choose a local image in **Settings → Appearance → Interface → J3 Glass wallpaper**. The stock desktop window stays opaque to other windows.
- **Projects** groups threads by repository by default. **Inbox** sorts them into **Needs you**, **Done** and **Already read**. With remote machines connected, open **Machine clouds** to choose colors or display machine names. Nested chats depend on relationships available from the server or creation events seen when opening the parent. Thread groups still depend on the server setting in Labs.
- Open **Toggle thread details panel**, then expand a provider in **Usage**. Meters show how much of the reported limits you have used. Providers supply different data. The screenshots use sample values.
- Right Ctrl is the Windows dictation shortcut. **Ctrl+Shift+Backspace** archives the active thread. Single-thread archive confirmation is off by default. Find archived threads in **Settings → Archive**.
- J3 saves its own UI choices on this device. Other settings you edit may carry over. The desktop continues to manage the backend, sessions, updates and quit confirmation. Native macOS window effects, shell startup modifications and a separate desktop app are outside this package.

## Inspect or build

The [hourly update workflow](UPDATES.md) prepares drafts. The source on this branch can be ahead of the download above.

The source is a patch against [T3 Code v0.1.18](https://github.com/pingdotgg/t3code/tree/54edf6af83e72fefa86c2977afdd762b9075101c) plus replacement artwork in [overlay](overlay/). It incorporates the interface, themes and icon from [J3 Code by JeremyUlysSoft](https://github.com/jeremy-prt/j3-code/tree/11ab8cac29a5983aea6185e6922d11e2e7a9212c). See [NOTICE.txt](NOTICE.txt) and the [MIT license](LICENSE).

From a checkout of this repository, use a Unix shell with Git, Node.js, pnpm, Python 3, zip and sha256sum. See the upstream package manifest for pinned tool versions. Leave the Vite backend address variables unset.

```sh
git clone --depth 1 --branch v0.1.18 https://github.com/pingdotgg/t3code.git t3-source
git -C t3-source apply ../frontend.patch
cp -R overlay/. t3-source/
(cd t3-source && pnpm install --frozen-lockfile)
(cd t3-source/apps/web && APP_VERSION=0.1.18 pnpm exec vp build)
./package.sh t3-source
```

The packaging script includes license notices, omits source maps and mobile association files, and compares each archived file with the build. The checksum is for the published ZIP. Rebuilding locally can change timestamps and generated asset names.
