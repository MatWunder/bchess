# bchess

A dependency-free chess library for [Blood](https://github.com/anomalyco/blood): legal moves, check, checkmate, draws, FEN, UCI, SAN and PGN. Everything but the engine.

![The Opera Game played move by move to checkmate](misc/img/readme.gif)
*Morphy's Opera Game, Paris 1858. The positions, move notation and checkmate come from bchess. The visuals do not.*

## Install

```sh
blood pkg add github:MatWunder/bchess@v0.2.2
```

**Made for Blood 0.0.30. Blood is pre-alpha, so other versions may not work and the API may still change.**

## Documentation

This README is only an overview. The full API reference is at [bchess.bloodpkgs.org](https://bchess.bloodpkgs.org/).

## Example

```blood
let game = bchess.Game.new(bchess.Position.initial())
for uci in ["f2f3", "e7e5", "g2g4"] {
    game.make(bchess.Move.from_uci(uci)?)?
}

let position = game.position()
let mate = bchess.Move.from_uci("d8h4")?
assert position.legal_moves().contains(mate)
assert position.to_san(mate)? == "Qh4#"

game.make(mate)?
assert game.result() == .Checkmate(.Black)
assert game.position().to_fen() == "rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3"

game.unmake()?
```

The function around this code needs `fails { bchess.InvalidNotation, bchess.IllegalMove, bchess.GameOver, NotFound }`.

Use `Position` for a single position, `Game` to also take moves back and detect repetition and `Pgn` to read, write and step through recorded games. `blood map --sig 'bchess.*'` lists the API, and `blood show bchess.GameResult` shows one type in full.

## Good to know

- **Draws:** stalemate, insufficient material, fivefold repetition and the 75-move rule end the game. Threefold repetition and the 50-move rule only allow a claim: see `can_claim_threefold_repetition` and `can_claim_fifty_move_rule`.
- **Insufficient material** does not cover blocked positions where neither side can ever win.
- **FEN** parsing is strict: all six fields, single spaces, castling rights in the order `KQkq`. The en passant square is kept only if the capture is legal.
- **SAN** is written exactly but read with common variants: a missing or wrong `+` or `#`, an unnecessary origin (`Ngf3`), a missing `x` or `=` and castling with zeros. Text that fits more than one legal move is rejected.
- **PGN** reading keeps the tags, moves and result of every game. It skips comments, variations and marks such as `!?`, so writing a game back loses them. One invalid game rejects the whole text and the error names the line. Text must be UTF-8, so convert older files first, which are often Latin-1.

## Tested

Legal moves match Stockfish's in 6,639 positions and perft matches published counts. Perft runs at 18 to 37 million positions per second on an Apple M4, depending on the position. Check it yourself with `blood run --release benches` (needs `stockfish` on the `PATH`).

To work on the library, run `blood check`, `blood lint`, `blood test` and `blood bench`.

## License

[MIT](LICENSE)
