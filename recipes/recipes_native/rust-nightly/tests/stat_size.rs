// std::fs::metadata() must read the size emscripten's stat() wrote. With a
// libc `struct stat` that does not match emscripten's, len() was 0 on wasm64.
fn main() {
    std::fs::write("/tmp/stat_size.txt", b"hello").unwrap();
    let len = std::fs::metadata("/tmp/stat_size.txt").unwrap().len();
    println!("metadata().len() = {len}");
    if len != 5 {
        std::process::exit(1);
    }
}
