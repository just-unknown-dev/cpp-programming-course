#pragma once
#include <istream>
#include <map>
#include <string>
#include <string_view>
#include <vector>

namespace text {

struct Stats {
    long long lines = 0;
    long long words = 0;
    long long bytes = 0;
    std::string_view longest;
    std::map<std::string, int> counts;
};

struct Entry {
    std::string word;
    int count = 0;
};

// "Light," becomes "light", and "--" becomes "".
std::string clean_word(std::string word);

// Reads a whole text, and adds it to the numbers so far.
void add(Stats& stats, std::istream& in);

// The n most common words, or all if there are fewer.
std::vector<Entry> top_words(const Stats& stats,
                             std::size_t n);

}
