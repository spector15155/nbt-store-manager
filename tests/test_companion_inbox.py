"""Real private transfer files and production bounded framing; no Bluetooth/HU."""
from pathlib import Path
import subprocess,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
DRIVER=r'''
#include <unistd.h>
inline void fixtureSync(){}
#define sync fixtureSync
#include "companion/inbox.hpp"
#include <assert.h>
template<class F> void refuses(F f){bool rejected=false;try{f();}catch(const npm::Error&){rejected=true;}assert(rejected);}
int main(int argc,char** argv){
 assert(argc==2);npmcompanion::Inbox box(npm::Layout(argv[1]),std::string(32,'b'));
 npmcompanion::OfferData o;o.operation=std::string(32,'a');o.kind="store";o.app="NpmManager";o.version="0.1.5";o.size=6;o.digest=npm::shaBytes("abcdef");
 assert(box.begin(o)==0);assert(box.chunk(o,0,"abc")==3);assert(box.begin(o)==3);
 assert(box.chunk(o,0,"abc")==3);
 bool rejected=false;try{box.chunk(o,0,"xyz");}catch(const npm::Error&){rejected=true;}assert(rejected);
 rejected=false;try{box.chunk(o,4,"ef");}catch(const npm::Error&){rejected=true;}assert(rejected);
 rejected=false;try{box.verify(o);}catch(const npm::Error&){rejected=true;}assert(rejected);
 assert(box.chunk(o,3,"def")==6);box.verify(o);assert(box.state(o)=="verified\n");
 box.commitIntent(o);assert(box.state(o).find("unknown")==0);
 rejected=false;try{box.commitIntent(o);}catch(const npm::Error&){rejected=true;}assert(rejected);
 box.result(o,"complete\n");assert(box.state(o)=="complete\n");
 npmcompanion::OfferData changed=o;changed.digest=std::string(64,'f');
 rejected=false;try{box.begin(changed);}catch(const npm::Error&){rejected=true;}assert(rejected);
 npmcompanion::Frame frame;frame.type=npmcompanion::Status;frame.id=1;frame.data="abc";
 std::string wire=npmcompanion::encode(frame);assert(npmcompanion::header(wire.substr(0,20)).id==1);
 wire[16]=127;rejected=false;try{npmcompanion::header(wire.substr(0,20));}catch(const npm::Error&){rejected=true;}assert(rejected);
 npmcompanion::Writer writer;writer.text("hello");npmcompanion::Reader reader(writer.data);assert(reader.text(5)=="hello");reader.end();
 rejected=false;try{npmcompanion::Reader r(writer.data);r.text(4);}catch(const npm::Error&){rejected=true;}assert(rejected);
 std::string original=box.archive(o);
 // Reproduce an existing installation with all eight slots occupied.
 npmcompanion::OfferData legacy[8];
 for(unsigned i=0;i<8;++i){
    legacy[i]=o;legacy[i].operation[0]="01234567"[i];
    assert(box.begin(legacy[i])==0);box.chunk(legacy[i],0,"abcdef");box.commitIntent(legacy[i]);
 }
 for(unsigned i=0;i<8;++i)box.result(legacy[i],"complete\n");
 for(unsigned i=0;i<20;++i){
    npmcompanion::OfferData next=o;next.operation[0]="0123456789abcdef"[i%16];next.operation[1]=i<16?'1':'2';
    assert(box.begin(next)==0);box.chunk(next,0,"abcdef");box.commitIntent(next);
    box.result(next,i%2?"complete\n":"unknown\nInstaller error: test\n");
 }
 for(unsigned i=0;i<8;++i)assert(box.state(legacy[i])=="complete\n");
 assert(!npm::exists(original));assert(box.state(o)=="complete\n");
 rejected=false;try{box.begin(o);}catch(const npm::Error&){rejected=true;}assert(rejected);
 for(unsigned i=0;i<8;++i){
    npmcompanion::OfferData next=o;next.operation[1]='3';next.operation[0]="01234567"[i];
    assert(box.begin(next)==0);box.chunk(next,0,"abc");
    if(!i){box.chunk(next,3,"def");box.commitIntent(next);}
 }
 o.operation[1]='4';
 rejected=false;try{box.begin(o);}catch(const npm::Error&){rejected=true;}assert(rejected);
 o.operation[1]='3';o.operation[0]='0';assert(box.state(o).find("unknown")==0);
 o.operation[0]='1';assert(box.begin(o)==3);
 std::string archive=box.archive(o);assert(unlink(archive.c_str())==0);assert(symlink("/etc/passwd",archive.c_str())==0);
 rejected=false;try{box.offset(o);}catch(const npm::Error&){rejected=true;}assert(rejected);
 return 0;
}
'''
class CompanionInboxTests(unittest.TestCase):
 def test_resumption_verification_commit_latch_and_bounds(self):
  with tempfile.TemporaryDirectory() as temp:
   folder=Path(temp);root=folder/'hu';(root/'var/opt/nbtpm').mkdir(parents=True,mode=0o700)
   source=folder/'test.cpp';source.write_text(DRIVER);binary=folder/'test'
   subprocess.run(['g++','-std=c++98','-DNBTPM_HOST','-Wall','-Wextra','-Werror','-Wno-deprecated-declarations','-I',str(ROOT),str(source),'-lcrypto','-o',str(binary)],check=True)
   subprocess.run([str(binary),str(root)],check=True,timeout=15)
if __name__=='__main__':unittest.main()
