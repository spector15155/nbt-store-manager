// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
#ifndef NBTPM_OWNED_RAM_HPP
#define NBTPM_OWNED_RAM_HPP
#include "../src/ram_payload.hpp"
namespace npmcompanion {
struct OwnedRam {
    struct File {std::string path;dev_t device;ino_t inode;};std::vector<File> files;
    int create(const std::string& path,mode_t mode){
        const std::string folder=npm::parent(path);
        if(folder.size()>=10 && folder.substr(folder.size()-10)=="/dev/shmem" &&
           path.compare(path.rfind('/')+1,4,"npm-")==0)npm::validateInstallerRamPath(path);
        else npm::path(path);
        int fd=open(path.c_str(),O_WRONLY|O_CREAT|O_EXCL,mode);npm::need(fd>=0,"BT009","Cannot reserve private installer RAM");struct stat s;
        if(fstat(fd,&s)!=0){close(fd);struct stat named;if(lstat(path.c_str(),&named)==0 && S_ISREG(named.st_mode) && named.st_uid==geteuid()){File record;record.path=path;record.device=named.st_dev;record.inode=named.st_ino;files.push_back(record);}throw npm::Error("BT009","Cannot verify reserved RAM identity");}
        File record;record.path=path;record.device=s.st_dev;record.inode=s.st_ino;files.push_back(record);
        if(!npm::setMetadata(fd,mode,geteuid(),getegid())){close(fd);throw npm::Error("BT009","Cannot verify reserved RAM metadata");}
        return fd;
    }
    static void writeAll(int fd,const void* data,unsigned size){unsigned done=0;while(done<size){ssize_t n=::write(fd,(const char*)data+done,size-done);if(n<0 && errno==EINTR)continue;npm::need(n>0,"BT009","RAM write failed");done+=unsigned(n);}}
    void file(const std::string& path,const std::string& data,mode_t mode){int fd=create(path,mode);try{writeAll(fd,data.data(),unsigned(data.size()));}catch(...){close(fd);throw;}npm::need(close(fd)==0,"BT009","RAM close failed");}
    bool clean(){
        std::vector<File> remaining;
        for(size_t i=0;i<files.size();++i){
            struct stat s;
            if(lstat(files[i].path.c_str(),&s)!=0){if(errno!=ENOENT)remaining.push_back(files[i]);continue;}
            if(s.st_dev!=files[i].device || s.st_ino!=files[i].inode || s.st_uid!=geteuid()){remaining.push_back(files[i]);continue;}
            if(unlink(files[i].path.c_str())!=0 && errno!=ENOENT)remaining.push_back(files[i]);
        }
        files.swap(remaining);return files.empty();
    }
    void reportRemaining(const char* state)const{
        for(size_t i=0;i<files.size();++i)fprintf(stderr,"NBTPM-BT-RAM-RETAINED state=%s path=%s device=%llu inode=%llu\n",state,
            files[i].path.c_str(),(unsigned long long)files[i].device,(unsigned long long)files[i].inode);
    }
};
}
#endif
