# Decisions of the Copper and Code fork

Decisions taken in this fork, newest first, each with its date and its reason. Upstream Velxio has
no such file: this one is the fork's own.

## 2027-01-01: the ESP32 libraries are those of `velxio-2027.01.01`

`scripts/prebuilt.lock` moves from `velxio-2026.12.08` to `velxio-2027.01.01` of
Copper-And-Code/qemu-picsimlab, which contains lcgamboa/qemu up to `1d913c12dc` (2026-12-10). What
changes for the boards here:

- **ESP32:** GPIO32 and GPIO33 work as outputs, and deep sleep wakes by the timer or by a pad.
- **ESP32, both cores in use:** a program that changes the speed of the CPU keeps its timers. With the
  old library one that did it all the time lost 20 to 28 timer matches (CCOMPARE) in 2000 and then
  stopped.
- **ESP32-C3:** SPI2 works for programs that poll it, such as an SD card.

The ROM images and their notices are the same files as before.

## 2026-12-31: the VELXIO firmwares are those of v0.1.20

`scripts/prebuilt.lock` moves the three firmwares of the panel boards from `velxio-2026.11.26` to
`velxio-2026.12.31` of Copper-And-Code/copper-and-code-mcu-boards. The old ones came from its
branch `velxio`, at `92363ea` (2026-11-26). The three `VELXIO` variants have since been in `main`
too, so the new ones are built there, at `2d30b65`, and the simulator runs the same drivers as the
boards. That commit is v0.1.20: the files have `v0.1.19-4-g2d30b65` in their names because they were
built before the tag was made. What that brings: LVGL 9.6 through omnipython-lvgl 9.6.4 (it was
9.5), MicroPython 1.29 with a fix of its garbage collector (`gc_realloc`), a Ctrl-C that the display
driver no longer loses, and on the ESP32-4848S040 a screen that goes on after a full schedule queue.

The ELF of the STM32H743 Core is now stripped of its debug information: 2 MB instead of 15. Renode
runs the same code. Whoever debugs it builds the variant and uses the ELF of the build.

## 2026-12-31: upstream merged up to `8aca695c`, without its CLA workflow

The branch now contains upstream's `master` at `8aca695c9b6496cf83a80cd4e9668f2588b2cd52`
(2026-12-31), 633 commits after the previous merge base, `8de13642` (2026-11-25). Where both sides
had changed the same lines, the rule was upstream's version plus the fork's additions: the three
panel boards, the STM32H7 bridge, the World and the recorder.

Left out: `.github/workflows/cla.yml`, new in upstream. It asks whoever opens a pull request to
sign upstream's contributor agreement, and keeps the signatures on a branch of the repository it
runs in. In this fork it would ask for signatures to an agreement that is not the fork's to
collect. It is the same case as QEMU's `lockdown.yml`, removed from the fork's qemu-rp2040-pico on
2026-12-08: a workflow that speaks for the upstream project. If a later merge brings it back, or
stops on it, leave it out again.

Different from upstream on purpose:

- **Pins of the STM32H743 Core.** Upstream now takes the ports A to I in STM32 pin names. The
  lane of this board takes A to H, so `boardPinToNumber` still answers `null` for its port I.
- **"Upload firmware".** The STM32H743 Core and the RP2350-Touch-LCD-4 boot the firmware that the
  server has, so they take no file, as the Raspberry Pi boards do. Upstream's test of that list
  says so for them. The ESP32-4848S040 takes the files of an ESP32-S3.
- **QEMU.** Upstream's image downloads its own QEMU libraries, revision 1.2.12. The fork keeps the
  ones of `scripts/prebuilt.lock`, which do not have what upstream's file notes for 1.2.11 and
  1.2.12: ADC readings through each chip's attenuation and calibration, and the LEDC duty as
  value / 2^N. The worker takes both forms of the duty.

The README below the divider is upstream's at the new commit. The check of 2026-12-08 becomes:

```bash
n=$(grep -n '^> upstream that this branch contains\.$' README.md | cut -d: -f1)
tail -n +$((n + 2)) README.md | cmp - <(git show 8aca695c9b6496cf83a80cd4e9668f2588b2cd52:README.md)
```

## 2026-12-08: the ESP32 libraries of the lock come from a release that carries the ROM notices

`scripts/prebuilt.lock` moves from `velxio-2026.11.27c` to `velxio-2026.12.08` of
Copper-And-Code/qemu-picsimlab. The libraries are built from the same sources: no source file
changed between the two tags. What changed is the archive, which now has, next to the four ESP32
boot ROM images, Espressif's copyright notice for them, what Espressif states of their licence and
the notices of the third-party software inside them (`ESP32-ROMS*`). The archives of the four
releases of November (`velxio-2026.11.26`, `velxio-2026.11.27`, `velxio-2026.11.27b`,
`velxio-2026.11.27c`) have the images without the notices; the lock no longer names any of them.

`scripts/fetch-prebuilt.sh` puts the notices in `prebuilt/qemu/` with the images, and
`Dockerfile.standalone` copies that folder whole into the image. The fork's image workflow
(`docker-fork.yml`) runs the script before the build, so the fork's image has the notices next to
the images. `Dockerfile.standalone` also keeps upstream's two other sources, used for each file
that `prebuilt/qemu/` lacks: `QEMU_RELEASE_URL`, and velxio.dev with a licence key. Those
download the two libraries and the four images file by file, and no notice: an image built that
way has the images without the notices. Those two paths are left as upstream has them.

## 2026-12-08: the README keeps upstream's whole, below a divider

The README carried the fork's notes inside upstream's text: upstream's title, badges, sponsor table
and partner links stood under the fork's name, with the fork's block between two of them. Now the
fork's notes come first, under a title of their own, and upstream's README follows a divider that
names the commit it is copied from: `8de13642` (2026-11-25), the merge base of `stm32h7-renode` and
upstream's `master`.

Nothing of upstream's text was removed or changed, its funding and partner links included: what
the fork's page does with them is the owner's to decide.

Check, to repeat whenever the README changes (it prints nothing when the two are the same; the
commit is in the history of this branch, and a shallow clone that stops short of it has to fetch
it first):

```bash
n=$(grep -n '^> upstream that this branch contains\.$' README.md | cut -d: -f1)
tail -n +$((n + 2)) README.md | cmp - <(git show 8de136422d8382b397f40777476ce2091136627f:README.md)
```

When upstream is merged again, put its README below the divider as it is, and update the commit
that the divider names.

## 2026-12-08: a note after the quote in the Phase 1 brief, and the quote as it was

`docs/STM32H7_PHASE1_BRIEF.md` quotes the owner's words at the start of the work, with a link to
`Copper-And-Code/lv_micropython`, a repository that is no longer public. The brief is a record: the
quote stays as written, dead link included, and a dated note after it says where that code can be
read today. The note is in Italian, as the document is.
