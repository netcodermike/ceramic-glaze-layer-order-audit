# Ceramic Glaze Layer Order Audit

Compare synthetic recorded stacking orders with planned decorative layers and flag absent or extra layers.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Supply the decorative layer tags in `plan` and each piece’s tag sequence in `pieces`. Each piece has a unique `id` and a `layers` array. Tags are case sensitive, allow repeats, and are limited to 256 occurrences per stack. Refer to the synthetic sample for a plan with two occurrences of `Mist`.

The audit counts missing and extra occurrences separately. It then compares the longest ordered match with the number of shared tag occurrences. The difference is `order_displaced`, the minimum number of shared occurrences excluded from the ordered match. A piece is exact when all tags match in sequence. The sample uses fictional labels for record-keeping.

## Report field `review_ids`

List pieces that differ from the planned layer order or quantities. Input files support UTF-8 with or without a byte order mark.
