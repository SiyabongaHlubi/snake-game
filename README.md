# Snake Game

A Python/Pygame desktop implementation of the classic Snake arcade game. Eat food, grow your snake, and avoid walls and your own body. Difficulty, background and visual accessibility options are configurable in the Settings menu.

## Reproduce locally

Use CPython 3.12 and Pygame 2.6.1 ([release files](https://pypi.org/project/pygame/2.6.1/)). The pinned Pygame release supplies Python 3.12 wheels for macOS, Windows and Linux. No other third-party Python library is imported.

```sh
git clone https://github.com/SiyabongaHlubi/snake-game.git
cd snake-game
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python snake_game.py
```

On Windows, use `py -3.12 -m venv .venv`, then `.venv\Scripts\activate` in Command Prompt (or `.venv\Scripts\Activate.ps1` in PowerShell). If your Python command already refers to Python 3.12, use `python` instead. The game needs a graphical desktop. No service login or API keys are required.

## Controls

- Menu/Settings: Up/Down or W/S to select, Enter to start/open/change the current item, Escape to return (or quit from the main menu).
- Play: Arrow keys or WASD to move; P pauses/resumes, Escape returns to the menu, Q quits.
- Game over: R to restart, Escape returns to menu, Q quits.
- Choose Easy, Normal or Hard in Settings. Each food awards ten points. Settings also offer background, snake color, grid and colorblind palettes. The sound setting is presently a UI toggle only; no sound assets are implemented.

A local `snake_high_scores.json` beside the source stores scores. The game initializes empty scores when the file is absent and recovers from invalid/missing entries. Do not commit generated player scores. The ignore rule prevents newly generated files from being added; an already tracked score file remains tracked until the maintainer explicitly decides how to handle it.

## Checks

```sh
python -B -m unittest discover -s tests -v
```

Tests use synthetic temporary score files and deterministic mock input events. They check startup without a display, menu/settings transitions, movement, pause, food, collision and score persistence. An optional real SDL dummy-display smoke test runs if Pygame is installed; it constructs a window in memory rather than launching a visible game. A graphical playthrough is still recommended after checkout.

This project has no separate license grant known to this proposal; do not infer redistribution rights from public visibility.
