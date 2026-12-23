#include <print>
#include <string>

int main() {
    std::string word = "vector";
    std::println("{} letters", word.size());
    word[0] = 'V';
    word += "s!";
    std::println("{}", word);
    std::println("{}", word == "Vectors!");
}
