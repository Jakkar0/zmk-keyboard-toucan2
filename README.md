# ZMK config for beekeeb Toucan2 Keyboard

[The beekeeb Toucan2 Keyboard](https://beekeeb.com/introducing-toucan2/) is a wireless split 42-key column‑stagger keyboard that a display and a trackpad, with an aggressive stagger on the pinky columns.

The changes to this fork are completely vibe coded, beware.

# Customizations

- **Keymap**: [config/toucan.keymap](config/toucan.keymap)
- **General configs**: [boards/shields/toucan/toucan_left.conf](boards/shields/toucan/toucan_left.conf) and [boards/shields/toucan/toucan_right.conf](boards/shields/toucan/toucan_right.conf)
- **Swipe shortcuts**: the `swipe_button_mapper` node in [boards/shields/toucan/toucan.dtsi](boards/shields/toucan/toucan.dtsi)
- **Invert scroll / trackpad settings**: the `tps43_trackpad` node in [boards/shields/toucan/toucan_right.overlay](boards/shields/toucan/toucan_right.overlay)

# Building locally

[.github/workflows/build.yml](.github/workflows/build.yml) delegates to the reusable
`zmkfirmware/zmk/.github/workflows/build-user-config.yml@v0.3` workflow, which runs `west`
inside the public `zmkfirmware/zmk-build-arm:stable` image. Nothing about that build needs
GitHub, so the same image and the same west commands can be run with rootless podman:

```sh
./scripts/build-local.sh            # every entry in build.yaml
./scripts/build-local.sh left       # just the toucan_left image
./scripts/build-local.sh --clean left
./scripts/build-local.sh --list     # what build.yaml defines
```

[build.yaml](build.yaml) stays the single source of truth: `scripts/build.py` reads it inside the
container and builds each entry exactly as the workflow matrix does (`west build -s zmk/app`,
`-S` for the snippet, `-DZMK_CONFIG`, `-DZMK_EXTRA_MODULES`, `-DSHIELD`, then the entry's
`cmake-args`), so a local build cannot drift from CI without editing build.yaml.

The west workspace and build output live in `~/.cache/zmk-toucan2` (override with
`ZMK_CACHE_DIR`) rather than in the checkout, which is why no `zephyr/`, `zmk/` or `.west/`
appears in the repo. The first run pulls the image and clones the whole workspace (allow ten to
fifteen minutes); every run after that refreshes it with an incremental `west update` (a few
seconds) and rebuilds only what changed, so a keymap edit is a matter of seconds to a minute per
target.

Results land in `~/.cache/zmk-toucan2/artifacts` as `*.uf2`: double-tap reset on the XIAO and
copy the matching file onto the `XIAO-SENSE` drive (the `settings_reset` image clears stored
settings if the halves stop pairing).

Notes:

- Since every run runs `west update`, a branch that moved upstream is picked up without extra
  flags. `--clean` deletes a target's build directory first, and `--list` shows what build.yaml
  defines.
- The image runs as root, which rootless podman maps to your user, so build output stays yours.
  Do not add `--userns=keep-id`. The wrapper passes `--security-opt label=disable` for SELinux
  hosts (Fedora).
- `ZMK_IMAGE=zmkfirmware/zmk-build-arm:3.5 ./scripts/build-local.sh` builds against the Zephyr
  3.5 toolchain that `config/west.yml` pins, rather than the 4.1 toolchain CI happens to use.

# License

The code in this repo is available under the MIT license.

The included shield nice_view_gem is modified from https://github.com/M165437/nice-view-gem licensed under the MIT License.

The linked trackpad module is based on https://github.com/geeksville/zmk_driver_azoteq

ZMK code snippets are taken from the ZMK documentation under the MIT license.

The bongo cat animation frames are taken from the ZMK bongo cat widget branch at
https://github.com/petejohanson/zmk/tree/display/bongo-cat-widget, Copyright (c) 2021 The ZMK
Contributors, licensed under the MIT License.

The embedded font QuinqueFive is designed by GGBotNet, licensed under under the SIL Open Font License, Version 1.1.
