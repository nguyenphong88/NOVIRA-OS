# Contributing to NOVIRA

[Tiếng Việt](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT_EN.md)

You can help by documenting a reproducible problem, improving a translation or changing code. A useful test report starts with the exact action that failed. For example, tell us whether you opened an installer, a desktop shortcut or a Start menu entry.

## Share a test result

Add a short Markdown report under [docs/compatibility](docs/compatibility/) and submit a pull request. Include the NOVIRA build, application version, hardware or VM configuration, Live or installed session, steps to reproduce, expected result and actual result.

Use sample data. Remove private paths, account names and personal details from logs and screenshots. Keep sensitive security reports out of public pull requests and contact a NOVIRA maintainer privately through a verified channel.

## Work on the code

```bash
git clone --recurse-submodules https://github.com/nguyenphong88/NOVIRA-OS.git
cd NOVIRA-OS
git submodule status
```

Create a topic branch from the NOVIRA default branch. Start with [desktop](custom/desktop/), [branding](custom/branding/), [App Center policy](custom/app-center/src/customos_policy.py), [Windows Bridge](custom/windows-bridge/) or [build and test tools](tools/customos/).

For changes to Start or App Center, run the relevant tests from the repository root on Linux.

```bash
python3 -m unittest discover -s custom/desktop/tests -p 'test_start_menu.py'
python3 -m unittest discover -s custom/app-center/tests
git diff --check
```

Some tests require fixtures from a build. Report missing inputs and skipped tests. Use a dedicated VM with disposable virtual disks for boot and installer testing. The base Makefile alone does not produce the complete NOVIRA preview.

## Submit a pull request

Check that the destination is **[nguyenphong88/NOVIRA-OS](https://github.com/nguyenphong88/NOVIRA-OS/pulls)** and that you selected its default branch. GitHub may suggest the parent repository of the fork.

Describe one change, how it affects users, what you tested and what remains uncertain. Preserve [licenses and credits](LICENSES.md). Keep ISOs, virtual disks, personal logs, signing keys and third-party installers out of Git.
