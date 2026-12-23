// Writes a big text to the screen: lines picked at random from the given stories, with a made-up name in every line
// (three syllables, so there are thousands of different ones). A fixed seed: the same file every time.
//   ./make_big stories/*.txt > big.txt
#include <fstream>
#include <print>
#include <random>
#include <string>
#include <vector>

int main(int argc, char* argv[]) {
    std::vector<std::string> lines;
    for (int i = 1; i < argc; ++i) {
        std::ifstream in{argv[i]};
        std::string line;
        while (std::getline(in, line)) {
            if (!line.empty()) lines.push_back(line);
        }
    }
    const std::vector<std::string> syllables = {
        "ba", "bel", "bo", "cor", "da", "dun", "el", "fen", "ga", "hal", "in", "ka", "kel", "lan", "li",
        "lo", "mar", "mi", "nor", "o", "pel", "ra", "rin", "sa", "sel", "ta", "ti", "ul", "ven", "wy"};
    std::mt19937 rng{15};
    std::uniform_int_distribution<std::size_t> line{0, lines.size() - 1};
    std::uniform_int_distribution<std::size_t> syllable{0, syllables.size() - 1};
    for (int i = 0; i < 100'000; ++i) {
        const std::string name = syllables[syllable(rng)] + syllables[syllable(rng)] + syllables[syllable(rng)];
        std::println("{} {}", name, lines[line(rng)]);
    }
}
