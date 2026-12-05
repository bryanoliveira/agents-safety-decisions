# Evidence index

This directory holds the evidence files this paper's reproduction path reads, and
only those. The top-level `README.md` defines the pipeline and its commands.

This index is generated on every build from the same derivation that chooses what
ships: each row's reason is why the file is here.

| File | Why it ships |
|---|---|
| [`aiwild-census-protocol.md`](aiwild-census-protocol.md) | the census reading protocol: what each census record's fields mean |
| [`bib-venues.json`](bib-venues.json) | read by the reproduction path |
| [`concurrency-calibration.md`](concurrency-calibration.md) | the measured concurrency the model stages ran at |
| [`decisions.json`](decisions.json) | the decision index the prose cites by |
| [`facts.json`](facts.json) | the filed table --check compares against |
| [`process-record.json`](process-record.json) | the counts behind the process facts |
| [`read-quotes.json`](read-quotes.json) | the declared full-text quotations |
| [`screening5-reject-audit.md`](screening5-reject-audit.md) | the audit of the screening rejections |
| [`stage5-deduplication.md`](stage5-deduplication.md) | how the distinct-work counts were produced |
| [`stage6-taxonomy.md`](stage6-taxonomy.md) | how the decision map was induced |
| [`stage8-reading-protocol.md`](stage8-reading-protocol.md) | the stage-8 protocol the census extends |
| [`stage8-sampling-rule.md`](stage8-sampling-rule.md) | the sampling rule fixed before the stage-8 readings |
| [`stage8-unreachable.md`](stage8-unreachable.md) | the sampled works the open-access fetch could not reach |
