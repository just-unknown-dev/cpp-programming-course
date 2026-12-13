# C++ Programming Course - Beginner to Advanced: the one image every compile and run in the course uses.
# Smoke test: check/smoke.sh, its saved output check/output.txt.
#
# Build:  docker build -t justknown/cpp-course:1 toolchain     (from the repo root)
# Run:    docker run --rm -it --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" justknown/cpp-course:1
#         (SYS_PTRACE and seccomp=unconfined let gdb, lldb and LeakSanitizer work inside the container)
#
# Inside: g++ = GCC 16.2.0 with libstdc++ (the official image); clang++ = Clang 23.1 (apt.llvm.org), used with libc++
# (-stdlib=libc++) so episodes can compare the two standard libraries; cmake 3.31, ninja 1.12, gdb 16.3, lldb 23,
# GoogleTest 1.16 (Debian 13 "trixie" packages). Each episode saves `g++ --version`, `clang++ --version` and the
# package versions in its code/TOOLCHAIN.txt.

# GCC 16.2.0 on Debian 13 (trixie), the official image, pinned by digest.
FROM gcc:16.2.0-trixie@sha256:ddbf0b2335b96f448abc6cbeec972da9b02a6ea9015b81445596d86bde4dcea2

ARG LLVM=23
# apt.llvm.org's signing key is trusted only if its fingerprint matches the published one.
ARG LLVM_KEY_FPR=6084F3CF814B57C1CF12EFD515CF4D18AF4F7421

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates curl gnupg; \
    curl -fsSL https://apt.llvm.org/llvm-snapshot.gpg.key -o /tmp/llvm.key; \
    gpg --show-keys --with-colons /tmp/llvm.key | grep -q "^fpr:::::::::${LLVM_KEY_FPR}:"; \
    gpg --dearmor -o /usr/share/keyrings/llvm.gpg /tmp/llvm.key; \
    echo "deb [signed-by=/usr/share/keyrings/llvm.gpg] https://apt.llvm.org/trixie/ llvm-toolchain-trixie-${LLVM} main" > /etc/apt/sources.list.d/llvm.list; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        clang-${LLVM} lld-${LLVM} lldb-${LLVM} libc++-${LLVM}-dev libc++abi-${LLVM}-dev libclang-rt-${LLVM}-dev \
        clang-tidy-${LLVM} clang-format-${LLVM} \
        cmake ninja-build gdb libgtest-dev; \
    for t in clang clang++ lld lldb clang-tidy clang-format; do ln -sf "/usr/bin/${t}-${LLVM}" "/usr/local/bin/${t}"; done; \
    rm -rf /var/lib/apt/lists/* /tmp/llvm.key

WORKDIR /work
