# Guide: Fixing the hair of KS Hairdos SSE and NPC FaceGenData

This guide shows how to use the [Hair Transparency Fix](../README.md#hair-transparency-fix)
on a real mod, from the download to the test in the game. It uses
[KS Hairdos SSE](https://www.nexusmods.com/skyrimspecialedition/mods/6817) for Skyrim Special Edition, but it is equivalent for Skyrim LE, Enderal and Enderal SE together with any compatible hair mod.

<img width="1920" height="1080" alt="Example: Transparency Fix Before and After" src="https://github.com/user-attachments/assets/654dd4ee-0a71-45ef-bd3d-7e42219b0ce9" />

## TL;DR

For experienced mod users:

1. Install _KS Hairdos SSE_ with Vortex or MO2 (or manually).
2. Run **_NIFUtilities_** on its `meshes` folder (adjust the paths according to your setup).
   - **Vortex**: `YOUR_SSE_INSTALLATION\Data\meshes\KS Hairdo's`
   - **MO2**: `YOUR_MO2_SSE_INSTANCE\mods\KS Hairdos SSE\meshes`
   - (Keep the backup in a sensible place, outside the mod and game folders.)
4. To fix your NPCs, run **_NIFUtilities_** on your FaceGenData folder(s) (`meshes\actors\character\facegendata\facegeom`).
   - **Vortex**: `YOUR_SSE_INSTALLATION\Data\meshes\actors\character\facegendata\facegeom`
   - **MO2**: `YOUR_MO2_SSE_INSTANCE\mods\MOD_FOLDER\meshes\actors\character\facegendata\facegeom` (Repeat this for every one of your mods that changes NPC FaceGenData.)
6. Vortex only: deploy, and save the external changes. Otherwise, the fix may be lost.

## Detailed Guide

1. [Download and install KS Hairdos SSE](#1-download-and-install-ks-hairdos-sse)
2. [Find the folder with the meshes](#2-find-the-folder-with-the-meshes)
3. [Run the tool](#3-run-the-tool)
4. [Deploy the changes (Vortex only)](#4-deploy-the-changes-vortex-only)
5. [Test your character](#5-test-your-character)
6. [Fix and test NPCs](#6-fix-and-test-npcs)
7. [Delete the backup, or undo the changes](#7-delete-the-backup-or-undo-the-changes)

## Before you start

You need:

- Skyrim Special Edition, started at least once
- [Mod Organizer 2](https://www.nexusmods.com/skyrimspecialedition/mods/6194) (MO2) or
  [Vortex](https://www.nexusmods.com/site/mods/1), set up for the game
- A Nexus Mods account
- `NifUtilities.exe` (see [Installation](../README.md#installation))

The paths in this guide are examples. Replace `USERNAME` with your Windows user name,
and adjust the paths if the game or the mod manager is installed elsewhere.

## 1. Download and install KS Hairdos SSE

Open the **Files** tab of the
[mod page](https://www.nexusmods.com/skyrimspecialedition/mods/6817?tab=files) and
choose one of the main files:

| File | Contents |
| --- | --- |
| KS Hairdos SSE | All hairstyles |
| KS Hairdos SSE - Female | Female hairstyles only |
| KS Hairdos SSE - Male | Male hairstyles only |

Click **Mod Manager Download**. Then continue in your mod manager.

### Mod Organizer 2

1. Open the **Downloads** tab on the right and wait until the download is complete.
2. Double-click the download and confirm the installation. Keep the suggested name,
   `KS Hairdos SSE`, or remember the name that you choose.
3. Select the check box of the mod in the list on the left.
4. Open the **Plugins** tab on the right and check that the plugin of the mod is
   selected.

### Vortex

1. Open **Mods** and wait until the download is complete.
2. Install the mod, if Vortex has not done so automatically, and enable it.
3. Click **Deploy Mods**.
4. Open **Plugins** and check that the plugin of the mod is enabled.

## 2. Find the folder with the meshes

| Mod manager | NIF folder |
| --- | --- |
| MO2 | `C:\Users\USERNAME\AppData\Local\ModOrganizer\Skyrim Special Edition\mods\KS Hairdos SSE\meshes` |
| Vortex | `C:\Steam\steamapps\common\Skyrim Special Edition\Data\meshes\KS Hairdo's` |

- **MO2:** To open the folder of the mod, right-click the mod in the list on the left
  and select **Open in Explorer**. The `AppData` folder is hidden in Windows, so this
  is easier than searching for it.
- **Vortex:** Select the folder `KS Hairdo's`, not the whole `meshes` folder.
  Otherwise, the hair of all other installed mods is modified as well.

Open the folder in Windows Explorer, click the address bar and copy the path.

## 3. Run the tool

1. Close the game.
2. Start `NifUtilities.exe` directly from Windows, not through MO2.
3. Paste the path from step 2 into **NIF folder**.
4. Select **Use custom backup location** and choose your desktop, for example
   `C:\Users\USERNAME\Desktop`. The backup is easy to find there, and it stays out of
   the mod and game folders. It contains a copy of every modified file, so make sure
   that there is enough free disk space.
5. Keep the default options: an alpha threshold of 40, with **Overwrite existing alpha
   thresholds** not selected.
6. Click **Preview**. The list shows the files that would be modified. If no files are
   listed, check the path.
7. Click **Apply** and wait for the message "Completed".

The desktop now contains a backup folder. Its name starts with the name of the NIF
folder, for example `meshes_backup_20270101_120000` or
`KS Hairdo's_backup_20270101_120000`. Keep it until you have tested the hair.

## 4. Deploy the changes (Vortex only)

Vortex keeps its own copy of each mod, and notices that the files in the game folder
are different now.

1. Click **Deploy Mods** in Vortex.
2. If the **External Changes** window appears, select the option to **save** the changes
   (use the deployed files) for the files of KS Hairdos SSE.

Do not select the option to revert the changes. This would restore the old files and
undo the fix.

With MO2, this step is not required.

## 5. Test your character

1. Start the game the way you normally do, for example through MO2.
2. Start a new game, or load a save. To open the character creation menu in an existing
   game, create a new save first, open the console with the key below `Esc`, and enter
   `showracemenu`. Do not change the race of an existing character, because this resets
   skills and perks.
3. Select several hairstyles of KS Hairdos. Turn the character, and look at the hair in
   front of both bright and dark backgrounds.
4. Check the following:
   - Objects and effects behind the hair are no longer visible through it.
   - The hair is complete and has its normal color.
   - The edges of the hair look acceptable. They are slightly harder than before.

If the hair looks too thin or too thick, restore the backup (see
[step 7](#7-delete-the-backup-or-undo-the-changes)) and run the tool again with a
different alpha threshold and **Overwrite existing alpha thresholds** selected. Higher
values make the hair thinner.

## 6. Fix and test NPCs

KS Hairdos SSE only adds hairstyles for the player. NPCs use them only if another mod,
such as a follower or an NPC overhaul, gives them this hair.

The steps above do not change these NPCs. The head of an NPC is usually stored in a
separate file, called FaceGen data, which contains its own copy of the hair. To fix it,
run the tool on the mod that changes the NPC:

1. Find the FaceGen folder of that mod:

   | Mod manager | NIF folder |
   | --- | --- |
   | MO2 | `C:\Users\USERNAME\AppData\Local\ModOrganizer\Skyrim Special Edition\mods\NAME OF THE MOD\meshes\actors\character\facegendata\facegeom` |
   | Vortex | `C:\Steam\steamapps\common\Skyrim Special Edition\Data\meshes\actors\character\facegendata\facegeom\NAME OF THE PLUGIN` |

   If the folder does not exist, the files may be packed in a `.bsa` archive. The tool
   cannot read these archives.
2. Repeat [step 3](#3-run-the-tool) with this folder and, with Vortex,
   [step 4](#4-deploy-the-changes-vortex-only). All hair in these files is fixed, not
   only hair from KS Hairdos.
3. Start the game, visit one of the NPCs from that mod, and check the hair in the same
   way as for your character.

## 7. Delete the backup, or undo the changes

**If everything looks correct,** delete the backup folders from your desktop.

**If something is wrong,** restore the original files:

1. Close the game.
2. Open the backup folder on your desktop and copy everything in it.
3. Paste it into the NIF folder from [step 2](#2-find-the-folder-with-the-meshes), or
   from step 6 for NPCs, and replace the existing files.
4. With Vortex, repeat [step 4](#4-deploy-the-changes-vortex-only), so that Vortex
   keeps the restored files.

If you update or reinstall a mod later, its original files return. Run the tool again
in this case.
