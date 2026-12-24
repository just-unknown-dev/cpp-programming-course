#include <print>
#include <utility>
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
    Scores archive = std::move(scores);
    std::println("archive: {}", archive.get(0));
    std::println("scores: {} left", scores.size());

    scores = Scores{5};
    std::println("next quiz: {} players", scores.size());
}
