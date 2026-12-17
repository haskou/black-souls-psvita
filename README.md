<h1 align="center">Black Souls PS Vita</h1>

<p align="center">
  Play <em>Black Souls</em> in English on PS Vita with HardRPG.<br>
  <a href="#install">Install</a> ·
  <a href="#prepare-the-game-files">Prepare the game files</a> ·
  <a href="#controls">Controls</a> ·
  <a href="#build">Build</a>
</p>

Use the HardRPG library to launch the game, or build a dedicated **BLACK SOULS**
bubble that opens it directly. Both use the same game folder on your Vita.

You need your own copy of Black Souls, the English patch and the RPG Maker
VX Ace Run Time Package (RTP). The preparation script targets the Japanese
1.15 release and English patch 1.1.

## Install

1. Check that your homebrew-enabled Vita has `ur0:/data/libshacccg.suprx`.
   See [HardRPG setup](https://github.com/Asukate/mkxp-z-vita/tree/v0.4.9-alpha#readme)
   if the shader compiler is missing.
2. Install [HardRPG-0.4.9.vpk](https://github.com/Asukate/mkxp-z-vita/releases/download/v0.4.9-alpha/HardRPG-0.4.9.vpk)
   with VitaShell, or install the [dedicated bubble](#build).
3. [Prepare the game files](#prepare-the-game-files) on your computer. If you already
   have the English game and an extracted RTP, use the layout below.
4. Copy the contents of `build/hardrpg/` to `ux0:/data/hardrpg/`. Back up existing
   saves and merge the folders if you already use HardRPG.
5. Select **BLACK SOULS** in HardRPG or open its dedicated bubble.

```text
ux0:/data/hardrpg/
├── games/
│   └── BLACK SOULS/
│       ├── Game.ini
│       ├── Game.rgss3a
│       ├── Audio/
│       └── …
└── rtp/
    └── RPGVXAce/
        ├── Audio/
        ├── Fonts/
        ├── Graphics/
        └── Game.ico
```

If the game is missing from the library, check that `Game.ini` sits directly
inside `BLACK SOULS/`. If menu sounds are missing, check that `Audio/` sits
directly inside `RPGVXAce/`. An extra `app/` folder will break the path.

## Prepare the game files

Use Python 3.9 or later. Download the [official VX Ace RTP](https://assets.rpgmakerweb.com/RPGVXAce_RTP.zip)
or locate the installed folder containing `Audio`, `Fonts` and `Graphics`.
On macOS or Linux, you can extract the RTP in an empty directory with
7-Zip and innoextract.

```sh
7z x RPGVXAce_RTP.zip
innoextract -d extracted RTP100/Setup.exe
```

From this repository’s root, replace the three paths with your game directory,
English patch installer and extracted RTP directory.

```sh
python3 prepare.py \
  "/path/to/BLACK SOULS Ver.1.15" \
  "/path/to/BLACK-_SOULS_ENG_patch.exe" \
  "/path/to/extracted/app"
```

The script reads the patch as a ZIP without running the installer. It checks
167 game files and 780 RTP files against [the reference hashes](checksums.json),
writes a new `Game.ini` and places the result in `build/hardrpg/`. It skips
Windows executables, DLLs and existing saves.

If a file differs, check your game and patch versions. To keep an earlier
build, pass a new output directory with `--out build/second-copy`.

## Controls

| Input | Action |
| --- | --- |
| Hold L + R + Start | Open the HardRPG menu to view controls and adjust display or audio settings |
| Hold L + R | Fast-forward |

## Build

The optional **BLACK SOULS** bubble (`BLCKSOUL1`) opens
`ux0:/data/hardrpg/games/BLACK SOULS` directly. The patch adapts HardRPG’s
packaging and verification scripts for this title ID and LiveArea artwork.

Start in the root of a clean checkout on Linux x86-64 with Git and Docker.
The [HardRPG build container](https://github.com/Asukate/mkxp-z-vita/blob/v0.4.9-alpha/docs/BUILDING.md)
uses VitaSDK 2026.08.

```sh
git clone --depth 1 --branch v0.4.9-alpha https://github.com/Asukate/mkxp-z-vita.git build/hardrpg-src
cd build/hardrpg-src
git apply ../../direct-boot.patch
cp ../../livearea/icon0.png ../../livearea/bg0.png launcher/livearea/
docker build -f ci/Dockerfile -t hardrpg-build .
mkdir -p build/real-vita
docker run --rm -e JOBS=4 \
  -v "$PWD:/source:ro" -v "$PWD/build/real-vita:/work" \
  hardrpg-build bash ci/run.sh real-vita /work
(cd build/real-vita/packages && sha256sum -c SHA256SUMS)
```

The VPK is in `build/real-vita/packages/HardRPG-BLCKSOUL1-real-vita.vpk`
inside the HardRPG checkout.

## Hardware testing

The title screen, music, text and menus worked on a PS Vita running firmware
3.65 with an earlier build. The current build still needs a hardware test,
including battles, long inventory lists and saving and loading a game.

## Credits and license

The original tools and documentation in this repository use the [MIT license](LICENSE).
The direct-boot patch modifies [Asukate’s HardRPG](https://github.com/Asukate/mkxp-z-vita)
and follows the engine’s [GPL-2.0-or-later license](https://github.com/Asukate/mkxp-z-vita/blob/v0.4.9-alpha/COPYING).

Black Souls and the artwork in `livearea/` belong to their respective owners
and are excluded from the MIT license.
