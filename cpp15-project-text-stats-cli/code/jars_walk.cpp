#include <fstream>
#include <print>
#include <string>
#include <vector>

struct Jar {
    std::string label;
    int count = 0;
};

void put(std::vector<Jar>& shelf, const std::string& word) {
    for (Jar& jar : shelf) {
        if (jar.label == word) {
            ++jar.count;
            return;
        }
    }
    shelf.push_back({word, 1});
}

int main(int argc, char* argv[]) {
    std::vector<Jar> shelf;
    std::string word;
    for (int i = 1; i < argc; ++i) {
        std::ifstream in{argv[i]};
        while (in >> word) put(shelf, word);
    }
    std::println("{} jars", shelf.size());
}
