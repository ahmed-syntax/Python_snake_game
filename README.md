# Python Snake Game

Copyright (c) 2025 Ahmedsyntax (https://ahmedsyntax.com)
Licensed under the MIT License.

A polished, modernized Snake game built with Pygame. Includes a main menu, clean visuals (gradient background, grid, smooth snake), dynamic difficulty, and high score persistence.

Play with Arrow keys or WASD. Press P to pause. ESC returns to the menu.

## Features

- Smooth grid-based movement with increasing speed
- Clean UI: gradient background, subtle grid, styled snake and food
- Main menu with Start and Quit
- High score saved locally in `highscore.txt`
- Keyboard controls: Arrow keys/WASD, P (pause), ESC (menu)

## Controls

- Move: Arrow keys or WASD
- Pause/Resume: P
- Menu/Escape: ESC
- Restart (after game over): R

## Setup

Requirements: Python 3.8+ and pip

1) Create/activate a virtual environment (recommended)
2) Install dependencies

```
pip install -r requirements.txt
```

## Run

```
python snake_game.py
```

## Project Structure

- `snake_game.py`: Main game entrypoint
- `requirements.txt`: Python dependencies
- `LICENSE`: MIT license
- `README.md`: Documentation
- `highscore.txt`: Generated at runtime (ignored by git)

## Support

If you enjoy this project and want to support it:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/ahmedsyntax)

## Build (Windows EXE, optional)

To bundle a standalone executable with PyInstaller:

```
pip install pyinstaller
pyinstaller --onefile --windowed --name SnakeGame snake_game.py
```

Output appears in `dist/`. You can add an icon with `--icon path/to/icon.ico`.

## License

MIT License - see `LICENSE` for details.
