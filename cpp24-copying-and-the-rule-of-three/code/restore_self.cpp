#include <print>

class Scores {
public:
    explicit Scores(int n)
        : size_{n}, data_{new int[n]{}} {}

    Scores(const Scores& other)
        : size_{other.size_}, data_{new int[other.size_]} {
        for (int i = 0; i < size_; ++i) {
            data_[i] = other.data_[i];
        }
    }

    Scores& operator=(const Scores& other) {
        delete[] data_;
        size_ = other.size_;
        data_ = new int[size_];
        for (int i = 0; i < size_; ++i) {
            data_[i] = other.data_[i];
        }
        return *this;
    }

    ~Scores() { delete[] data_; }

    int size() const { return size_; }
    int get(int i) const { return data_[i]; }
    void set(int i, int value) { data_[i] = value; }

private:
    int size_;
    int* data_;
};

int main() {
    Scores scores{3};
    scores.set(0, 95);
    Scores backup = scores;
    scores.set(0, 40);
    scores = backup;
    std::println("restored: {}", scores.get(0));

    const Scores& same = scores;
    scores = same;
    std::println("and again: {}", scores.get(0));
}
