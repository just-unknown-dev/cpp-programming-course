struct Fraction {
    int top;
    int bottom;
    int percent() const;
};

int cake_percent() {
    Fraction cake{3, 4};
    return cake.percent();
}
