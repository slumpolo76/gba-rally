ENTRY(_start)
MEMORY { rom : ORIGIN = 0x08000000, LENGTH = 32M
         iwram : ORIGIN = 0x03000000, LENGTH = 31K }
SECTIONS {
  .text : { KEEP(*(.header)) *(.text*) *(.rodata*) . = ALIGN(4); } > rom
  .iwram : { __iwram_start = .; *(.iwram*) *(.data*) . = ALIGN(4); __iwram_end = .; } > iwram AT> rom
  __iwram_lma = LOADADDR(.iwram);
  .bss (NOLOAD) : { __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; } > iwram
  ASSERT(__bss_end <= 0x03007700, "IWRAM piena: lo stack non ci sta")
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.attributes) *(.comment) }
}
