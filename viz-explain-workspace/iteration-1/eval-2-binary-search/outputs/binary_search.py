"""Binary search on a sorted list: the code beside the explainer."""


def binary_search(items, target):
    lo, hi = 0, len(items) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


if __name__ == "__main__":
    numbers = [3, 8, 15, 21, 30, 42, 57]
    print(binary_search(numbers, 30))
