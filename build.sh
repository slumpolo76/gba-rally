#!/bin/sh
# Requires clang, ld.lld, llvm-objcopy and python3 with numpy.
# Converted graphics and audio are in src/art.c and data/: the original sheets (assets_in/) are not needed.
# To regenerate them (with the originals) delete src/art.c or data/ (also needs Pillow, scipy, ffmpeg).
set -e
cd "$(dirname "$0")"; mkdir -p build; python3 tools/gen.py >/dev/null; python3 tools/gen_forest.py >/dev/null; python3 tools/gen_mountain.py >/dev/null; python3 tools/gen_lake.py >/dev/null; [ -f src/art.c ] || python3 tools/art.py
[ -f data/audio.s ] || python3 tools/audio.py
T="--target=arm-none-eabi -mcpu=arm7tdmi -Wno-misleading-indentation"
F="-ffreestanding -fno-builtin"
clang $T -c src/crt0.s -o build/crt0.o
clang $T -c src/texloop.s -o build/texloop.o
clang $T -c data/audio.s -o build/audio_data.o
clang $T $F -marm -O2 -ffunction-sections -c src/audio.c -o build/audio_rom.o
for f in tables art stage_desert stage_forest stage_mountain stage_lakeside; do clang $T $F -mthumb -O2 -c src/$f.c -o build/$f.o; done
clang $T $F -marm -Os -c src/race.c -o build/race_rom.o
clang $T $F -marm -O2 $BOTFLAG -c src/main.c -o build/main_rom.o
clang $T -marm -O2 -c src/runtime.c -o build/runtime.o
clang $T $F -marm -O3 -ffunction-sections -c src/raster.c -o build/raster_rom.o
OC=$(command -v llvm-objcopy || command -v llvm-objcopy-18)
R=""; for f in flat_poly fill_span tex_span draw_poly sea_row sprite glyph; do R="$R --rename-section .text.$f=.iwram.$f"; done
$OC $R build/raster_rom.o build/raster.o
$OC --rename-section .text=.iwram.race build/race_rom.o build/race.o
$OC --rename-section .text=.iwram.main build/main_rom.o build/main.o
$OC --rename-section .text.isr=.iwram.isr --rename-section .text.mix=.iwram.mix build/audio_rom.o build/audio.o
ld.lld -T src/gba.ld build/crt0.o build/main.o build/race.o build/tables.o build/stage_desert.o build/stage_forest.o build/stage_mountain.o build/stage_lakeside.o build/art.o build/runtime.o build/raster.o build/texloop.o build/audio.o build/audio_data.o -o build/rally.elf
$OC -O binary build/rally.elf gba_rally.gba
python3 tools/fix.py gba_rally.gba
ls -l gba_rally.gba
