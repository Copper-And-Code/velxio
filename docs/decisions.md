# Decisions of the Copper and Code fork

Decisions taken in this fork, newest first, each with its date and its reason. Upstream Velxio has
no such file: this one is the fork's own.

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
