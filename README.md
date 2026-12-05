# tiny-game-engines

Two compact game engines written in pure Python (standard library only),
built for size-constrained engine competitions — each playing engine fits
in about 4 KB of source.

## Chess engine — `chess_engine.py`

- 0x88 board representation with fully legal move generation
  (castling, en passant, promotions)
- Iterative-deepening alpha-beta search with PVS, transposition table,
  null-move pruning, late-move reductions, futility pruning, check
  extensions and quiescence search
- Incremental Zobrist hashing with make/unmake
- Tapered evaluation: material plus piece-square tables with separate
  middlegame and endgame pawn/king tables
- Deterministic by construction: a fixed node budget per move, no clocks
  and no randomness in search, so any game replays move for move

The compressed competition build of this engine is 4,080 bytes and scored
around Elo 1800 in official practice play.

## Checkers engine — `checkers_engine.py`

English draughts on 32-square bitboards:

- Bitboard move generation with forced multi-jumps
- Alpha-beta search with iterative deepening, transposition table,
  killer-move ordering and capture-first ordering
- Fixed node budget (5,500 nodes) for deterministic, reproducible play —
  about 66% of the allowed clock in competition testing
- Hand-tuned positional tables for men and kings, with an endgame
  material taper

The engine is 4,043 bytes and scored around Elo 1255 in official
practice play.

## About

Built and tuned with local self-play A/B testing: every candidate change
had to win a head-to-head match against the previous version before it
was kept. I build small, measurable systems — game engines, solvers and
forecasting models — and I am interested in building with modern AI
coding agents and APIs.

## License

MIT
