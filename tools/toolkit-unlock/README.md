# Toolkit unlock (BOTOR's own patch)

Gives the pinned BG3 Toolkit level, save, dialogue and story write access by rewriting nine small methods in the Toolkit's own `EditorFramework.dll`. This replaces installing the "BG3 Toolkit Unlocked" 0.2.0 DLLs, which were built from an older Toolkit (4.1.1.5854927) and do not match the pinned one (4.1.1.6931813).

The behaviour follows the edits Siegfre documents in that mod's "DIY - Code Changes" (Nexus Mods BG3 mod 12021). The code here is BOTOR's own; no file from the mod is in this repo, and no Larian binary is either. The patched DLL exists only in the Toolkit folder.

## What is changed

| Method | Stock behaviour | Patched |
|---|---|---|
| `FileAccess.IsBuildExternal` (get) | stored flag, true in the retail Toolkit | false, except true when the calling method's name contains `Configuration` |
| `FileAccess.IsBuildExternal` (set) | stores the flag | does nothing |
| `FileAccess.HasDeveloperPermissions` | permission mode check | true, except false for a few resource-import callers |
| `FileAccess.Setup` | registers vanilla module folders as restricted | does nothing |
| `FileAccess.AddRestrictedFolder`, `AddIgnoredFolder` | add to the lists | do nothing |
| `FileAccess.IsRestrictedFile` | checks the restricted list | false |
| `WorkflowService.IsFullLevelEditingAllowed`, `IsDialogAndStoryEditingAllowed` | false in the public workflow | true |

The caller checks live in `UnlockHelper.cs`, built as `BotorToolkitUnlock.dll` and placed next to the patched DLL. "Caller" means the first stack frame outside `EditorFramework`.

**Not patched:** `DialogPlugin.dll` and `DialogPluginUI.dll` (mixed C++/.NET). The mod changes them to fix dialogue saving; BOTOR needs that at M7.

## Use

Linux, needs `wine` with Wine Mono (its `mcs.exe` and Mono.Cecil 0.11 are used; nothing is downloaded). Close the Toolkit first.

```bash
tools/toolkit-unlock/patch.sh install "<Toolkit folder>" "<empty work folder>"
```

- Refuses unless the stock DLL's sha256 equals the pin in the script (`STOCK_SHA256`), so it cannot patch an unknown Toolkit build.
- Keeps the stock file as `EditorFramework.dll.stock` and verifies the backup before installing.
- `build` instead of `install` only produces the files in the work folder. `restore "<Toolkit folder>"` puts the stock DLL back.
- Each build has a different hash (new module id), so record the installed hashes in `docs/SETUP.md`.

A Toolkit update or Steam "Verify integrity of files" restores the stock DLL. After a Toolkit update: re-pin in `docs/SETUP.md`, check that the nine methods still exist and still do what the table says, update `STOCK_SHA256`, test on a scratch project, log in `docs/RISKS.md`.

## How it was verified (2026-12-16)

- The patched DLL was disassembled and diffed against the stock disassembly: same 954 classes, 8209 methods and 5 resources; the only differences are the nine method bodies, the added assembly reference, the image base, and the textual form of 12 security attributes.
- The Toolkit was started with the patched DLL inside BG3's Proton prefix and ran 110 s with no exception in the Wine log.
- Not yet verified: the "(Dev)" title, and that levels can actually be opened and saved. That is the owner's check in `docs/STATUS.md`.
