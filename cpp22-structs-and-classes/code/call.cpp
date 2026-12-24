struct Fraction {
    int top;
    int bottom;
    int percent() const;
};

int Fraction::percent() const {
    return 100 * top / bottom;
}

int percent_of(const Fraction* f) {
    return 100 * f->top / f->bottom;
}
