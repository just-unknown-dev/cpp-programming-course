# The course image: `justknown/cpp-course:1`

One Docker image for every compile and run in the course, so the commands and outputs in the videos are the ones you get.

```
docker build -t justknown/cpp-course:1 toolchain
```

(from the repo root). Then, in the folder with your code:

```
docker run --rm -it -v "$PWD:/work" justknown/cpp-course:1
```

For the debugger and sanitizer episodes add `--cap-add=SYS_PTRACE --security-opt seccomp=unconfined`: they let gdb, lldb and LeakSanitizer work inside the container.

## Inside

| Tool | Version |
|---|---|
| `g++` | GCC 16.2.0 with libstdc++ (the official `gcc:16.2.0-trixie` image, pinned by digest) |
| `clang++` | Clang 23.1.8 from apt.llvm.org, used with libc++ (`-stdlib=libc++`) so episodes can compare the two standard libraries |
| Build | CMake 3.31, Ninja 1.12 |
| Debuggers | gdb 16.3, lldb 23.1 |
| Tests | GoogleTest 1.16 |
| Also | clang-tidy, clang-format, lld, Python 3.13 (Debian 13 "trixie") |

The Dockerfile checks apt.llvm.org's signing key against its published fingerprint before trusting it.

## Smoke test

[`check/smoke.sh`](check/smoke.sh) tries both compilers and standard libraries, AddressSanitizer, UndefinedBehaviorSanitizer, LeakSanitizer and ThreadSanitizer, gdb, and CMake with GoogleTest. From the repo root:

```
docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work justknown/cpp-course:1 bash toolchain/check/smoke.sh
```

Its saved output is [`check/output.txt`](check/output.txt).
