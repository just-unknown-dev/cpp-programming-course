#include "stats.hpp"
#include <algorithm>
#include <cctype>
#include <sstream>

namespace {

bool is_mark(unsigned char c) {
    return std::ispunct(c);
}

char to_lower(unsigned char c) {
    return static_cast<char>(std::tolower(c));
}

bool before(const text::Entry& a, const text::Entry& b) {
    if (a.count != b.count) return a.count > b.count;
    return a.word < b.word;
}

}

std::string text::clean_word(std::string word) {
    while (!word.empty() && is_mark(word.back())) {
        word.pop_back();
    }
    std::size_t first = 0;
    while (first < word.size() && is_mark(word[first])) {
        ++first;
    }
    word = word.substr(first);
    for (char& c : word) c = to_lower(c);
    return word;
}

void text::add(Stats& stats, std::istream& in) {
    std::string line;
    while (std::getline(in, line)) {
        ++stats.lines;
        stats.bytes += line.size();
        if (!in.eof()) ++stats.bytes;  // the line's end
        std::istringstream pieces{line};
        std::string piece;
        while (pieces >> piece) {
            ++stats.words;
            const std::string word = clean_word(piece);
            if (word.empty()) continue;
            ++stats.counts[word];
            if (word.size() > stats.longest.size()) {
                stats.longest = word;
            }
        }
    }
}

std::vector<text::Entry> text::top_words(const Stats& stats,
                                         std::size_t n) {
    std::vector<Entry> list;
    for (const auto& [word, count] : stats.counts) {
        list.push_back({word, count});
    }
    std::ranges::sort(list, before);
    if (list.size() > n) list.resize(n);
    return list;
}
