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
double tmp_buf[MAXN];  // 全局buffer，替代static局部数组

void init(int n) {
    for (int i = 0; i < n; i++)
        a[i] = i + 1.0;
}

// 算法1：链式平凡算法
double sum_naive(double* arr, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++)
        s += arr[i];
    return s;
}

// 算法2：两路链式累加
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

// 算法3：四路链式累加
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

// 算法4：递归两两相加
double sum_recursive(double* arr, int n) {
    memcpy(tmp_buf, arr, n * sizeof(double));
    for (int m = n; m > 1; m = (m + 1) / 2) {
        for (int i = 0; i < m / 2; i++)
            tmp_buf[i] = tmp_buf[2 * i] + tmp_buf[2 * i + 1];
        if (m % 2 == 1)
            tmp_buf[m / 2] = tmp_buf[m - 1];
    }
    return tmp_buf[0];
}

// 关键修复：用volatile指针防止编译器消除计算
volatile double sink;

int main() {
    int sizes[] = {1<<10, 1<<12, 1<<14, 1<<16, 1<<18, 1<<20, 1<<22, 1<<24};
    int num_sizes = sizeof(sizes) / sizeof(sizes[0]);

    cout << "n\t\tNaive(us)\t2-way(us)\t4-way(us)\tRecursive(us)\t2way Speedup\t4way Speedup" << endl;
    cout << string(110, '-') << endl;

    for (int s = 0; s < num_sizes; s++) {
        int n = sizes[s];
        init(n);

        int repeat = max(1, (1 << 22) / n);

        double t_start, t_end;
        double result;

        // 链式平凡
        sink = sum_naive(a, n);  // 预热
        t_start = get_time();
        for (int r = 0; r < repeat; r++) {
            result = sum_naive(a, n);
            sink = result;  // 强制编译器不优化掉
        }
        t_end = get_time();
        double time_naive = (t_end - t_start) / repeat;

        // 两路链式
        sink = sum_2way(a, n);
        t_start = get_time();
        for (int r = 0; r < repeat; r++) {
            result = sum_2way(a, n);
            sink = result;
        }
        t_end = get_time();
        double time_2way = (t_end - t_start) / repeat;

        // 四路链式
        sink = sum_4way(a, n);
        t_start = get_time();
        for (int r = 0; r < repeat; r++) {
            result = sum_4way(a, n);
            sink = result;
        }
        t_end = get_time();
        double time_4way = (t_end - t_start) / repeat;

        // 递归
        sink = sum_recursive(a, n);
        t_start = get_time();
        for (int r = 0; r < repeat; r++) {
            result = sum_recursive(a, n);
            sink = result;
        }
        t_end = get_time();
        double time_rec = (t_end - t_start) / repeat;

        cout << n << "\t\t"
             << time_naive << "\t\t"
             << time_2way << "\t\t"
             << time_4way << "\t\t"
             << time_rec << "\t\t"
             << time_naive / time_2way << "x\t\t"
             << time_naive / time_4way << "x" << endl;
    }

    // 正确性验证（英文，避免乱码）
    cout << "\n=== Correctness Check (n=1024) ===" << endl;
    int n = 1024;
    init(n);
    double expected = (double)n * (n + 1) / 2.0;
    cout << "Expected: " << expected << endl;
    cout << "naive:     " << sum_naive(a, n)     << endl;
    cout << "2-way:     " << sum_2way(a, n)      << endl;
    cout << "4-way:     " << sum_4way(a, n)      << endl;
    cout << "recursive: " << sum_recursive(a, n) << endl;

    return 0;
}