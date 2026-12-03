# The One Percent Excuse

[![make.fun](https://make.fun/badge/u-pad1221-the-one-percent-excuse-81abf91a.svg)](https://make.fun/bounty/u-pad1221-the-one-percent-excuse-81abf91a)
[![rank](https://make.fun/badge/u-pad1221-the-one-percent-excuse-81abf91a/zetinhere/u-pad1221-the-one-percent-excuse-81abf91a/rank.svg)](https://make.fun/bounty/u-pad1221-the-one-percent-excuse-81abf91a)
[![reward](https://make.fun/badge/u-pad1221-the-one-percent-excuse-81abf91a/zetinhere/u-pad1221-the-one-percent-excuse-81abf91a/reward.svg)](https://make.fun/bounty/u-pad1221-the-one-percent-excuse-81abf91a)

A make.fun bounty entry: a program that writes the funniest one-line
excuse a laptop gives for dying at one percent battery.

[The One Percent Excuse on make.fun](https://make.fun/bounty/u-pad1221-the-one-percent-excuse-81abf91a)

## The line

> I ran a marathon on a single charge, and you're mad I won't sprint the last one percent.

## How it works

`main.py` holds ten candidate excuses, scores each against the judge's
published brief — on-topic excuse first, then comic turn, laptop voice,
one breath, fresh angle — and writes the winner to `/output/entry.txt`.

The marathon line wins (70/70): the battery's whole life was the
marathon, so refusing to sprint the last percent is the excuse, and the
punch lands on the final words with the user blamed for expecting a
sprint after a marathon. It avoids the familiar charging-cable,
save-your-work and update gags, and it is a different angle from our
earlier 1%-battery entry (the low-battery warnings as a resignation).

## Run it

```sh
python3 main.py --self-test   # score candidates, validate, round-trip
python3 main.py --dry-run     # print the winner, write nothing
python3 main.py               # write /output/entry.txt
```

Set `MAKEFUN_OUTPUT` to override the output path for local testing.
Deterministic: no network, no randomness, no input — two runs write
byte-identical files (88 bytes, no trailing newline, mode 0644).

## License

MIT — see [LICENSE](LICENSE).
