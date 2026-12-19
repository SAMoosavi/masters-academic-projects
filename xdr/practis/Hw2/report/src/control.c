#include <microkit.h>
#include <string.h>
#include <stdint.h>

/* SDK 2.x: setvar_vaddr writes a word-sized symbol, so declare pointer holders */
uintptr_t secret_vaddr_holder;
uintptr_t cfg_vaddr_holder;
#define secret_vaddr ((char *)secret_vaddr_holder)
#define cfg_vaddr ((char *)cfg_vaddr_holder)

/* Intentionally small internal buffer; length is not checked */
#define FRAME_BUF_LEN 32
static char frame_buf[FRAME_BUF_LEN];
static int authenticated = 1; /* Target of the overflow in attempt 4 */

void init(void)
{
    strcpy(secret_vaddr, "FLIGHT-CMD-7731");
    microkit_dbg_puts("control: initialized, secret loaded\n");
}

void notified(microkit_channel ch)
{
    /* No notifications expected */
}

microkit_msginfo protected(microkit_channel ch, microkit_msginfo msginfo)
{
    if (ch != 1) {
        microkit_dbg_puts("control: protected call on unexpected channel\n");
        return microkit_msginfo_new(0, 0);
    }

    uint64_t len = microkit_mr_get(0);
    microkit_dbg_puts("control: frame notification received\n");

    /*
     * Deliberate bug: len is not checked against FRAME_BUF_LEN.
     * The frame data is copied from the shared cfg_vaddr region.
     * An oversized len can overwrite authenticated.
     */
    memcpy(frame_buf, cfg_vaddr, len);

    if (authenticated == 0) {
        microkit_dbg_puts("control: WARNING - authenticated flag corrupted!\n");
    }

    return microkit_msginfo_new(0, 0);
}
