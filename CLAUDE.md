# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the Game

```bash
python main.py
```

Requires: Python 3.x with pygame installed (`pip install pygame`)

## Architecture

This is a single-file MVP RPG game built with Pygame. The architecture follows a simple game loop pattern:

**State Management**: Global variables track player stats (HP, level, XP, position) and enemy stats. Two game states: `STATE_EXPLORING` (top-down movement) and `STATE_COMBAT` (turn-based).

**Core Game Loop** ([main.py:226-243](main.py#L226-L243)):
- Event handling (quit events)
- `handle_input()` - Processes WASD movement in explore mode, SPACE for attacks in combat mode
- `update_game()` - Collision detection, combat logic, enemy respawning
- `draw()` - Renders explore view or combat screen with HUD
- Runs at 60 FPS

**Combat System**: Triggered by collision detection (distance check). Turn-based with player-first initiative. Defeating enemies grants XP; leveling up increases max HP (+20), attack (+5), and XP threshold (×1.5).

**Enemy Respawning** ([main.py:146-152](main.py#L146-L152)): When player moves >200 pixels away from defeated enemy, enemy respawns at opposite side of map with scaled HP based on player level.

**Rendering**: No external assets - uses geometric shapes (circles for entities, rectangles for HP bars). HUD shows player stats in explore mode; combat screen shows both combatants' stats with HP bars.

## Design Constraints

- Single file, no external dependencies beyond pygame and stdlib
- No sprites/images/sounds - geometry only
- Deterministic combat with minimal RNG
- Functional approach with global state rather than OOP
