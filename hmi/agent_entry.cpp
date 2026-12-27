// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
#include "framework.hpp"
#include <stdint.h>
#include <string.h>
#include <signal.h>
#include "agent_start.hpp"

namespace {
// The HMI owns this App just like Store. Only its configured factory starts
// the agent. Loading the library for discovery has no side effects.
bmw::PluginApp* create(bmw::IDispatcher& dispatcher,const char* name,
                       const bmw::Bundle& parameters,const bmw::Bundle& config) try {
    bmw::PluginApp* app=new bmw::PluginApp(dispatcher,
        bmw::BasicString<char>(name?name:"NpmManagerAgent"),1,0,
        bmw::RHMI_INTERFACE_VERSION_1,parameters,config);
    npmagent::startEnabledAgent();
    return app;
} catch (...) { return 0; }

void destroy(void* object) try {
    if(!object)return;
    void** methods=*reinterpret_cast<void***>(object);
    reinterpret_cast<void(*)(void*)>(methods[1])(object);
} catch (...) {}
}

extern "C" {
struct AgentEntry {
    uint16_t major,minor; const char *name,*vendor; uint32_t rhmi;
    bmw::PluginApp* (*create)(bmw::IDispatcher&,const char*,const bmw::Bundle&,const bmw::Bundle&);
    void (*release)(void*);
};
__attribute__((visibility("default"))) AgentEntry pluginAppInfo={1,0,"NBT Bluetooth","NBT-PM",1,&create,&destroy};
}
