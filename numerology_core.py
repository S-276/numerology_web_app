# numerology_core.py
from dataclasses import dataclass
from datetime import date as Date, datetime
from typing import Any, Dict, List, Optional, Tuple
from dateutil.relativedelta import relativedelta


# ---------------------------
# Helpers (validation + reduce)
# ---------------------------
def _digital_root_1_to_9(n: int) -> int:
    if n <= 0:
        raise ValueError("Value must be positive for digital root.")
    r = n % 9
    return r if r != 0 else 9


def _sum_digits_str(s: str) -> int:
    return sum(int(ch) for ch in s if ch.isdigit())


def _validate_birth_date(day: int, month: int, year: int) -> Date:
    try:
        return Date(year, month, day)
    except Exception:
        raise ValueError("Invalid birth date.")


def get_day_of_week(day: int, month: int, year: int) -> str:
    # Returns lowercase day name matching hora/navansh expectations
    d = _validate_birth_date(day, month, year)
    return d.strftime("%A").lower()  # "monday"..."sunday"


# ---------------------------
# Your numerology primitives (fixed)
# ---------------------------
def mulank(day: int) -> int:
    # single digit sum of day number
    if not (1 <= day <= 31):
        raise ValueError("Day must be 1..31")
    s = _sum_digits_str(str(day))
    while s >= 10:
        s = _sum_digits_str(str(s))
    return s


def bhagyank(day: int, month: int, year: int) -> int:
    _validate_birth_date(day, month, year)
    s = _sum_digits_str(f"{day}{month}{year}")
    return _digital_root_1_to_9(s)


def kua(gender: str, year: int) -> int:
    if not (1 <= year <= 9999):
        raise ValueError("Year must be 1..9999")
    g = gender.strip().lower()
    yroot = _digital_root_1_to_9(_sum_digits_str(str(year)))

    if g == "male":
        res = 11 - yroot
        # Keep within 1..9 if it goes out (safety)
        return _digital_root_1_to_9(res) if res > 9 else res
    if g == "female":
        res = 4 + yroot
        return _digital_root_1_to_9(res)
    raise ValueError("Gender must be 'male' or 'female'.")


def hora(hours: int, day: str) -> int:
    if not (0 <= hours <= 23):
        raise ValueError("Hour must be 0..23")
    day = day.strip().lower()
    week = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    if day not in week:
        raise ValueError("Invalid day name for hora().")

    # Your original logic increments by 1 and wraps 24->1
    h = 1 if hours == 23 else hours + 1

    return_values = {
        0: {1: 1, 8: 1, 15: 1, 22: 1, 2: 6, 9: 6, 16: 6, 23: 6, 3: 5, 10: 5, 17: 5, 24: 5, 4: 2, 11: 2, 18: 2, 5: 8, 12: 8, 19: 8, 6: 3, 13: 3, 20: 3, 7: 9, 14: 9, 21: 9},
        1: {1: 2, 8: 2, 15: 2, 22: 2, 2: 8, 9: 8, 16: 8, 23: 8, 3: 3, 10: 3, 17: 3, 24: 3, 4: 9, 11: 9, 18: 9, 5: 1, 12: 1, 19: 1, 6: 6, 13: 6, 20: 6, 7: 5, 14: 5, 21: 5},
        2: {1: 9, 8: 9, 15: 9, 22: 9, 2: 1, 9: 1, 16: 1, 23: 1, 3: 6, 10: 6, 17: 6, 24: 6, 4: 5, 11: 5, 18: 5, 5: 2, 12: 2, 19: 2, 6: 8, 13: 8, 20: 8, 7: 3, 14: 3, 21: 3},
        3: {1: 5, 8: 5, 15: 5, 22: 5, 2: 2, 9: 2, 16: 2, 23: 2, 3: 8, 10: 8, 17: 8, 24: 8, 4: 3, 11: 3, 18: 3, 5: 9, 12: 9, 19: 9, 6: 1, 13: 1, 20: 1, 7: 6, 14: 6, 21: 6},
        4: {1: 3, 8: 3, 15: 3, 22: 3, 2: 9, 9: 9, 16: 9, 23: 9, 3: 1, 10: 1, 17: 1, 24: 1, 4: 6, 11: 6, 18: 6, 5: 5, 12: 5, 19: 5, 6: 2, 13: 2, 20: 2, 7: 8, 14: 8, 21: 8},
        5: {1: 6, 8: 6, 15: 6, 22: 6, 2: 5, 9: 5, 16: 5, 23: 5, 3: 2, 10: 2, 17: 2, 24: 2, 4: 8, 11: 8, 18: 8, 5: 3, 12: 3, 19: 3, 6: 9, 13: 9, 20: 9, 7: 1, 14: 1, 21: 1},
        6: {1: 8, 8: 8, 15: 8, 22: 8, 2: 3, 9: 3, 16: 3, 23: 3, 3: 9, 10: 9, 17: 9, 24: 9, 4: 1, 11: 1, 18: 1, 5: 6, 12: 6, 19: 6, 6: 5, 13: 5, 20: 5, 7: 2, 14: 2, 21: 2},
    }
    idx = week.index(day)
    # Your mapping includes 24; allow it if it happens
    return return_values[idx].get(h if h != 24 else 24)


def navansh(minutes: int, day: str) -> int:
    if not (0 <= minutes <= 59):
        raise ValueError("Minute must be 0..59")
    day = day.strip().lower()
    week = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    if day not in week:
        raise ValueError("Invalid day name for navansh().")
    idx = week.index(day)

    time_keys = [6, 13, 20, 26, 33, 40, 46, 53, 60]
    return_values = {
        0: {6: 1, 13: 6, 20: 5, 26: 7, 33: 8, 40: 3, 46: 9, 53: 4, 60: 6},
        1: {6: 7, 13: 8, 20: 3, 26: 9, 33: 1, 40: 6, 46: 5, 53: 2, 60: 8},
        2: {6: 9, 13: 4, 20: 6, 26: 5, 33: 7, 40: 8, 46: 3, 53: 9, 60: 1},
        3: {6: 5, 13: 7, 20: 8, 26: 3, 33: 9, 40: 4, 46: 6, 53: 5, 60: 2},
        4: {6: 3, 13: 9, 20: 1, 26: 6, 33: 5, 40: 2, 46: 8, 53: 3, 60: 9},
        5: {6: 6, 13: 5, 20: 7, 26: 8, 33: 3, 40: 9, 46: 1, 53: 6, 60: 5},
        6: {6: 8, 13: 3, 20: 9, 26: 4, 33: 6, 40: 5, 46: 7, 53: 8, 60: 3},
    }
    next_key = next((t for t in time_keys if t > minutes), 60)
    return return_values[idx][next_key]


def LoshuGrid(
    day: int,
    month: int,
    year: int,
    bhagyank_value: int,
    mulank_value: int,
    kua_value: int,
    *,
    hour: Optional[int] = None,
    minute: Optional[int] = None,
) -> List[List[List[int]]]:
    _validate_birth_date(day, month, year)

    matrix: List[List[List[int]]] = [[[] for _ in range(3)] for _ in range(3)]

    # Exception list: if day is in these, don't add its digits (mulank already includes it)
    if day in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30]:
        day_digits: List[int] = []
    else:
        day_digits = [int(d) for d in str(day)]

    month_digits = [int(d) for d in str(month)]
    year_digits = [int(d) for d in str(year)]
    all_digits = (
        day_digits
        + month_digits
        + year_digits
        + [bhagyank_value]
        + [mulank_value]
        + [kua_value]
    )

    if hour is not None and minute is not None:
        dow = get_day_of_week(day, month, year)
        all_digits.append(int(hora(hour, dow)))
        all_digits.append(int(navansh(minute, dow)))

    # Placement mapping: 4-9-2 / 3-5-7 / 8-1-6
    for digit in all_digits:
        if digit == 4:
            matrix[0][0].append(digit)
        elif digit == 9:
            matrix[0][1].append(digit)
        elif digit == 2:
            matrix[0][2].append(digit)
        elif digit == 3:
            matrix[1][0].append(digit)
        elif digit == 5:
            matrix[1][1].append(digit)
        elif digit == 7:
            matrix[1][2].append(digit)
        elif digit == 8:
            matrix[2][0].append(digit)
        elif digit == 1:
            matrix[2][1].append(digit)
        elif digit == 6:
            matrix[2][2].append(digit)

    return matrix


def mas_fem(matrix: List[List[List[int]]]) -> Tuple[List[int], List[int]]:
    masculine = {1, 3, 5, 7, 9}
    feminine = {2, 4, 6, 8}

    mas, fem = set(), set()
    for row in matrix:
        for cell in row:
            for n in cell:
                (mas if n in masculine else fem if n in feminine else set()).add(n)

    return sorted(mas), sorted(fem)


def missing_nos(matrix: List[List[List[int]]]) -> List[int]:
    expected = set(range(1, 10))
    found = set()
    for row in matrix:
        for cell in row:
            found.update(cell)
    return sorted(expected - found)


def challenge_numbers(mulank_value: int, month: int, year: int) -> Tuple[int, int, int, int]:
    m = _digital_root_1_to_9(_sum_digits_str(str(month)))
    y = _digital_root_1_to_9(_sum_digits_str(str(year)))
    c1 = abs(m - mulank_value)
    c2 = abs(mulank_value - y)
    c3 = abs(c1 - c2)
    c4 = abs(m - y)
    return c1, c2, c3, c4


def self_fam_soc(mulank_value: int, month: int, year: int) -> Tuple[int, int, int]:
    m = _digital_root_1_to_9(_sum_digits_str(str(month)))
    y = _digital_root_1_to_9(_sum_digits_str(str(year)))
    return mulank_value, m, y


def personal_year(day: int, month: int) -> int:
    # Uses today's year. If birthday hasn't happened yet this year, use last year.
    now = datetime.now()
    y = now.year
    birth_this_year = datetime(y, month, day)
    use_year = y if birth_this_year <= now else y - 1
    s = _sum_digits_str(f"{use_year}{month:02d}{day:02d}")
    return _digital_root_1_to_9(s)


def lucky_day(personal_year_num: int, personal_month: int, personal_day: int) -> int:
    # Your original had confusing parameter names; keep behavior but make it safe.
    now_year = datetime.now().year
    m = _sum_digits_str(f"{personal_year_num}{personal_month}")
    d = _sum_digits_str(f"{personal_day}{personal_month}{now_year}")
    return _digital_root_1_to_9(personal_year_num + m + d)


# ---------------------------
# Web-facing report builders
# ---------------------------
def _loshu_pretty(matrix: List[List[List[int]]]) -> List[List[str]]:
    out: List[List[str]] = [["" for _ in range(3)] for _ in range(3)]
    for r in range(3):
        for c in range(3):
            if not matrix[r][c]:
                out[r][c] = "—"
            else:
                out[r][c] = " ".join(str(x) for x in matrix[r][c])
    return out


def numerology_report(
    *,
    day: int,
    month: int,
    year: int,
    gender: str,
    include_time: bool,
    hour: int,
    minute: int,
    include_lucky: bool,
    personal_month: int,
    personal_day: int,
) -> Dict[str, Any]:
    _validate_birth_date(day, month, year)

    m = mulank(day)
    b = bhagyank(day, month, year)
    k = kua(gender, year)

    if include_time:
        dow = get_day_of_week(day, month, year)
        h = hora(hour, dow)
        n = navansh(minute, dow)
        grid = LoshuGrid(day, month, year, b, m, k, hour=hour, minute=minute)
    else:
        h = None
        n = None
        grid = LoshuGrid(day, month, year, b, m, k)

    mas, fem = mas_fem(grid)
    missing = missing_nos(grid)
    ch = list(challenge_numbers(m, month, year))
    sfs = self_fam_soc(m, month, year)
    py = personal_year(day, month)

    ld = lucky_day(py, personal_month, personal_day) if include_lucky else None

    return {
        "mulank": m,
        "bhagyank": b,
        "kua": k,
        "hora": h,
        "navansh": n,
        "loshu": grid,
        "loshu_pretty": _loshu_pretty(grid),
        "masculine": mas,
        "feminine": fem,
        "missing_numbers": missing,
        "challenge_numbers": ch,
        "self_family_society": sfs,
        "personal_year": py,
        "lucky_day": ld,
    }


# ---------------------------
# Mahadasha/Antardasha (your 2nd script, web-ready)
# ---------------------------
PLANETS = {
    1: "Sun",
    2: "Moon",
    3: "Jupiter",
    4: "Rahu",
    5: "Mercury",
    6: "Venus",
    7: "Ketu",
    8: "Saturn",
    9: "Mars",
}

def calculate_mulank(day: int) -> int:
    return mulank(day)

def get_duration_tuple(years_float: float) -> Tuple[int, int, int]:
    years = int(years_float)
    rem_y = years_float - years

    total_months = rem_y * 12
    months = int(total_months)
    rem_m = total_months - months

    days = round(rem_m * 30)

    if days == 30:
        days = 0
        months += 1
    if months == 12:
        months = 0
        years += 1
    return years, months, days

def add_duration(start_date: Date, y: int, m: int, d: int) -> Date:
    return start_date + relativedelta(years=y, months=m, days=d)

def mahadasha_antardasha_report(day: int, month: int, year: int) -> Dict[str, Any]:
    birth_date = _validate_birth_date(day, month, year)
    mul = calculate_mulank(day)
    today = Date.today()

    current_md_start = birth_date
    current_planet_num = mul

    while True:
        md_years = current_planet_num
        current_md_end = current_md_start + relativedelta(years=md_years)
        if current_md_end > today:
            break
        current_md_start = current_md_end
        current_planet_num += 1
        if current_planet_num > 9:
            current_planet_num = 1

    ad_planet_num = current_planet_num
    ad_start = current_md_start

    antardashas = []
    for i in range(9):
        ad_years_float = (current_planet_num * ad_planet_num) / 45.0
        y_, m_, d_ = get_duration_tuple(ad_years_float)
        ad_end = add_duration(ad_start, y_, m_, d_)

        if i == 8:
            ad_end = current_md_end

        if ad_start <= today < ad_end:
            status = "RUNNING"
        elif ad_start > today:
            status = "UPCOMING"
        else:
            status = "PAST"

        antardashas.append({
            "name": PLANETS[ad_planet_num],
            "start": ad_start.strftime("%d-%m-%Y"),
            "end": ad_end.strftime("%d-%m-%Y"),
            "status": status,
        })

        ad_start = ad_end
        ad_planet_num += 1
        if ad_planet_num > 9:
            ad_planet_num = 1

    return {
        "birth_date": birth_date.strftime("%d-%m-%Y"),
        "mulank": mul,
        "mulank_planet": PLANETS[mul],
        "today": today.strftime("%d-%m-%Y"),
        "current_md_planet": PLANETS[current_planet_num],
        "current_md_start": current_md_start.strftime("%d-%m-%Y"),
        "current_md_end": current_md_end.strftime("%d-%m-%Y"),
        "antardashas": antardashas,
    }
