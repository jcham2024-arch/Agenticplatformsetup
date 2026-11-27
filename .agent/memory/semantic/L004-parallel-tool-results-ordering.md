---
id: L004
created: 2026-11-27
source: run-2026-11-26-p1-p5 (sha-rotation root cause)
applies_to: ["**/git-trees*", "**/batch*", "**/parallel*"]
lesson: Parallel tool-call results may not return in call order — never map result N to call N when the pairing matters; use a content-derived discriminator (size, sha) or run the calls sequentially.
---
