#include <fstream>
#include <map>
#include <print>
#include <string>

int main(int argc, char* argv[]) {
    std::map<std::string, int> shelf;
    std::string word;
    for (int i = 1; i < argc; ++i) {
        std::ifstream in{argv[i]};
        while (in >> word) ++shelf[word];
    }
    std::println("{} jars", shelf.size());
}
