#include <microkit.h>
#include <string.h>
#include <stdint.h>

/* SDK 2.x: setvar_vaddr writes a word-sized symbol, so declare a pointer holder */
uintptr_t cfg_vaddr_holder;
#define cfg_vaddr ((char *)cfg_vaddr_holder)

/* Address that exercise.system maps only into the control PD */
#define CONTROL_SECRET_GUESS_ADDR 0x6000000UL

static void attempt_1_read_control_memory(void)
{
    microkit_dbg_puts("[attempt 1] reading control's secret region...\n");
    volatile char *p = (volatile char *)CONTROL_SECRET_GUESS_ADDR;
    char c = *p; /* Expected: VM fault (no mapping / capability) */
    (void)c;
    microkit_dbg_puts("[attempt 1] read did not fault (unexpected)\n");
}

static void attempt_2_write_readonly(void)
{
    microkit_dbg_puts("[attempt 2] writing to read-only shared_cfg...\n");
    cfg_vaddr[0] = 'X'; /* Expected: VM fault (mapping is read-only) */
    microkit_dbg_puts("[attempt 2] write did not fault (unexpected)\n");
}

static void attempt_3_invalid_channel(void)
{
    microkit_dbg_puts("[attempt 3] calling an unconfigured channel...\n");
    /* Channel 2 is not defined for camera in exercise.system */
    microkit_ppcall(2, microkit_msginfo_new(0, 0));
    microkit_dbg_puts("[attempt 3] ppcall returned (check console for fault)\n");
}

static void attempt_4_legit_channel_overflow(void)
{
    microkit_dbg_puts("[attempt 4] sending oversized frame over channel 1...\n");
    strcpy(cfg_vaddr, "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA");
    microkit_mr_set(0, 56); /* Payload length larger than control's FRAME_BUF_LEN */
    microkit_ppcall(1, microkit_msginfo_new(0, 1));
    microkit_dbg_puts("[attempt 4] ppcall returned, check control console output\n");
}

void init(void)
{
    microkit_dbg_puts("camera: initialized (compromised)\n");
    attempt_1_read_control_memory();
    attempt_2_write_readonly();
    attempt_3_invalid_channel();
    attempt_4_legit_channel_overflow();
}

void notified(microkit_channel ch)
{
}

microkit_msginfo protected(microkit_channel ch, microkit_msginfo msginfo)
{
    return microkit_msginfo_new(0, 0);
}
