#include "stats.hpp"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <print>

namespace fs = std::filesystem;

// One file, or every .txt file in a folder.
std::vector<fs::path> text_files(const fs::path& where) {
    if (!fs::is_directory(where)) return {where};
    std::vector<fs::path> files;
    for (const auto& item : fs::directory_iterator{where}) {
        if (item.path().extension() == ".txt") {
            files.push_back(item.path());
        }
    }
    std::ranges::sort(files);
    return files;
}

void report(const text::Stats& stats) {
    std::println("lines    {}", stats.lines);
    std::println("words    {}", stats.words);
    std::println("bytes    {}", stats.bytes);
    std::println("longest  {}", stats.longest);
    for (const text::Entry& e : text::top_words(stats, 5)) {
        std::println("{:7}  {}", e.count, e.word);
    }
}

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::println(stderr, "usage: textstats <file>...");
        return 1;
    }
    text::Stats stats;
    for (int i = 1; i < argc; ++i) {
        for (const fs::path& file : text_files(argv[i])) {
            std::ifstream in{file};
            if (!in) {
                std::println(stderr, "can't open {}",
                             file.string());
                return 1;
            }
            text::add(stats, in);
        }
    }
    report(stats);
}
