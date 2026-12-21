"""Compare std's libc crate with emscripten's C headers.

Writes a C and a Rust program that print the size and alignment of libc types
and the offset and size of struct fields, builds both for wasm32 and wasm64,
runs them in node and fails on any difference. Rust's `struct stat` once did
not match on wasm64 (nlink_t, blksize_t), so file sizes were read as 0.

usage: python libc_abi.py <work dir>
Field entries are "rustname" or "rustname=cname".
"""
import subprocess
import sys

TYPES = """off_t ino_t mode_t nlink_t blksize_t blkcnt_t time_t size_t ssize_t
dev_t uid_t gid_t pid_t clock_t suseconds_t useconds_t socklen_t nfds_t
fsblkcnt_t fsfilcnt_t rlim_t pthread_t pthread_key_t sa_family_t tcflag_t
speed_t cc_t key_t id_t clockid_t wchar_t c_long=long c_ulong=unsigned_long
in_port_t in_addr_t loff_t shmatt_t msgqnum_t msglen_t nl_item
sighandler_t""".split()

STRUCTS = [
    ("stat", "struct stat", "st_dev st_mode st_nlink st_uid st_gid st_rdev st_size st_blksize st_blocks "
     "st_atime=st_atim.tv_sec st_atime_nsec=st_atim.tv_nsec st_mtime=st_mtim.tv_sec "
     "st_mtime_nsec=st_mtim.tv_nsec st_ctime=st_ctim.tv_sec st_ctime_nsec=st_ctim.tv_nsec st_ino"),
    ("dirent", "struct dirent", "d_ino d_off d_reclen d_type d_name"),
    ("timespec", "struct timespec", "tv_sec tv_nsec"),
    ("timeval", "struct timeval", "tv_sec tv_usec"),
    ("itimerval", "struct itimerval", "it_interval it_value"),
    ("tm", "struct tm", "tm_sec tm_min tm_hour tm_mday tm_mon tm_year tm_wday tm_yday tm_isdst tm_gmtoff tm_zone"),
    ("tms", "struct tms", "tms_utime tms_stime tms_cutime tms_cstime"),
    ("utimbuf", "struct utimbuf", "actime modtime"),
    ("pollfd", "struct pollfd", "fd events revents"),
    ("epoll_event", "struct epoll_event", "events u64=data"),
    ("fd_set", "fd_set", ""),
    ("sockaddr", "struct sockaddr", "sa_family sa_data"),
    ("sockaddr_in", "struct sockaddr_in", "sin_family sin_port sin_addr sin_zero"),
    ("sockaddr_in6", "struct sockaddr_in6", "sin6_family sin6_port sin6_flowinfo sin6_addr sin6_scope_id"),
    ("sockaddr_un", "struct sockaddr_un", "sun_family sun_path"),
    ("sockaddr_storage", "struct sockaddr_storage", "ss_family"),
    ("sockaddr_ll", "struct sockaddr_ll", "sll_family sll_protocol sll_ifindex sll_hatype sll_pkttype sll_halen sll_addr"),
    ("in_addr", "struct in_addr", "s_addr"),
    ("in6_addr", "struct in6_addr", ""),
    ("ip_mreq", "struct ip_mreq", "imr_multiaddr imr_interface"),
    ("ip_mreqn", "struct ip_mreqn", "imr_multiaddr imr_address imr_ifindex"),
    ("ipv6_mreq", "struct ipv6_mreq", "ipv6mr_multiaddr ipv6mr_interface"),
    ("in6_pktinfo", "struct in6_pktinfo", "ipi6_addr ipi6_ifindex"),
    ("linger", "struct linger", "l_onoff l_linger"),
    ("iovec", "struct iovec", "iov_base iov_len"),
    ("msghdr", "struct msghdr", "msg_name msg_namelen msg_iov msg_iovlen msg_control msg_controllen msg_flags"),
    ("mmsghdr", "struct mmsghdr", "msg_hdr msg_len"),
    ("cmsghdr", "struct cmsghdr", "cmsg_len cmsg_level cmsg_type"),
    ("addrinfo", "struct addrinfo", "ai_flags ai_family ai_socktype ai_protocol ai_addrlen ai_addr ai_canonname ai_next"),
    ("hostent", "struct hostent", "h_name h_aliases h_addrtype h_length h_addr_list"),
    ("ifaddrs", "struct ifaddrs", "ifa_next ifa_name ifa_flags ifa_addr ifa_netmask ifa_ifu ifa_data"),
    ("if_nameindex", "struct if_nameindex", "if_index if_name"),
    ("arpreq", "struct arpreq", "arp_pa arp_ha arp_flags arp_netmask arp_dev"),
    ("statvfs", "struct statvfs", "f_bsize f_frsize f_blocks f_bfree f_bavail f_files f_ffree f_favail f_fsid f_flag f_namemax"),
    ("statfs", "struct statfs", "f_type f_bsize f_blocks f_bfree f_bavail f_files f_ffree f_fsid f_namelen f_frsize f_flags f_spare"),
    ("fsid_t", "fsid_t", ""),
    ("flock", "struct flock", "l_type l_whence l_start l_len l_pid"),
    ("termios", "struct termios", "c_iflag c_oflag c_cflag c_lflag c_line c_cc __c_ispeed __c_ospeed"),
    ("winsize", "struct winsize", "ws_row ws_col ws_xpixel ws_ypixel"),
    ("sigaction", "struct sigaction", "sa_sigaction=sa_handler sa_mask sa_flags sa_restorer"),
    ("sigset_t", "sigset_t", ""),
    ("siginfo_t", "siginfo_t", "si_signo si_errno si_code"),
    ("sigval", "union sigval", ""),
    ("sigevent", "struct sigevent", "sigev_value sigev_signo sigev_notify"),
    ("stack_t", "stack_t", "ss_sp ss_flags ss_size"),
    ("pthread_attr_t", "pthread_attr_t", ""),
    ("pthread_mutex_t", "pthread_mutex_t", ""),
    ("pthread_cond_t", "pthread_cond_t", ""),
    ("pthread_rwlock_t", "pthread_rwlock_t", ""),
    ("pthread_mutexattr_t", "pthread_mutexattr_t", ""),
    ("pthread_condattr_t", "pthread_condattr_t", ""),
    ("pthread_rwlockattr_t", "pthread_rwlockattr_t", ""),
    ("sem_t", "sem_t", ""),
    ("sched_param", "struct sched_param", "sched_priority"),
    ("cpu_set_t", "cpu_set_t", ""),
    ("rlimit", "struct rlimit", "rlim_cur rlim_max"),
    ("rusage", "struct rusage", "ru_utime ru_stime ru_maxrss ru_nivcsw"),
    ("utsname", "struct utsname", "sysname nodename release version machine domainname"),
    ("passwd", "struct passwd", "pw_name pw_passwd pw_uid pw_gid pw_gecos pw_dir pw_shell"),
    ("group", "struct group", "gr_name gr_passwd gr_gid gr_mem"),
    ("spwd", "struct spwd", "sp_namp sp_pwdp sp_lstchg sp_min sp_max sp_warn sp_inact sp_expire sp_flag"),
    ("glob_t", "glob_t", "gl_pathc gl_pathv gl_offs gl_flags=__dummy1"),
    ("Dl_info", "Dl_info", "dli_fname dli_fbase dli_sname dli_saddr"),
    ("lconv", "struct lconv", "decimal_point int_n_sign_posn"),
    ("ipc_perm", "struct ipc_perm", "__ipc_perm_key uid gid cuid cgid mode __seq=__ipc_perm_seq"),
    ("shmid_ds", "struct shmid_ds", "shm_perm shm_segsz shm_atime shm_dtime shm_ctime shm_cpid shm_lpid shm_nattch"),
    ("msqid_ds", "struct msqid_ds", "msg_perm msg_stime msg_rtime msg_ctime __msg_cbytes msg_qnum msg_qbytes msg_lspid msg_lrpid"),
    ("mq_attr", "struct mq_attr", "mq_flags mq_maxmsg mq_msgsize mq_curmsgs"),
    ("sysinfo", "struct sysinfo", "uptime loads totalram freeram sharedram bufferram totalswap freeswap procs totalhigh freehigh mem_unit"),
    ("max_align_t", "max_align_t", ""),
]

HEADERS = """stdio stddef signal time utime poll dirent fcntl termios pthread semaphore
sched glob langinfo dlfcn pwd grp shadow netdb mqueue unistd locale ifaddrs
sys/stat sys/statvfs sys/statfs sys/socket sys/un sys/uio sys/time sys/times
sys/resource sys/utsname sys/ioctl sys/epoll sys/select sys/ipc sys/shm
sys/msg sys/sysinfo sys/types netinet/in net/if net/if_arp netpacket/packet""".split()


def split(f):
    return f.split("=", 1) if "=" in f else (f, f)


def gen_c():
    out = ["#define _GNU_SOURCE"] + [f"#include <{h}.h>" for h in HEADERS]
    out.append("int main(void) {")
    for t in TYPES:
        r, c = split(t)
        c = c.replace("_", " ") if c == "unsigned_long" else c
        out.append(f'  printf("type {r} %zu %zu\\n", sizeof({c}), _Alignof({c}));')
    for r, c, fields in STRUCTS:
        out.append(f'  printf("struct {r} %zu %zu\\n", sizeof({c}), _Alignof({c}));')
        for f in fields.split():
            rf, cf = split(f)
            out.append(f'  printf("field {r}.{rf} %zu %zu\\n", offsetof({c}, {cf}), sizeof((({c}*)0)->{cf}));')
    out.append("  return 0;\n}")
    return "\n".join(out) + "\n"


def gen_rs():
    out = ["#![feature(rustc_private)]", "#![allow(deprecated)]", "extern crate libc;",
           "use std::mem::{size_of, align_of, offset_of, size_of_val, zeroed};",
           "fn main() {"]
    for t in TYPES:
        r, _ = split(t)
        out.append(f'  println!("type {r} {{}} {{}}", size_of::<libc::{r}>(), align_of::<libc::{r}>());')
    for r, _, fields in STRUCTS:
        out.append("  {")
        out.append(f'    println!("struct {r} {{}} {{}}", size_of::<libc::{r}>(), align_of::<libc::{r}>());')
        if fields:
            out.append(f"    let v: libc::{r} = unsafe {{ zeroed() }};")
        for f in fields.split():
            rf, _ = split(f)
            out.append(f'    println!("field {r}.{rf} {{}} {{}}", offset_of!(libc::{r}, {rf}), size_of_val(&v.{rf}));')
        out.append("  }")
    out.append("}")
    return "\n".join(out) + "\n"


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def lines(out):
    return {l.split()[1]: l.split()[2:] for l in out.splitlines() if l.strip()}


d = sys.argv[1]
open(f"{d}/abi.c", "w").write(gen_c())
open(f"{d}/abi.rs", "w").write(gen_rs())
bad = 0
for bits, cflags in (("32", []), ("64", ["-sMEMORY64=1"])):
    run(["emcc", *cflags, f"{d}/abi.c", "-o", f"{d}/abi_c{bits}.js"])
    run(["rustc", "--target", f"wasm{bits}-unknown-emscripten", "-Cpanic=abort",
         f"{d}/abi.rs", "-o", f"{d}/abi_rs{bits}.js"])
    c = lines(run(["node", f"{d}/abi_c{bits}.js"]))
    rs = lines(run(["node", f"{d}/abi_rs{bits}.js"]))
    for k in c:
        if c[k] != rs.get(k):
            bad += 1
            print(f"wasm{bits} {k}: C {' '.join(c[k])}, Rust {' '.join(rs.get(k, ['-']))}")
    print(f"wasm{bits}: {len(c)} sizes and offsets compared")
sys.exit(1 if bad else 0)
