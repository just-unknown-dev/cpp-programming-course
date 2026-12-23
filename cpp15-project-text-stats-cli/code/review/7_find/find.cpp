#include <fstream>
#include <print>
#include <string>

// find WORD FILE...: prints every line that contains WORD.
// Exit code: 0 if there was one, 1 if not, 2 for a mistake.
int main(int argc, char* argv[]) {
    if (argc < 3) {
        std::println(stderr, "usage: find <word> <file>...");
        return 2;
    }
    const std::string wanted = argv[1];
    bool found = false;
    for (int i = 2; i < argc; ++i) {
        std::ifstream in{argv[i]};
        if (!in) {
            std::println(stderr, "can't open {}", argv[i]);
            return 2;
        }
        std::string line;
        for (int number = 1; std::getline(in, line); ++number) {
            if (line.find(wanted) == std::string::npos) continue;
            std::println("{}:{}: {}", argv[i], number, line);
            found = true;
        }
    }
    return found ? 0 : 1;
}
