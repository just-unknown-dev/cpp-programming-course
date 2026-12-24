#include <print>

class Scores {
public:
    explicit Scores(int n)
        : size_{n}, data_{new int[n]{}} {}
    ~Scores() { delete[] data_; }
    int size() const { return size_; }

private:
    int size_;
    int* data_;
};

int main() {
    Scores scores{3};
    std::println("size: {}", scores.size());
}
