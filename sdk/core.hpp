// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
#ifndef NBT_CORE_API_HPP
#define NBT_CORE_API_HPP
#include <string.h>
namespace nbtcore {
static const char executable[]="/fs/sda1/opt/nbtpm-bt/agent";
static const char features[]="core/1 inventory/1 plugin-control/1 nbtpkg/1";
inline bool localAction(const char* action){
    return !strcmp(action,"browse") || !strcmp(action,"plugin-load") ||
        !strcmp(action,"plugin-unload") || !strcmp(action,"plugin-autostart");
}
inline bool pluginAction(const char* action){
    return !strcmp(action,"auto-on") || !strcmp(action,"auto-off") ||
        !strcmp(action,"start") || !strcmp(action,"stop") || !strcmp(action,"enable") ||
        !strcmp(action,"disable") || !strcmp(action,"remove");
}
}
#endif
