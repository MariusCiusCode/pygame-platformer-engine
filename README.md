# Pygame Platformer

A 2D side-scrolling platformer built with Python and Pygame. It features tile-based levels, enemies, power-ups, a flagpole and castle ending, and a boss fight with a hidden bonus.

> **Unofficial fan project.** Not affiliated with or endorsed by Nintendo. This repository may not include any original game assets (sprites, music, sound effects or fonts). You may need to supply your own, see [Assets](#assets).

## Requirements

- Python 3.9 or newer (tested on 3.13)
- [Pygame](https://www.pygame.org/)

## Installation

1. **Install Python** from [python.org](https://www.python.org/downloads/). On Windows, tick **"Add Python to PATH"** during setup.

2. **Download the project**

   ```bash
   git clone https://github.com/YOUR-USERNAME/YOUR-REPO.git
   cd YOUR-REPO
   ```

   Or use **Code → Download ZIP** on GitHub and extract it.

3. **(Recommended) Create a virtual environment**

   ```bash
   python -m venv venv
   ```

   Activate it:

   - Windows (PowerShell): `venv\Scripts\Activate.ps1`
   - Windows (cmd): `venv\Scripts\activate.bat`
   - macOS / Linux: `source venv/bin/activate`

4. **Install Pygame**

   ```bash
   pip install pygame
   ```

## Assets

The game loads its images, music and sounds from folders next to `game.py`. Place your own copies in the project folder so it looks like this:

```
your-project/
├── game.py
├── Audio/
│   ├── Images/
│   ├── music/
│   └── sound_effects1/
├── Background/
├── Blocks/
├── Items/
├── Levels/
├── Other/
│   └── Font/
├── Reusable_chunks/
├── Sheets/
└── Sprites/
```

Folder and file names must match exactly, since the game looks for them by name. Paths are relative to `game.py`, so the project can live anywhere on your computer.

## Running the game

From the project folder:

```bash
python game.py
```

If you have several Python versions installed, try `python3 game.py` or `py game.py` (Windows).

## Controls

| Key | Action |
| --- | --- |
| Left / Right arrows | Move |
| Space or Up arrow | Jump / confirm in menus |
| Shift | Run / shoot fireballs (with the fire power-up) |
| Down arrow | Crouch / enter pipes |
| Enter | Confirm in menus |
| Esc | Pause / back |

## Troubleshooting

**`ModuleNotFoundError: No module named 'pygame'`**
Pygame is not installed for the Python you are using. Run `python -m pip install pygame` with the same `python` you use to start the game.

**`FileNotFoundError` or `pygame.error: Couldn't open ...`**
An asset is missing or in the wrong place. The error message shows the path it could not find, so compare it with the folder layout above.

**No sound**
Make sure your audio output device is working and that the `Audio/music` and `Audio/sound_effects1` folders contain the expected files.

**VS Code shows `Import "pygame" could not be resolved`, but the game runs**
VS Code is using a different Python interpreter than the one you run the game with. Open the Command Palette (`Ctrl+Shift+P`), choose **Python: Select Interpreter**, and pick the one where Pygame is installed.

## License

This project's code is released under the [MIT License](LICENSE).

The license covers only the code in this repository. It does not cover any third-party assets (sprites, music, sound effects, fonts) that you place in the project folder.
