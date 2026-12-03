"""Thử nghiệm giới hạn đệ quy sys.getrecursionlimit() và sys.setrecursionlimit()."""
import sys


def recurse_depth(depth):
    """Đệ quy đúng depth bước (depth == 0 là điểm dừng)."""
    if depth <= 0:
        return 0
    return 1 + recurse_depth(depth - 1)


def find_max_depth(max_test):
    """Tìm độ sâu đệ quy lớn nhất chạy được bằng tìm kiếm nhị phân."""
    low, high = 0, max_test
    best = 0
    while low <= high:
        mid = (low + high) // 2
        try:
            recurse_depth(mid)
            best = mid
            low = mid + 1
        except RecursionError:
            high = mid - 1
    return best


if __name__ == "__main__":
    print("Phiên bản Python:", sys.version.split()[0])
    default_limit = sys.getrecursionlimit()
    print("Giới hạn mặc định (sys.getrecursionlimit):", default_limit)
    max_default = find_max_depth(default_limit + 50)
    print("Độ sâu chạy được với giới hạn mặc định:", max_default)

    sys.setrecursionlimit(5000)
    print("Sau sys.setrecursionlimit(5000):", sys.getrecursionlimit())
    max_5000 = find_max_depth(5050)
    print("Độ sâu chạy được với giới hạn 5.000:", max_5000)

