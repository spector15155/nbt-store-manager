// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
#ifndef NBTPM_AGENT_ENTRY_HPP
#define NBTPM_AGENT_ENTRY_HPP
namespace npm {
inline std::string agentEntryDir(const Layout& l){
    return l.plugins+"/NpmManagerAgent";
}
inline std::string agentEntryManifest(bool legacy=false){
    const std::string prefix="<?xml version=\"1.0\" encoding=\"utf-8\"?>\n"
        "<plugin><name>NpmManagerAgent</name><type>App</type><file>{pluginDir}/NpmManagerAgent</file>"
        "<config><autoStart>yes</autoStart>";
    const std::string connector="<dependencies><pluginAppConnector><type>Etch</type><id>212</id>"
        "<asyncCallbacks>yes</asyncCallbacks></pluginAppConnector></dependencies>";
    return prefix+(legacy?"":connector)+"</config></plugin>\n";
}
inline bool independentAgentEntry(const Layout& l,bool acceptLegacy=false){
    const std::string dir=agentEntryDir(l);
    if(!exists(dir))return false;
    path(dir);
    const std::string manifest=dir+"/NpmManagerAgent.manifest",lib=dir+"/libNpmManagerAgent.so";
    path(manifest);path(lib);
    struct stat a=regular(manifest,1024),b=regular(lib,262144);
    const std::string xml=read(manifest,1024);
    need(a.st_uid==geteuid() && b.st_uid==geteuid() && a.st_nlink==1 && b.st_nlink==1 &&
         !(a.st_mode&07022) && !(b.st_mode&07022) && (xml==agentEntryManifest() || (acceptLegacy && xml==agentEntryManifest(true))),
         "BT011","Unexpected Bluetooth startup module");
    return true;
}
}
#endif
