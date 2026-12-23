#include <cstdio>

int main(int argc, char** argv) {
    if (argc < 2) return 1;
    std::FILE* in = std::fopen(argv[1], "r");
    if (in == nullptr) {
        std::perror(argv[1]);
        return 1;
    }
    int lines = 0;
    int c = 0;
    while ((c = std::getc(in)) != EOF) {
        if (c == '\n') ++lines;
    }
    std::fclose(in);
    std::printf("%d lines\n", lines);
}
