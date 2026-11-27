---
id: L001
created: 2026-11-27
source: run-2026-11-26-p1-p5 (repair commit 07ffd5b9)
applies_to: ["**/git-trees*", "**/push*", "**/tree-assembly*"]
lesson: Never hand-match blob shas to paths from memory when assembling a git tree — build a size-verified sha↔path map first (sizes are unique per file) and verify with raw-content fetches, not presence.
---
