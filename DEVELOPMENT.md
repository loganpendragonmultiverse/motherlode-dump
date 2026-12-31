# Development

Work on one module at a time. Modules have their own entry points and may use different toolchains. Do not depend on the former game server, its configuration, or any of its runtime data.

Start with the tests in [TESTING.md](TESTING.md). Keep fixtures synthetic or separately cleared for redistribution. To publish a release, verify the intended source commit and release archive, update [CHANGELOG.md](CHANGELOG.md), and include any upstream notices that apply to the files in that release. Keep packages, caches, and private environment files out of source control.

## 1.3.0 verification

Keep the tagged dependency selection in sync with pick_module.py. Confirm that planet-integration includes native-tools, then check interrupted island generation in a private temporary folder.

The release workflow packages tracked files from the tag and includes the root license and module guide with each module. Verify SHA256SUMS.txt after download.
