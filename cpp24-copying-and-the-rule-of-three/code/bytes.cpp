class Scores {
public:
    explicit Scores(int n)
        : size_{n}, data_{new int[n]{}} {}
    ~Scores() { delete[] data_; }

private:
    int size_;
    int* data_;
};

struct Level {
    int tiles[1000];
};

Scores copy_scores(const Scores& scores) { return scores; }

Level copy_level(const Level& level) { return level; }

int main() {}
