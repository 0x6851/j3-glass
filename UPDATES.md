# Updating J3 Glass

[Check T3 and J3 updates](https://github.com/0x6851/j3-glass/actions/workflows/updates.yml) runs at minute 17 each hour UTC and can be dispatched manually from main. GitHub may delay scheduled runs. It compares the latest stable T3 release and the head of J3's j3 branch with the published pair. An existing release or draft for that pair skips the build.

The reviewed patch and artwork track the revisions in sources.json. The workflow applies the patch to the selected T3 commit, merges J3 web changes, themes and device defaults, then checks J3's feature list. A conflict, unrecognized checklist scope, changed branding, failed test or packaging error stops the run. Check the failed step in Actions, resolve the change against the pinned sources and rerun after review. The workflow does not modify the installed desktop.

Upstream code runs in a disposable container without repository credentials. A successful run pushes a **public candidate branch** with updated sources, guide and screenshots. It attaches the ZIP and SHA-256 file to a **draft** release. Only maintainers can access the draft. Pages continues to serve docs on main.

## Release checklist

1. Review the diff against main and both upstream revisions. Check the ZIP's SHA-256 against the run summary. Inspect the guide, screenshots, attribution and release notes.
2. Test the extracted folder in the matching Windows Desktop. Check Projects and Inbox, remote machines, provider usage, glass and opaque themes, and restoring the bundled frontend. Record any unverified items.
3. Obtain explicit approval for the release and site. Verify this is still the intended candidate. Publish the draft targeting the tested commit, verify both assets, then merge that candidate branch to main to update Pages and published.json together.
4. Open Pages and check the version, download and checksum. Keep the old release available for users on earlier Desktop versions.

To rebuild the same pair after a source fix, first review and remove the obsolete **draft**. Never reuse a published release tag. To pause checks, disable the workflow in Actions.
