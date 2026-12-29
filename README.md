# timy
Simple console clock/timer

Choose a clock size with `--size S`, `--size M` or `--size L`. For example,
`timy --size S` shows a compact clock and `timy -m -l --size M` shows
medium clocks for your configured time zones, refreshed every minute.

Without `--size`, a single clock is large and `-m` shows small clocks side
by side. With an explicit size, `-m` starts another row when the next clock
won't fit. Each clock needs at least 26, 34 or 50 columns respectively
with the default horizontal stretch.
