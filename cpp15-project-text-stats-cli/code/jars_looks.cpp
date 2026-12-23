// How many labels does it read for one word, on average? The same two shelves as jars_walk.cpp and jars_map.cpp, with
// every comparison counted. Not shown on screen: the script's "about fifteen" comes from here.
#include <fstream>
#include <map>
#include <print>
#include <string>
#include <vector>

long long looks = 0;

struct CountedLess {
    bool operator()(const std::string& a, const std::string& b) const {
        ++looks;
        return a < b;
    }
};

int main(int argc, char* argv[]) {
    std::vector<std::string> words;
    std::string word;
    for (int i = 1; i < argc; ++i) {
        std::ifstream in{argv[i]};
        while (in >> word) words.push_back(word);
    }
    std::vector<std::string> walk;
    for (const std::string& w : words) {
        bool found = false;
        for (const std::string& label : walk) {
            ++looks;
            if (label == w) {
                found = true;
                break;
            }
        }
        if (!found) walk.push_back(w);
    }
    std::println("{} words, {} jars", words.size(), walk.size());
    std::println("walk: {:.1f} labels per word", 1.0 * looks / words.size());
    looks = 0;
    std::map<std::string, int, CountedLess> shelf;
    for (const std::string& w : words) ++shelf[w];
    std::println("map: {:.1f} labels per word", 1.0 * looks / words.size());
}
