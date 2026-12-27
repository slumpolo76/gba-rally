<p align="center"><img src="docs/logo.png" alt="GBA Rally" width="420"></p>

<p align="center"><b>A 3D arcade rally game for Game Boy Advance</b><br>
Version 0.8 · a homebrew by GBA Revive Project</p>

> **Unofficial fan game, free and not for sale.** Inspired by Sega Rally. Not affiliated with or endorsed by Sega, Nintendo, any car maker or sponsor. All trademarks belong to their respective owners.

<p align="center">
<img src="docs/titolo.png" width="400" alt="Title screen">
<img src="docs/desert-1.png" width="400" alt="Racing in the Desert stage">
</p>

## Features

- Textured polygonal 3D, with sprites for cars and roadside objects
- 4 stages, one of them a bonus stage
- 4 cars, two of them secret
- Gradual steering animation, with intermediate poses going into and out of corners
- Contact shadows that follow the wheels, for your car and the opponents
- **Arcade** and **Free Race** modes
- 3 difficulty levels
- Automatic or manual gearbox
- 3-lap races against 14 opponents, with a time limit and checkpoints
- Co-driver with voice calls and on-screen arrows
- Music, engine sound and effects
- HOW TO PLAY and INFO screens

## Cars

| HF-4 | GT-ST | HF-S (secret) | WR-C (secret) |
|---|---|---|---|
| <img src="docs/auto-hf4.png" width="270" alt="HF-4"> | <img src="docs/auto-gtst.png" width="270" alt="GT-ST"> | <img src="docs/auto-hfs.png" width="270" alt="HF-S"> | <img src="docs/auto-wrc.png" width="270" alt="WR-C"> |
| Available from the start | Available from the start | Konami Code only | Password only, Free Race only |

- HF-4, GT-ST and HF-S come in White, Green, Gold, Purple, Orange and Black, and handle the same way: the choice is cosmetic.
- WR-C comes in blue only, with slightly more acceleration and top speed.
- Opponents are a mix of HF-4 and GT-ST, plus one WR-C: it starts at the front of the grid and is the one to beat, in both game modes.

<img src="docs/wrc-race.png" width="400" alt="Driving the WR-C">

## Stages

### Stage 1 · Desert
Dirt road through red rock canyons, with a water crossing at the oasis.

<img src="docs/desert-1.png" width="400" alt="Desert, the water crossing"> <img src="docs/desert-2.png" width="400" alt="Desert, right-hand bend">

### Stage 2 · Forest
A narrow road through the woods: dirt, tarmac in the village (more grip), a wooden bridge and mud (slippery and slow).

<img src="docs/forest-1.png" width="400" alt="Forest, the village"> <img src="docs/forest-2.png" width="400" alt="Forest, the bridge">

### Stage 3 · Mountain
An all-tarmac alpine pass: climb, cliffside road, two tunnels, a viaduct and hairpins.

<img src="docs/mountain-1.png" width="400" alt="Mountain, the tunnel"> <img src="docs/mountain-2.png" width="400" alt="Mountain, the viaduct">

### Stage 4 · Lakeside (bonus)
A lakeshore circuit with bridges, jetties and dirt sections.

<img src="docs/lakeside-1.png" width="400" alt="Lakeside"> <img src="docs/lakeside-2.png" width="400" alt="Lakeside, the bridge">

## Game modes

### Arcade
1. You start in the Desert and move on to Forest and Mountain.
2. Finish **1st, 2nd or 3rd** to advance; 4th or lower ends the run.
3. Finish **1st on Mountain** to race Lakeside as a fourth stage.

Running out of time also ends the run. Car, colour and gearbox stay as chosen at the start.

### Free Race
A single race on the stage of your choice.

### Difficulty
| Level | What changes |
|---|---|
| Easy | Slower opponents, 8 extra seconds at the start and 3 at each checkpoint |
| Medium | The reference race |
| Hard | Faster opponents, 0.75 seconds less at each checkpoint |

## Secrets

### Konami Code

On the title screen or the main menu, enter:

**↑ ↑ ↓ ↓ ← → ← → B A**

<img src="docs/konami.png" width="400" alt="Konami Code accepted">

It immediately unlocks **Lakeside** and the **HF-S** car.

Lakeside can also be unlocked by winning on Mountain in Arcade mode; the HF-S is available only through the code.

### Punch-Out Secret Password

On the title screen or in the menus, press **SELECT three times in a row**. On the password screen, choose a digit with ← →, change it with ↑ ↓, confirm with **A** (**B** goes back), and enter:

**007-373-5963**

<img src="docs/password.png" width="400" alt="WR-C unlocked">

The WR-C can then be selected in Free Race. The Konami Code does not unlock it.

### Unlocks are not saved

They reset when you power off the console (or close the emulator), and so does the lap record.

## Controls

| GBA | Action | Default key in mGBA |
|---|---|---|
| A | Accelerate | X |
| B | Brake | Z |
| ← → | Steer | Arrow keys |
| B + steer, at speed | Drift | Z + arrows |
| R | Gear up (manual) / drift (automatic) | S |
| L | Gear down (manual) | A |
| START | Pause | Enter |
| SELECT ×3 (title and menus) | WR-C password screen | Backspace |

## How to play

1. Download `gba_rally.gba` from the [Releases](../../releases) page, or build it yourself (see below).
2. Install [**mGBA**](https://mgba.io/downloads.html), the recommended emulator (Windows, macOS, Linux).
3. In mGBA choose **File → Load ROM** and open `gba_rally.gba`.

The game has only been tested in an emulator. It is not verified on original hardware: the ROM header does not contain the Nintendo logo required by the BIOS.

## Building from source

Graphics and audio are already converted (`src/art.c` and `data/`), so you only need the compiler and Python.

### Linux (Ubuntu or Debian) and Windows with WSL

```sh
sudo apt update
sudo apt install git clang lld llvm python3 python3-numpy
git clone https://github.com/slumpolo76/gba-rally.git
cd gba-rally
sh build.sh
```

The result is `gba_rally.gba` in the project folder. On Windows, install WSL by running `wsl --install` in PowerShell, then run the commands above in the Ubuntu terminal.

### macOS (untested)

```sh
brew install llvm lld python numpy
export PATH="$(brew --prefix llvm)/bin:$(brew --prefix lld)/bin:$PATH"
git clone https://github.com/slumpolo76/gba-rally.git
cd gba-rally
sh build.sh
```

## Project layout

| Folder or file | Contents |
|---|---|
| `src/` | Game code in C and ARM assembly; `art.c` holds the converted graphics |
| `data/` | Music, voices and effects converted for the GBA |
| `tools/` | Python scripts: tracks (`gen*.py`) and graphics/audio conversion |
| `docs/` | Logo and screenshots used on this page |
| `build.sh` | Builds the ROM |

The original art sheets, the MP3 music and the voice files are not part of the repository. The conversion scripts (`art*.py`, `audio.py`) need them, so don't run them without those files: `build.sh` uses the converted data. Code comments are in Italian.

## Credits and license

- **Project:** GBA Revive Project
- **Graphics and music:** created with Google Gemini
- **Voices:** speech synthesis
- **Code:** developed with the help of Claude (Anthropic)

The **source code** is released under the [MIT license](LICENSE). The license does **not** cover graphics, audio, logo or screenshots (`src/art.c`, `data/`, `docs/`) and grants no rights over third-party trademarks.
