#ifndef BT360_GUIDE_H
#define BT360_GUIDE_H

#include <xtl.h>

#ifdef __cplusplus
extern "C" {
#endif

/* "Blue360 Music" row in the Xbox Guide and its music panel. Worker thread, after BtMusic_Init. */
VOID BtGuide_Init(VOID);

/* Worker thread: clears the anti-bootloop flag once the Guide has run 10 s with our row in it */
VOID BtGuide_TickPassive(VOID);

#ifdef __cplusplus
}
#endif

#endif /* BT360_GUIDE_H */
