# PC Compatibility Guide

## CPU and Motherboard Socket
A CPU must use the same socket as the motherboard. AMD AM5 CPUs (Ryzen 7000
and 9000 series) require an AM5 motherboard with chipsets such as B650, X670,
or X870. Intel LGA1700 CPUs (12th–14th generation) require an LGA1700
motherboard with chipsets such as B660, B760, Z690, or Z790. Matching sockets
is a hard requirement; the build will not POST otherwise.

## RAM Generation
DDR4 and DDR5 are not interchangeable. A motherboard designed for DDR5 will
not accept DDR4 modules, and vice versa. Check the motherboard's
`ram_generation` field before choosing memory. Modern AM5 boards are DDR5-only;
many LGA1700 boards ship in either DDR4 or DDR5 variants — the specific model
determines which one is required.

## GPU Clearance
Graphics card length must fit inside the case's maximum supported GPU length.
Typical mid-tower cases support GPUs up to 330–360mm. High-end triple-fan
models can exceed 320mm; small form-factor cases may cap at 250–300mm.
Always compare the GPU's `length_mm` against the case's `max_gpu_length_mm`.

## CPU Cooler Height
Tower air coolers are typically 150–165mm tall. The case's
`max_cooler_height_mm` must be greater than or equal to the cooler's height.
Liquid AIO coolers avoid the height constraint but require radiator mounting
space, which is measured differently and is not covered by this rule.

## Power Supply Wattage
The PSU's sustained wattage should meet or exceed the GPU vendor's
recommended PSU wattage. This recommendation accounts for the GPU, CPU, and
typical system draw under load, with a safety margin. A 650W PSU is adequate
for a mid-tier GPU around 160W TDP; a 750W or higher PSU is recommended for
high-end GPUs above 250W TDP.

## Motherboard Form Factor and Case Support
ATX cases generally accept ATX, Micro-ATX, and Mini-ITX motherboards.
Micro-ATX cases accept Micro-ATX and Mini-ITX. Mini-ITX cases accept only
Mini-ITX. Verify the case's `form_factor_support` before choosing a board.