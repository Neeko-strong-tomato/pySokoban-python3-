# README for pySokoban

## Project Overview

pySokoban is a Python implementation of the classic Sokoban game, utilizing the Pygame library for graphics and user interaction. The game involves pushing boxes onto designated target locations within a maze-like environment.

## Project Structure

- **Environment.py**: Defines the `Environment` class, which manages the game environment, including loading levels and handling game state.
- **Level.py**: Defines the `Level` class, representing a game level, including methods for loading level data and managing player interactions.
- **LICENSE**: Contains the licensing information for the project.
- **README.md**: Provides documentation for the project, including instructions for setup and usage.
- **sokoban.py**: The main entry point of the application. It initializes the game, handles user input, and manages the game loop.
- **levels/**: Contains various directories for level files:
  - **level_parser.py**: Functions for parsing level files and loading level data into the game.
  - **magic_sokoban6/**: Level files for the magic sokoban variant.
  - **original/**: Original level files for the game, organized by level number.
  - **small_chessboards/**: Level files for small chessboard variants of the game.
  - **test/**: Intended for test files related to the game.
- **themes/**: Contains theme files for the game, including default themes and custom themes.

## Requirements

- Python 3.x
- Pygame library

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd pySokoban
   ```

2. Install the required dependencies:
   ```
   pip install pygame
   ```

## Usage

To start the game, run the following command:
```
python sokoban.py
```

Use the arrow keys to move the player character and push the boxes onto the targets.

## Contributing

Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.