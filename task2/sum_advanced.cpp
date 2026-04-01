#include <iostream>
#include <cstring>
#include <sys/time.h>
#include <cmath>

using namespace std;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, nullptr);
    return tv.tv_sec * 1e6 + tv.tv_usec;
}

const int MAXN = (1 << 24);
double a[MAXN];
double tmp_buf[MAXN];
volatile double sink;

void init(int n) {
    for (int i = 0; i < n; i++)
        a[i] = i + 1.0;
}

// 基准：普通链式
double sum_naive(double* arr, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++)
        s += arr[i];
    return s;
}

// 手动2路展开
double sum_2way(double* arr, int n) {
    double s1 = 0.0, s2 = 0.0;
    int i;
    for (i = 0; i + 1 < n; i += 2) {
        s1 += arr[i];
        s2 += arr[i + 1];
    }
    if (i < n) s1 += arr[i];
    return s1 + s2;
}

// 手动4路展开
double sum_4way(double* arr, int n) {
    double s1 = 0.0, s2 = 0.0, s3 = 0.0, s4 = 0.0;
    int i;
    for (i = 0; i + 3 < n; i += 4) {
        s1 += arr[i];
        s2 += arr[i + 1];
        s3 += arr[i + 2];
        s4 += arr[i + 3];
    }
    for (; i < n; i++) s1 += arr[i];
    return s1 + s2 + s3 + s4;
}

// 手动8路展开
double sum_8way(double* arr, int n) {
    double s1=0,s2=0,s3=0,s4=0,s5=0,s6=0,s7=0,s8=0;
    int i;
    for (i = 0; i + 7 < n; i += 8) {
        s1 += arr[i];
        s2 += arr[i+1];
        s3 += arr[i+2];
        s4 += arr[i+3];
        s5 += arr[i+4];
        s6 += arr[i+5];
        s7 += arr[i+6];
        s8 += arr[i+7];
    }
    for (; i < n; i++) s1 += arr[i];
    return s1+s2+s3+s4+s5+s6+s7+s8;
}

// 模板递归展开：彻底消除循环（编译期展开）
// 用模板计算固定长度数组的和，完全无循环
template<int N>
struct UnrollSum {
    static double compute(double* arr) {
        return arr[0] + UnrollSum<N-1>::compute(arr + 1);
    }
};

template<>
struct UnrollSum<1> {
    static double compute(double* arr) {
        return arr[0];
    }
};

// 用模板展开计算前16个元素（演示用）
double sum_template_16(double* arr) {
    return UnrollSum<16>::compute(arr);
}

// 用模板展开处理整个数组（每次处理16个）
double sum_template(double* arr, int n) {
    double s = 0.0;
    int i;
    for (i = 0; i + 15 < n; i += 16)
        s += UnrollSum<16>::compute(arr + i);
    for (; i < n; i++)
        s += arr[i];
    return s;
}

// 进阶：探索浮点运算次序对结果的影响
void check_float_order(int n) {
    cout << "\n=== Floating Point Order Effect (n=" << n << ") ===" << endl;
    init(n);
    double expected = (double)n * (n + 1) / 2.0;

    double r_naive     = sum_naive(a, n);
    double r_2way      = sum_2way(a, n);
    double r_4way      = sum_4way(a, n);
    double r_8way      = sum_8way(a, n);
    double r_template  = sum_template(a, n);

    cout << "Expected (exact):  " << expected      << endl;
    cout << "naive:             " << r_naive        
         << "  diff=" << (r_naive - expected)       << endl;
    cout << "2-way:             " << r_2way         
         << "  diff=" << (r_2way - expected)        << endl;
    cout << "4-way:             " << r_4way         
         << "  diff=" << (r_4way - expected)        << endl;
    cout << "8-way:             " << r_8way         
         << "  diff=" << (r_8way - expected)        << endl;
    cout << "template-16:       " << r_template     
         << "  diff=" << (r_template - expected)    << endl;
}

int main() {
    int sizes[] = {1<<10, 1<<14, 1<<18, 1<<22, 1<<24};
    int num_sizes = sizeof(sizes) / sizeof(sizes[0]);

    cout << "=== Unroll Comparison ===" << endl;
    cout << "n\t\tNaive(us)\t2-way(us)\t4-way(us)\t8-way(us)\tTemplate(us)\t4way/Naive\t8way/Naive" << endl;
    cout << string(120, '-') << endl;

    for (int s = 0; s < num_sizes; s++) {
        int n = sizes[s];
        init(n);
        int repeat = max(1, (1 << 22) / n);

        double t_start, t_end, result;

        #define TIME_IT(func, time_var) \
            sink = func(a, n); \
            t_start = get_time(); \
            for (int r = 0; r < repeat; r++) { result = func(a, n); sink = result; } \
            t_end = get_time(); \
            time_var = (t_end - t_start) / repeat;

        double t_naive, t_2way, t_4way, t_8way, t_templ;
        TIME_IT(sum_naive,    t_naive)
        TIME_IT(sum_2way,     t_2way)
        TIME_IT(sum_4way,     t_4way)
        TIME_IT(sum_8way,     t_8way)
        TIME_IT(sum_template, t_templ)

        #undef TIME_IT

        cout << n << "\t\t"
             << t_naive  << "\t\t"
             << t_2way   << "\t\t"
             << t_4way   << "\t\t"
             << t_8way   << "\t\t"
             << t_templ  << "\t\t"
             << t_naive / t_4way << "x\t\t"
             << t_naive / t_8way << "x" << endl;
    }

    // 浮点次序对结果的影响
    check_float_order(1 << 20);  // 用较大规模才能看出差异
    check_float_order(1 << 24);

    return 0;
}