// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Standalone HMI entry. There is no UI, BMW constructor or dependency on Store.
#include <stdint.h>
#include <string.h>
#include <signal.h>
#include "agent_start.hpp"
namespace {
// HMI can load the configured App without creating a UI instance.
// Keep the factory as a second chance if the volume was not ready at load.
bool launched=false;
__attribute__((constructor)) void onModuleLoad(){
    launched=npmagent::startWithStore();
}
void* boot(void*,const char*,const void*,const void*){
    if(!launched)launched=npmagent::startWithStore();
    return 0;
}
void destroy(void*){}
}
extern "C" {
struct AgentEntry {
    uint16_t major,minor; const char *name,*vendor; uint32_t rhmi;
    void* (*create)(void*,const char*,const void*,const void*); void (*release)(void*);
};
__attribute__((visibility("default"))) AgentEntry pluginAppInfo={1,0,"NBT Bluetooth","NBT-PM",1,&boot,&destroy};
}
