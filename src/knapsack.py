"""Reusable algorithm functions extracted from the original project notebook."""


import math
import random


def greedy_knapsack(items, capacity):
 # مرتب‌سازی اقلام بر اساس نسبت ارزش به وزن
    sorted_items = sorted(
        items,
        key=lambda item: item["value"] / item["weight"],
        reverse=True
    )
#آماده‌سازی متغیرها
    selected = []
    total_weight = 0
    total_value = 0
#انتخاب اقلام
    for item in sorted_items:
        if total_weight + item["weight"] <= capacity:
            selected.append(item)
            total_weight += item["weight"]
            total_value += item["value"]

    return selected, total_weight, total_value

def dp_knapsack(items, capacity):
    n = len(items)
    # ساخت جدول برنامه‌ریزی پویا
    dp = [
        [0] * (capacity + 1)
        for _ in range(n + 1)
    ]
    # پر کردن جدول
    for i in range(1, n + 1):
        weight = items[i - 1]["weight"]
        value = items[i - 1]["value"]
        for c in range(capacity + 1):
            # اگر قلم قابل انتخاب نباشد
            dp[i][c] = dp[i - 1][c]
            # بررسی انتخاب قلم
            if weight <= c:
                dp[i][c] = max(
                    dp[i][c],
                    value + dp[i - 1][c - weight]
                )
    # بازسازی اقلام انتخاب‌شده
    selected = []
    c = capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            item = items[i - 1]
            selected.append(item)
            c -= item["weight"]
    selected.reverse()
    total_weight = sum(item["weight"] for item in selected)
    total_value = sum(item["value"] for item in selected)
    return selected, total_weight, total_value

INITIAL_TEMPERATURE = 100

COOLING_RATE = 0.995

MIN_TEMPERATURE = 0.1

ITERATIONS_PER_TEMPERATURE = 500

def calculate_value(solution, items):
    return sum(
        solution[i] * items[i]["value"]
        for i in range(len(items))
    )

def calculate_weight(solution, items):
    return sum(
        solution[i] * items[i]["weight"]
        for i in range(len(items))
    )

def generate_initial_solution(items, capacity, rng):
    solution = [0] * len(items)
    indices = list(range(len(items)))
    rng.shuffle(indices)
    current_weight = 0

    for i in indices:
        if current_weight + items[i]["weight"] <= capacity:
            if rng.random() < 0.5:
                solution[i] = 1
                current_weight += items[i]["weight"]
    return solution

def generate_neighbor(solution, items, capacity, rng):
    neighbor = solution.copy()
    index = rng.randrange(len(items))

    # حالت اول: وسیله انتخاب شده است؛ آن را حذف می‌کنیم
    if neighbor[index] == 1:
        neighbor[index] = 0

    else:
        current_weight = calculate_weight(solution, items)
        new_weight = items[index]["weight"]

        # حالت دوم: وسیله بدون نقض ظرفیت قابل اضافه شدن است
        if current_weight + new_weight <= capacity:
            neighbor[index] = 1

        else:
            # حالت سوم: پیدا کردن وسیله‌ای برای جابه‌جایی
            swappable = [
                j for j in range(len(items))
                if solution[j] == 1
                and current_weight
                    - items[j]["weight"]
                    + new_weight <= capacity
            ]

            if swappable:
                remove_index = rng.choice(swappable)

                neighbor[remove_index] = 0
                neighbor[index] = 1

            else:
                # اگر جابه‌جایی ممکن نبود، یک وسیله را حذف می‌کنیم
                selected = [
                    j for j in range(len(items))
                    if solution[j] == 1
                ]

                if selected:
                    remove_index = rng.choice(selected)
                    neighbor[remove_index] = 0

    return neighbor

def simulated_annealing(
    items,
    capacity,
    initial_temperature=INITIAL_TEMPERATURE,
    cooling_rate=COOLING_RATE,
    min_temperature=MIN_TEMPERATURE,
    iterations_per_temperature=ITERATIONS_PER_TEMPERATURE,
    seed=42,
    record_history=False
):
    rng = random.Random(seed)

    # تولید جواب اولیه
    current = generate_initial_solution(items, capacity, rng)
    current_value = calculate_value(current, items)

    # بهترین جواب مشاهده‌شده
    best = current.copy()
    best_value = current_value

    temperature = initial_temperature
    convergence = []

    # اطلاعات ثبت رویدادها برای داشبورد
    history = []

    step = 0
    accepted_count = 0
    rejected_count = 0

    if record_history:
        history.append({
            "type": "start",
            "step": 0,
            "temperature": temperature,
            "initial_solution": current.copy(),
            "current_value": current_value,
            "current_weight": calculate_weight(current, items),
            "best_solution": best.copy(),
            "best_value": best_value
        })

    # حلقه اصلی الگوریتم
    while temperature > min_temperature:

        accepted_at_temperature = 0
        rejected_at_temperature = 0

        for _ in range(iterations_per_temperature):

            step += 1

            neighbor = generate_neighbor(
                current, items, capacity, rng
            )

            neighbor_value = calculate_value(neighbor, items)
            delta = neighbor_value - current_value

            # بررسی پذیرش جواب جدید
            accepted = False

            if delta >= 0:
                accepted = True

            else:
                probability = math.exp(delta / temperature)

                if rng.random() < probability:
                    accepted = True

            if accepted:
                accepted_count += 1
                accepted_at_temperature += 1


                changed_indices = [
                    i for i in range(len(items))
                    if neighbor[i] != current[i]
                ]

                current = neighbor
                current_value = neighbor_value

                # بررسی بهترشدن بهترین جواب
                improved_best = False

                if current_value > best_value:
                    best = current.copy()
                    best_value = current_value
                    improved_best = True

                # ثبت تمام تغییرات واقعی حرکت
                if record_history and changed_indices:
                    history.append({
                        "type": "accepted_move",
                        "step": step,
                        "temperature": temperature,
                        "changed_indices": changed_indices,
                        "changes": [
                            {
                                "index": i,
                                "selected": current[i]
                            }
                            for i in changed_indices
                        ],
                        "current_value": current_value,
                        "current_weight": calculate_weight(current, items),
                        "best_value": best_value,
                        "improved_best": improved_best,
                        "best_solution": best.copy() if improved_best else None
                    })

            else:
                rejected_count += 1
                rejected_at_temperature += 1

        # ثبت بهترین ارزش در این دما
        convergence.append(best_value)

        # ثبت خلاصه وضعیت این دما
        if record_history:
            history.append({
                "type": "temperature_end",
                "step": step,
                "temperature": temperature,
                "current_value": current_value,
                "current_weight": calculate_weight(current, items),
                "best_value": best_value,
                "accepted": accepted_at_temperature,
                "rejected": rejected_at_temperature
            })

        # کاهش تدریجی دما
        temperature *= cooling_rate

    best_weight = calculate_weight(best, items)

    # ثبت پایان الگوریتم
    if record_history:
        history.append({
            "type": "finish",
            "step": step,
            "temperature": temperature,
            "best_solution": best.copy(),
            "best_value": best_value,
            "best_weight": best_weight,
            "total_accepted": accepted_count,
            "total_rejected": rejected_count
        })

        return best, best_weight, best_value, convergence, history

    # حفظ سازگاری با کدهای قبلی
    return best, best_weight, best_value, convergence
