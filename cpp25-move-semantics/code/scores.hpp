#pragma once

#include <utility>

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
        Scores copy = other;
        std::swap(size_, copy.size_);
        std::swap(data_, copy.data_);
        return *this;
    }

    Scores(Scores&& other) noexcept
        : size_{other.size_}, data_{other.data_} {
        other.size_ = 0;
        other.data_ = nullptr;
    }

    Scores& operator=(Scores&& other) noexcept {
        Scores taken = std::move(other);
        std::swap(size_, taken.size_);
        std::swap(data_, taken.data_);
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
