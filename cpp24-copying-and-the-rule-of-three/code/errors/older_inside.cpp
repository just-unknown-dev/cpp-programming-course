class Scores {
public:
    explicit Scores(int n)
        : size_{n}, data_{new int[n]{}} {}
    ~Scores() { delete[] data_; }
    Scores twin() const { return *this; }

private:
    Scores(const Scores&);  // not defined
    Scores& operator=(const Scores&);  // not defined

    int size_;
    int* data_;
};

int main() {
    Scores scores{3};
    scores.twin();
}
