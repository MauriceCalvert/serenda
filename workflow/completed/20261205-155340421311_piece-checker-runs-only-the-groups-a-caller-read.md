## 2026-12-05 (15:53) — Piece checker runs only the groups a caller reads

Weave gate read 7 hard kinds from the full 30-kind check (12,660 check_piece calls, 132 of 200 s on fugue Bb 6217 tour_de_force). check_piece(kinds=) runs only groups declaring those kinds (piece_checker_groups.py); 10.4 -> 4.9 ms per gate call; sinfonia 4476 notes identical. Remaining cost: the 7 needed groups.
