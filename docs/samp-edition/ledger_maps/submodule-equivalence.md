# MAP: re-imported submodules

The old `thebcd69/bcd-*` submodule remotes no longer resolve. Compared mode, blob hash and path of
`git ls-tree -r 95e27c0a:<name>` (files vendored from the old pins) with `git ls-tree -r HEAD` in each
current submodule.

| submodule | old pin | current pin | files | differing |
|---|---|---|---|---|
| FEX | c2c6997d | a0ee5272 | 20919 | 0 |
| wine | c6059890 | 72ce7c97 | 10958 | 0 |
| dxmt | 55cecd98 | 0932063f | 568 | 0 |
| madeira-dock | f3e7b024 | 509aabf0 | 44 | 0 |

Limit: this assumes `95e27c0a` vendored the old pins completely. Spot check of FEX fmt, xxhash, rpmalloc,
unordered_dense, range-v3, tracy, jemalloc_glibc against willfaust/FEX `1dc6ed49` pins: no missing source
files (range-v3 lacks only the `doc/gh-pages` link).

`git submodule update --init --force --depth=1 --recursive --jobs 8`: rc 0, 4 of 4 checked out (Linux).
