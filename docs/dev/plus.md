# Double Dash Plus variant

The tested `DoubleDashPlus.iso` has disc ID `GM4E01` and a `main.dol` SHA-1 of
`3cd4cbfa6c9a7d4b95dd66028f14f26d23f6f304`. The supported retail DOL is
`e389e50357d4a5076ab3d38672204658f411123d`. These exact hashes select the
variant; an unrelated patch needs its own analysis.

The Plus DOL retains the retail sections and function addresses. It modifies code in
existing functions, adds a 16-byte code stub at `0x80004220` that returns to the
original function at `0x80221F94`, and adds a text section at `0x803E2300` of size
`0xFF2`. Executable functions in that section occupy `0x803E2300` through
`0x803E281B`; the rest is data. The additional function boundaries are in
`analysis/plus_symbols.txt`. The existing symbol map covers the changed retail code.

Its disc file table has 629 files versus the retail image's 166. In place of the
retail `Course`, `CourseName`, and `StaffGhosts` directories it has numbered sets
(`Cours0` through `Cours4`, etc.). The `Movie` directory is absent, so the retail
opening movie lookup reports a missing file. The runtime reads the selected disc's
file table and loads its DOL sections directly; no asset paths are baked into the
recompiler.

On Windows, the Plus build configured and compiled with 13,445 functions (11 more
than retail). A 45-second scripted headless run advanced 15,734 guest frames without
a failure. A hidden desktop run reached a rendered Grand Prix race by frame 8,000.
Individual added courses and modes, and their audio, still need play testing.

A completed race exposed indirect calls to `0x8015FE7C` and `0x8013FE90`,
interior labels in existing functions that the original function map did not
register as entries. The recompiler now accepts variant-specific mid-function
entries from `<main_recomp.dol>.entries`; the Plus fixup supplies both addresses
from `analysis/plus_entries.txt`. Replaying the recorded finish-line input with
those entries passed the former failure point and ran for another two minutes
without a fatal error.
