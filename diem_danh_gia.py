"""Điểm đánh giá trung bình của tài xế Xanh SM và cảnh báo tài xế cần nhắc nhở."""


def normalize(code):
    """Có sẵn. Mã tài xế chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def is_valid_stars(stars):
    """Có sẵn. Số sao hợp lệ: số nguyên từ 1 đến 5."""
    return isinstance(stars, int) and 1 <= stars <= 5


def make_result(total, count):
    """Đổi (tổng, số đánh giá) thành (trung bình, số đánh giá); chưa có đánh giá thì (None, 0)."""
    if count == 0:
        return (None, 0)
    return (round(total / count, 2), count)


def averages_v1(ratings, drivers):
    """Giải pháp 1: dict tài xế -> (trung bình làm tròn 2 chữ số, số đánh giá hợp lệ); chưa có đánh giá thì (None, 0)."""
    # Ý tưởng: với mỗi tài xế, duyệt lại toàn bộ danh sách đánh giá.
    # Độ phức tạp: thời gian O(k * n), bộ nhớ phụ O(1) (ngoài kết quả).
    result = {}
    for driver in drivers:
        driver = normalize(driver)
        total = 0
        count = 0
        for code, stars in ratings:
            if normalize(code) == driver and is_valid_stars(stars):
                total += stars
                count += 1
        result[driver] = make_result(total, count)
    return result


def averages_v2(ratings, drivers):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    # Ý tưởng: duyệt danh sách đánh giá đúng một lần, cộng dồn vào dict tổng và dict đếm.
    # Độ phức tạp: thời gian O(n + k) trung bình, bộ nhớ phụ O(k).
    totals = {}
    counts = {}
    for driver in drivers:
        driver = normalize(driver)
        totals[driver] = 0
        counts[driver] = 0

    for code, stars in ratings:
        code = normalize(code)
        if code in totals and is_valid_stars(stars):
            totals[code] += stars
            counts[code] += 1

    result = {}
    for driver in totals:  # dict giữ thứ tự chèn nên đúng thứ tự của drivers
        result[driver] = make_result(totals[driver], counts[driver])
    return result


def warning_lines(ratings, drivers, threshold):
    """Dòng cảnh báo cho tài xế có ít nhất 3 đánh giá hợp lệ và trung bình dưới threshold."""
    # Dùng giải pháp 2 vì chạy một lượt, phù hợp 200.000 đánh giá và 20.000 tài xế.
    lines = []
    for driver, (average, count) in averages_v2(ratings, drivers).items():
        if count >= 3 and average < threshold:
            lines.append(f"{driver}: {average:.2f} sao ({count} đánh giá) - cần nhắc nhở")
    if not lines:
        return ["Không có tài xế cần nhắc nhở"]
    return lines


if __name__ == "__main__":
    ratings = [("TX1001", 5), ("TX1002", 3), ("tx1001 ", 4), ("TX1003", 4), ("TX1002", 4), ("TX1002", 3),
               ("TX1003", 6), ("TX1003", 3), ("TX1002", 0), ("TX1009", 5), ("TX1003", 4), ("TX1001", 5)]
    drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]
    print(averages_v2(ratings, drivers))
    for line in warning_lines(ratings, drivers, 3.8):
        print(line)
    print(averages_v1(ratings, drivers) == averages_v2(ratings, drivers))