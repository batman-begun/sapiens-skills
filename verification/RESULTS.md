# Local verification — 2026-12-07

- `python3 scripts/check_repo.py`: PASS (8 role paths, catalog entries, relative Markdown links, SVG XML). This is a local checker implementing a subset of UPR/1, not the upstream UPR CLI.
- SVG rendering via CairoSVG: PASS; initial four-panel preview visually inspected, execution icon refined to distinguish it from structured cognition.
- Social preview PNG: PASS, 1280×640.
- Asset SHA-256 and original screenshot byte equality: PASS.
- Independent critique, practice pilot, privacy/publication approval, upstream UPR CLI: NOT_RUN.
- No scientific or employment outcome verification; no remote action performed.

## GitHub bootstrap

- The private repository was created on 2026-12-07. Initial import uses the public-candidate archive with SHA-256 `46b48db8c7df6280c7f24d592b161a6fd1a04dc8861ea4747c86b4b4fc130fa4`.
- `python3 scripts/check_repo.py`: PASS on the import. Seven reconstructed media files match the sizes and SHA-256 values in the asset manifest. The local-only screenshot paths are absent from the import.

## 3D visualization

- `blender -b -t 12 --python-exit-code 1 --python visualization/build_scene.py`: PASS in Blender 4.3.2. Wrote the model and a visually inspected 1440 × 1000 JPEG.
- Clean Blender glTF reimport: PASS. Each of the four named layer groups has mesh children. Render-only cameras, lights and labels are absent from the GLB.
- `python3 scripts/check_repo.py` and `python3 -m py_compile visualization/build_scene.py`: PASS.
- This is a static local model. Rebuilding regenerates the two media files. For a bad published update, revert the visualization commit.

## Klein Explorer
- Blender 4.3.2 rebuilt the diorama and GLB; the binary has four named practice groups with children in addition to the display deck.
- The 1280 × 640 promotional card was generated with Pillow and visually reviewed.
- Repository structure and links were checked with `python3 scripts/check_repo.py`. Asset sizes and SHA-256 hashes were checked against the manifest.
- No participant practice outcomes measured.
