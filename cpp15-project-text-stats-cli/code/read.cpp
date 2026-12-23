#include <fstream>
#include <print>
#include <string>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::println(stderr, "usage: read <file>");
        return 1;
    }
    std::ifstream in{argv[1]};
    if (!in) {
        std::println(stderr, "can't open {}", argv[1]);
        return 1;
    }
    int number = 0;
    std::string line;
    while (std::getline(in, line)) {
        std::println("{:2}  {}", ++number, line);
    }
}
