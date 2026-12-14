# MANIFEST

Public release of study M3-13: SCOTUS overruling phrase-rule detector (pre-registered test). Copyright © 2026 Zachary Marvin.
Code: MIT (`LICENSE`). Paper: CC BY 4.0 (`LICENSE-paper`). Every shipped file's sha256 is in `SHA256SUMS`.

## Provenance

| Item | Value |
|---|---|
| Source tree | the lab's `projects/m3_13/` (paper in `paper/`, reproducibility bundle in `release_bundle/`) |
| Paper PDF (`paper/PAPER.pdf`, 21 pages) | `6da02a4be29b66208a9621eff7d6782314f64e694d5490750fc2d082acb81b70` |
| Paper source (`paper/PAPER.md`) | `842cea83e2eec25012b350e2fe21ca54c9154ae47202687912b501638a76d6e0` |
| Original lab bundle manifest (`release_bundle/SHA256SUMS`) | `cfaaca0cb5524f001807608789a7376cae004dcae3d9a44d895b88c371f28d68` |
| `repro-bundle/` | the lab bundle, byte-identical |

## Differences from the lab tree

1. `repro-bundle/` is the lab's `release_bundle/` directory (renamed).
2. `paper/SHA256SUMS` is shipped as `paper/SHA256SUMS.lab-original` because it also lists files that are not shipped; use the root `SHA256SUMS`.
3. Not shipped (85 files, sha256 and reason in `NOT_SHIPPED.tsv`): build intermediates (`PAPER.aux`, `PAPER.log`), the superseded v1 draft of the paper, and the saved third-party web pages of the citation check.
4. Added by the release: `README.md`, `LICENSE`, `LICENSE-paper`, `NOTICE`, `CITATION.cff`, `MANIFEST.md`, `NOT_SHIPPED.tsv`, `SHA256SUMS`, `.gitignore`, `scripts/quickstart.sh`.


## Paper PDF note

The paper's front matter still carries the lab's internal banner ("INTERNAL PREPRINT DRAFT ... Code licence: TBD"). It is the reviewed, hash-locked text and was not edited. The banner is superseded by the author's release on 14 December 2026 under the licences above.
