# mod/ - BOTOR mod sources

The single BOTOR mod, modular inside. Nothing is here yet; gameplay work starts after M1.

Rules:
- Text first: LSX (not LSF) wherever the Toolkit can read it, stats `.txt`, Osiris goals, localisation XML. Text is what the registry checker can see.
- Binaries (textures, models, audio, level data) go through Git LFS; patterns are in `.gitattributes`.
- Built `.pak` files are never committed.
- Every stats entry, template or level defined here has a registry entry in `docs/registry/` whose `bg3_impl` is its resref.

The folder layout is fixed in M1.0, once the Toolkit's project layout for the pinned version is confirmed.
