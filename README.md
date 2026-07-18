# ♟️ Chess

A fully functional two-player Chess game built with **Pygame** for rendering and **python-chess** for complete rules enforcement (legal moves, check, checkmate, castling, en passant, promotion).

![Chess Preview](screenshots/homescreen.png)

## Features
- 100% legal move validation (powered by `python-chess`)
- Highlighted legal moves & last move played
- Check / Checkmate / Stalemate detection with live status
- Move history log (algebraic notation)
- Undo move support
- Board flip option
- Auto-promotion to Queen on reaching the back rank

## Requirements
```bash
pip install pygame python-chess
```

## How to Run
```bash
python chess_game.py
```

## Controls
| Action | Control |
|--------|---------|
| Select / Move a piece | Click piece, then click destination square |
| Deselect | Click the selected piece again |
| Restart | R |
| Undo last move | U |
| Flip board | F |
| Quit | ESC |

## Rules
- Standard chess rules apply — this is a local two-player (hotseat) game.
- White moves first; turns alternate automatically.
- Pawns promote automatically to a Queen.
- The sidebar shows whose turn it is, check/checkmate status, and full move history.

## Theme
**Walnut & Gold** — warm wooden board tones, gold accent sidebar, green highlight for legal moves, red highlight for king in check.
