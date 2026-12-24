#include <print>
#include <vector>

class Scores {
public:
    explicit Scores(int n) : data_(n) {}

    int size() const {
        return static_cast<int>(data_.size());
    }
    int get(int i) const { return data_[i]; }
    void set(int i, int value) { data_[i] = value; }

private:
    std::vector<int> data_;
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
