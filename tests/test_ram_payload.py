"""Private RAM metadata policy; exact claim/content integration lives in test_store_install."""
from pathlib import Path
import subprocess,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
DRIVER=r'''
#include "../companion/owned_ram.hpp"
#include "store_install_pins.hpp"
#include <assert.h>
int main(int argc,char** argv){
    assert(argc==2 || argc==3);
    std::string root=argv[1],op(32,'a'),base=root+"/dev/shmem/npm-"+op+"-";
    npmcompanion::OwnedRam ram;
    for(unsigned i=0;i<9;++i){
        std::string name=npm::storeNames[i],data=argc==3?npm::read(root+"/"+name,1024*1024):"fixture";
        std::string hash=argc==3?npm::storeHashes[i]:npm::shaBytes(data);
        unsigned size=argc==3?npm::storeSizes[i]:unsigned(data.size());
        std::ostringstream count;count<<size;
        ram.file(base+name+".claim","NBTPM-PROBE-1 "+op+" "+hash+" "+count.str()+"\n",0600);
        ram.file(base+name,data,0600);
        assert(npm::verifiedRamPayload(root,op,name,hash,size)==data);
    }
    assert(ram.files.size()==18 && ram.clean());
    const char* invalid[]={"unknown.claim","nbtpm.claim.claim","../nbtpm","NpmManager_ALL_Images.zip.claim.extra"};
    for(unsigned i=0;i<4;i++){
        try{ram.file(base+invalid[i],"x",0600);return 3;}catch(const npm::Error&){}
    }
    assert(!npm::token(std::string(65,'a')));
    struct stat s;memset(&s,0,sizeof(s));s.st_mode=S_IFREG|0600;s.st_uid=geteuid();s.st_nlink=0;s.st_size=100;
    assert(npm::privateRamStat(s,100));s.st_nlink=1;assert(npm::privateRamStat(s,100));
    s.st_nlink=2;assert(npm::privateRamStat(s,100));
    struct stat opened=s;opened.st_nlink=3;assert(npm::sameRamStat(s,opened));
    opened.st_ino++;assert(!npm::sameRamStat(s,opened));s.st_nlink=1;
    s.st_mode=S_IFREG|0644;assert(!npm::privateRamStat(s,100));s.st_mode=S_IFREG|0600;
    s.st_uid=geteuid()+1;assert(!npm::privateRamStat(s,100));s.st_uid=geteuid();
    s.st_mode=S_IFLNK|0600;assert(!npm::privateRamStat(s,100));s.st_mode=S_IFCHR|0600;assert(!npm::privateRamStat(s,100));
    s.st_mode=S_IFREG|0600;assert(!npm::privateRamStat(s,99));assert(!npm::privateRamStat(s,0));assert(!npm::privateRamStat(s,2*1024*1024));
    try{npm::privateRamRead("/tmp/not-a-payload",100);return 2;}catch(const npm::Error&){}
    return 0;
}
'''
class RamPayloadTests(unittest.TestCase):
 def test_private_ram_metadata_reference_changes_and_path_scope(self):
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp);source=p/'ram.cpp';source.write_text(DRIVER);binary=p/'ram'
        subprocess.run(['g++','-std=c++98','-Wall','-Wextra','-Werror','-Wno-deprecated-declarations','-I',str(ROOT/'src'),str(source),'-lcrypto','-o',str(binary)],check=True)
        (p/'dev/shmem').mkdir(parents=True)
        subprocess.run([str(binary),str(p)],check=True)
        self.assertEqual(list((p/'dev/shmem').iterdir()),[])
        kit=ROOT/'build/ui-preview/manager.zip'
        if kit.is_file():
            import zipfile
            with zipfile.ZipFile(kit) as z:
                for name in z.namelist():
                    self.assertEqual(Path(name).name,name)
                    (p/name).write_bytes(z.read(name))
            subprocess.run([str(binary),str(p),'kit'],check=True)
            self.assertEqual(list((p/'dev/shmem').iterdir()),[])
if __name__=='__main__':unittest.main()
