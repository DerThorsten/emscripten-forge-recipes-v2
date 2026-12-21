#!/bin/bash
# Build rustc + cargo + std (host, wasm32-unknown-emscripten, wasm64-unknown-emscripten)
# from the official rustc-nightly-src tarball and install them into $PREFIX.

set -euxo pipefail

export RUST_BACKTRACE=1

unset CC CXX AR RANLIB

export LD_LIBRARY_PATH="${PREFIX}/lib${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}"

# Map the conda platform onto a Rust host triple (this is a native build).
case "${target_platform}" in
  linux-64)    host_triple="x86_64-unknown-linux-gnu" ;;
  linux-aarch64) host_triple="aarch64-unknown-linux-gnu" ;;
  osx-64)      host_triple="x86_64-apple-darwin" ;;
  osx-arm64)   host_triple="aarch64-apple-darwin" ;;
  *)
    echo "Unsupported target platform: ${target_platform}" >&2
    exit 1
    ;;
esac

sed -e "s|@HOST_TRIPLE@|${host_triple}|g" \
    -e "s|@CPU_COUNT@|${CPU_COUNT}|g" \
    -e "s|@BUILD_PREFIX@|${BUILD_PREFIX}|g" \
    -e "s|@PREFIX@|${PREFIX}|g" \
    "${RECIPE_DIR}/bootstrap.toml.in" > bootstrap.toml

if [[ "${target_platform}" == osx-* ]]; then
  export "CFLAGS_${host_triple//-/_}=-isystem ${PREFIX}/include"
  export OPENSSL_DIR="${PREFIX}"
fi

# libc is patched in library/vendor (patches/0001; rust-src ships it, see
# below for -Zbuild-std). x.py builds the prebuilt
# std from vendor/, so the file is copied there. Cargo refuses a vendored
# crate whose files do not match .cargo-checksum.json: update both.
python - <<'EOF'
import hashlib, json, shutil
f = "src/unix/linux_like/emscripten/mod.rs"
shutil.copy("library/vendor/libc-0.2.191/" + f, "vendor/libc-0.2.191/" + f)
for p in ("library/vendor/libc-0.2.191/", "vendor/libc-0.2.191/"):
    c = json.load(open(p + ".cargo-checksum.json"))
    c["files"][f] = hashlib.sha256(open(p + f, "rb").read()).hexdigest()
    json.dump(c, open(p + ".cargo-checksum.json", "w"))
EOF

./x.py build --stage 2
./x.py install --stage 2 rustc cargo rust-src library/std

# -Zbuild-std (threaded flavor) takes std's dependencies from crates.io, not
# from rust-src's vendor folder: point libc at the patched copy there (the
# file ends in std's [patch.crates-io] table).
LIBRARY="${PREFIX}/lib/rustlib/src/rust/library"
tail -n 3 "${LIBRARY}/Cargo.toml" | grep -q "^windows-sys = "
echo "libc = { path = 'vendor/libc-0.2.191' }" >> "${LIBRARY}/Cargo.toml"

SYSROOT="$("${PREFIX}/bin/rustc" --print sysroot)"
GCC_LD_DIR="${SYSROOT}/lib/rustlib/${host_triple}/bin/gcc-ld"
mkdir -p "${GCC_LD_DIR}"
cp -a "${PREFIX}/bin/wasm-ld" "${GCC_LD_DIR}/wasm-ld"

# zz: runs after the compiler's activation (activate_z-emscripten-mt.sh sets
# EM_FORGE_THREADS, which activate.sh reads)
for TASK in "activate" "deactivate"; do
    mkdir -p "${PREFIX}/etc/conda/${TASK}.d"
    cp "${RECIPE_DIR}/${TASK}.sh" "${PREFIX}/etc/conda/${TASK}.d/${TASK}_zz-${PKG_NAME}.sh"
done
