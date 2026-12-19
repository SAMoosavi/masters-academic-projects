MICROKIT_SDK ?= /tmp/opencode/sel4/microkit-sdk-2.4.0
MICROKIT_BOARD ?= qemu_virt_aarch64
MICROKIT_CONFIG ?= debug
BUILD_DIR ?= build
BOARD_DIR := $(MICROKIT_SDK)/board/$(MICROKIT_BOARD)/$(MICROKIT_CONFIG)

CC := aarch64-linux-gnu-gcc
LD := aarch64-linux-gnu-ld
MICROKIT_TOOL ?= $(MICROKIT_SDK)/bin/microkit

CFLAGS := -nostdlib -ffreestanding -g -O0 -Wall -Wno-unused-function -mstrict-align -I$(BOARD_DIR)/include
LDFLAGS := -L$(BOARD_DIR)/lib
LIBS := -lmicrokit -Tmicrokit.ld

all: $(BUILD_DIR)/loader.img

$(BUILD_DIR)/%.o: %.c Makefile
	$(CC) -c $(CFLAGS) $< -o $@

$(BUILD_DIR)/camera.elf: $(BUILD_DIR)/camera.o $(BUILD_DIR)/shim.o
	$(LD) $(LDFLAGS) $^ $(LIBS) -o $@

$(BUILD_DIR)/control.elf: $(BUILD_DIR)/control.o $(BUILD_DIR)/shim.o
	$(LD) $(LDFLAGS) $^ $(LIBS) -o $@

$(BUILD_DIR)/loader.img $(BUILD_DIR)/report.txt: $(BUILD_DIR)/camera.elf $(BUILD_DIR)/control.elf exercise.system
	$(MICROKIT_TOOL) exercise.system --search-path $(BUILD_DIR) --board $(MICROKIT_BOARD) --config $(MICROKIT_CONFIG) -o $(BUILD_DIR)/loader.img -r $(BUILD_DIR)/report.txt

simulate: $(BUILD_DIR)/loader.img
	qemu-system-aarch64 -machine virt,virtualization=on -cpu cortex-a53 -m 1G -nographic -serial mon:stdio -kernel $(BUILD_DIR)/loader.img
