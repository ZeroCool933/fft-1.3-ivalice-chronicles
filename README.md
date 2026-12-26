# FFT 1.3 for The Ivalice Chronicles

[Leer en español](README.es.md)

Tools that bring the balance of **Final Fantasy Tactics 1.3** (the difficulty mod for the PlayStation game) to *FINAL FANTASY TACTICS - The Ivalice Chronicles* on PC,
in its two modes, Classic and Enhanced. No file of the game is changed.

**This repository contains neither the game nor the 1.3 mod.** It has only the loader and the programs that make the mod on your PC from your own copies.
It is a fan project, not connected with Square Enix or with the authors of 1.3.

## What it does

| | Classic | Enhanced |
|---|---|---|
| Jobs, abilities, items, statuses, treasures, poaching, requirements | yes | yes |
| Battles of 1.3 (enemies, equipment, levels) | yes | yes |
| Combat rules of 1.3 (9 code changes) | yes | yes |
| Names and help texts, English only | yes | yes |
| The 11 battle drawings that 1.3 changes | yes | yes, with portraits |
| Dark Knight and Onion Knight as jobs of your party (own addition) | no | yes: Tab or the right stick in Change Job |
| 19 bosses join after their part of the story, if there is room in the party (own addition) | no | yes |
| Dialogues and events of 1.3 | no | no |

## What you need

- Windows, Python 3.10 or newer, CMake and Visual Studio Build Tools (C++).
- Your own PlayStation disc, USA, as one `.bin` with 2352-byte sectors.
- `FFT_1.3.0.8.ppf`, from the authors of 1.3 (Insane Difficulty).
- The game for PC. `build.py` compares everything with the versions it was tested with and stops if something is different.

## Make it

```
pip install -r requirements.txt
python build.py --disc "Final Fantasy Tactics (USA).bin" --patch FFT_1.3.0.8.ppf --game "D:/Games/FFT Ivalice Chronicles"
```

It takes one or two minutes and leaves the mod in `dist/`. At the end it says whether the data is identical to the tested build.

**Please do not share what is in `dist/`**: it holds texts and drawings of the game and of 1.3, which belong to their authors.

## Install and remove

1. Copy your saves first (`Documents/My Games/FINAL FANTASY TACTICS - The Ivalice Chronicles`). A new game is the best way to play 1.3.
2. Copy what is inside `dist/` into the folder of the game.
3. Start the game. `fft13.log`, in that folder, must say `FFT 1.3 ready`. If the program is another version, the loader changes nothing and says so there.

To remove it, delete `version.dll`, `fft13.dat`, `fft13e.dat`, `fft13.log` and `data/enhanced/0012.pac`.
Another mod that also uses `version.dll` cannot be installed at the same time. Single player only.

## What was checked

- Every table read back from the changed program is equal to 1.3; the 9 rules give the same result as the PlayStation code in 1500 random cases each, in an emulated CPU.
- Seen in the game: first battles in both modes, menus, shop, learning, saving; in Enhanced also the 11 drawings in battle, the 19 bosses in the menu and both new jobs.
- **Not checked one by one in the game**: most abilities of the bosses, stealing and breaking, poaching, treasures, and bosses joining along a whole story.
  Nobody has reported finishing the game with it yet.

On purpose: MP Switch shows its name (1.3 lost it by mistake), and the difficulty setting of the remake still acts on the final damage.

## How it is made

- `loader/` : `version.dll`. Checks the program, puts the data in memory, and serves the texts, battles and drawings of 1.3 when the game asks for them (MinHook).
- `gen/` : reads the disc with and without 1.3, and writes the differences for each mode. `ivalice_gen.py` Classic, `ivalice_gen_enh.py` Enhanced, `ivalice_codigo*.py` rules, `ivalice_extra.py` own additions.

Written by ZeroCool933 with Claude (Anthropic) as the programmer. See [NOTICE.md](NOTICE.md) for credits and licences.
