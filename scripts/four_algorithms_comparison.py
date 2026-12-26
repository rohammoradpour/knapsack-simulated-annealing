import random
import time
import math
import statistics
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================
# 1. ساخت مسئله کوله پشتی
# ==========================================

random.seed(42)

N = 20
CAPACITY = 50

items = [
    {
        "weight": random.randint(1, 15),
        "value": random.randint(10, 100)
    }
    for _ in range(N)
]

weights = [item["weight"] for item in items]
values = [item["value"] for item in items]

print("Number of items:", N)
print("Knapsack capacity:", CAPACITY)

print("\nGenerated Items:")
print(pd.DataFrame(items, index=range(1, N + 1)))


# ==========================================
# 2. توابع محاسباتی
# ==========================================

def total_weight(solution):
    return sum(
        weights[i]
        for i in range(N)
        if solution[i] == 1
    )


def total_value(solution):
    return sum(
        values[i]
        for i in range(N)
        if solution[i] == 1
    )


def is_valid(solution):
    return total_weight(solution) <= CAPACITY


def random_solution(rng):

    solution = [0] * N
    order = list(range(N))

    rng.shuffle(order)

    current_weight = 0

    for i in order:

        if (
            current_weight + weights[i] <= CAPACITY
            and rng.random() < 0.5
        ):
            solution[i] = 1
            current_weight += weights[i]

    return solution


# ==========================================
# 3. تابع همسایگی با تغییر دو بیت
# ==========================================

def generate_neighbor(solution, rng):

    # چند تلاش برای پیدا کردن یک همسایه معتبر
    for _ in range(30):

        neighbor = solution.copy()

        # انتخاب دو موقعیت متفاوت
        i, j = rng.sample(range(N), 2)

        # تغییر وضعیت هر دو بیت
        neighbor[i] = 1 - neighbor[i]
        neighbor[j] = 1 - neighbor[j]

        # فقط جواب‌های معتبر پذیرفته می‌شوند
        if is_valid(neighbor):
            return neighbor

    # اگر همسایه معتبری پیدا نشد،
    # جواب فعلی بدون تغییر برگردانده می‌شود
    return solution.copy()


# ==========================================
# 4. الگوریتم Greedy
# ==========================================

def greedy():

    # مرتب‌سازی بر اساس نسبت ارزش به وزن
    order = sorted(
        range(N),
        key=lambda i: values[i] / weights[i],
        reverse=True
    )

    solution = [0] * N
    current_weight = 0

    for i in order:

        if current_weight + weights[i] <= CAPACITY:

            solution[i] = 1
            current_weight += weights[i]

    return solution


# ==========================================
# 5. الگوریتم Dynamic Programming
# ==========================================

def dynamic_programming():

    dp = [
        [0] * (CAPACITY + 1)
        for _ in range(N + 1)
    ]

    # ساخت جدول برنامه‌ریزی پویا
    for i in range(1, N + 1):

        weight = weights[i - 1]
        value = values[i - 1]

        for capacity in range(CAPACITY + 1):

            dp[i][capacity] = dp[i - 1][capacity]

            if weight <= capacity:

                dp[i][capacity] = max(
                    dp[i][capacity],
                    value + dp[i - 1][capacity - weight]
                )

    # بازسازی جواب نهایی
    solution = [0] * N
    remaining_capacity = CAPACITY

    for i in range(N, 0, -1):

        if (
            dp[i][remaining_capacity]
            != dp[i - 1][remaining_capacity]
        ):

            solution[i - 1] = 1
            remaining_capacity -= weights[i - 1]

    return solution


# ==========================================
# 6. الگوریتم Simulated Annealing
# ==========================================

def simulated_annealing(seed, max_steps=5000):

    rng = random.Random(seed)

    current = random_solution(rng)

    current_value = total_value(current)

    best = current.copy()
    best_value = current_value

    temperature = 20
    cooling_rate = 0.97
    steps_per_temperature = 50

    history = [best_value]

    for step in range(max_steps):

        neighbor = generate_neighbor(current, rng)

        neighbor_value = total_value(neighbor)

        difference = neighbor_value - current_value

        # پذیرش جواب بهتر یا پذیرش احتمالی جواب بدتر
        if difference >= 0:

            accept = True

        else:

            probability = math.exp(
                difference / temperature
            )

            accept = rng.random() < probability

        if accept:

            current = neighbor
            current_value = neighbor_value

        # به‌روزرسانی بهترین جواب
        if current_value > best_value:

            best = current.copy()
            best_value = current_value

        history.append(best_value)

        # کاهش دما
        if (step + 1) % steps_per_temperature == 0:

            temperature = max(
                0.5,
                temperature * cooling_rate
            )

    return best, history


# ==========================================
# 7. الگوریتم Hill Climbing
# ==========================================

def hill_climbing(seed, max_steps=5000):

    rng = random.Random(seed)

    current = random_solution(rng)

    current_value = total_value(current)

    best = current.copy()
    best_value = current_value

    history = [best_value]

    for step in range(max_steps):

        neighbor = generate_neighbor(current, rng)

        neighbor_value = total_value(neighbor)

        # فقط حرکت بهتر پذیرفته می‌شود
        if neighbor_value > current_value:

            current = neighbor
            current_value = neighbor_value

        # ثبت بهترین جواب
        if current_value > best_value:

            best = current.copy()
            best_value = current_value

        history.append(best_value)

    return best, history


# ==========================================
# 8. تنظیمات آزمایش
# ==========================================

RUNS = 20
MAX_STEPS = 5000

greedy_times = []
dp_times = []

sa_times = []
hc_times = []

sa_results = []
hc_results = []

sa_solutions = []
hc_solutions = []

sa_first_history = []
hc_first_history = []


# ==========================================
# 9. اجرای آزمایش‌ها
# ==========================================

for run in range(RUNS):

    # اجرای Greedy
    start = time.perf_counter()

    greedy_solution = greedy()

    greedy_times.append(
        time.perf_counter() - start
    )

    # اجرای DP
    start = time.perf_counter()

    dp_solution = dynamic_programming()

    dp_times.append(
        time.perf_counter() - start
    )

    # اجرای SA
    start = time.perf_counter()

    sa_solution, sa_history = simulated_annealing(
        seed=100 + run,
        max_steps=MAX_STEPS
    )

    sa_times.append(
        time.perf_counter() - start
    )

    sa_results.append(total_value(sa_solution))
    sa_solutions.append(sa_solution)

    # اجرای Hill Climbing
    start = time.perf_counter()

    hc_solution, hc_history = hill_climbing(
        seed=100 + run,
        max_steps=MAX_STEPS
    )

    hc_times.append(
        time.perf_counter() - start
    )

    hc_results.append(total_value(hc_solution))
    hc_solutions.append(hc_solution)

    # ذخیره تاریخچه اجرای اول
    if run == 0:

        sa_first_history = sa_history
        hc_first_history = hc_history


# ==========================================
# 10. محاسبه جواب بهینه و بهترین جواب‌ها
# ==========================================

dp_solution = dynamic_programming()

optimal_value = total_value(dp_solution)

greedy_solution = greedy()

best_sa_index = sa_results.index(max(sa_results))
best_hc_index = hc_results.index(max(hc_results))

best_sa_solution = sa_solutions[best_sa_index]
best_hc_solution = hc_solutions[best_hc_index]


# ==========================================
# 11. جدول مقایسه چهار الگوریتم
# ==========================================

results_table = pd.DataFrame([

    {
        "Algorithm": "Greedy",
        "Best Value": total_value(greedy_solution),
        "Average Value": total_value(greedy_solution),
        "Best Weight": total_weight(greedy_solution),
        "Average Time (ms)": statistics.mean(greedy_times) * 1000
    },

    {
        "Algorithm": "Dynamic Programming",
        "Best Value": optimal_value,
        "Average Value": optimal_value,
        "Best Weight": total_weight(dp_solution),
        "Average Time (ms)": statistics.mean(dp_times) * 1000
    },

    {
        "Algorithm": "Simulated Annealing",
        "Best Value": max(sa_results),
        "Average Value": statistics.mean(sa_results),
        "Best Weight": total_weight(best_sa_solution),
        "Average Time (ms)": statistics.mean(sa_times) * 1000
    },

    {
        "Algorithm": "Hill Climbing",
        "Best Value": max(hc_results),
        "Average Value": statistics.mean(hc_results),
        "Best Weight": total_weight(best_hc_solution),
        "Average Time (ms)": statistics.mean(hc_times) * 1000
    }

])

results_table["Gap from Optimum"] = (
    optimal_value - results_table["Best Value"]
)

results_table["Best Quality (%)"] = (
    results_table["Best Value"] / optimal_value * 100
)

results_table["Average Quality (%)"] = (
    results_table["Average Value"] / optimal_value * 100
)

print("\n========== FOUR ALGORITHMS COMPARISON ==========")

print(
    results_table.round(2).to_string(index=False)
)


# ==========================================
# 12. بررسی پایداری SA و Hill Climbing
# ==========================================

stability_table = pd.DataFrame([

    {
        "Algorithm": "Simulated Annealing",
        "Best": max(sa_results),
        "Worst": min(sa_results),
        "Mean": statistics.mean(sa_results),
        "Std": statistics.pstdev(sa_results),
        "Optimal Hits": sum(
            value == optimal_value
            for value in sa_results
        ),
        "Optimal Hit Rate (%)": (
            sum(value == optimal_value for value in sa_results)
            / RUNS * 100
        )
    },

    {
        "Algorithm": "Hill Climbing",
        "Best": max(hc_results),
        "Worst": min(hc_results),
        "Mean": statistics.mean(hc_results),
        "Std": statistics.pstdev(hc_results),
        "Optimal Hits": sum(
            value == optimal_value
            for value in hc_results
        ),
        "Optimal Hit Rate (%)": (
            sum(value == optimal_value for value in hc_results)
            / RUNS * 100
        )
    }

])

print("\n========== STABILITY TEST ==========")

print(
    stability_table.round(2).to_string(index=False)
)


# ==========================================
# 13. نمودار بهترین جواب‌ها
# ==========================================

plt.figure(figsize=(10, 5))

plt.bar(
    results_table["Algorithm"],
    results_table["Best Value"]
)

plt.axhline(
    optimal_value,
    linestyle="--",
    label=f"Optimal Value = {optimal_value}"
)

plt.title("Best Solution Value Comparison")
plt.ylabel("Total Value")
plt.xticks(rotation=15)
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.show()


# ==========================================
# 14. نمودار زمان اجرا
# ==========================================

plt.figure(figsize=(10, 5))

plt.bar(
    results_table["Algorithm"],
    results_table["Average Time (ms)"]
)

plt.title("Average Execution Time Comparison")
plt.ylabel("Time (milliseconds)")
plt.xticks(rotation=15)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.show()


# ==========================================
# 15. نمودار همگرایی
# ==========================================

plt.figure(figsize=(10, 5))

plt.plot(
    sa_first_history,
    label="Simulated Annealing"
)

plt.plot(
    hc_first_history,
    label="Hill Climbing"
)

plt.axhline(
    optimal_value,
    linestyle="--",
    label="DP Optimal Value"
)

plt.title("Convergence Comparison")
plt.xlabel("Iteration")
plt.ylabel("Best Value Found")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# ==========================================
# 16. نمودار پراکندگی نتایج 20 اجرا
# ==========================================

plt.figure(figsize=(10, 5))

plt.plot(
    range(1, RUNS + 1),
    sa_results,
    marker="o",
    label="Simulated Annealing"
)

plt.plot(
    range(1, RUNS + 1),
    hc_results,
    marker="s",
    label="Hill Climbing"
)

plt.axhline(
    optimal_value,
    linestyle="--",
    label="DP Optimal Value"
)

plt.title("Results Across 20 Independent Runs")
plt.xlabel("Run Number")
plt.ylabel("Solution Value")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# ==========================================
# 17. بررسی اعتبار جواب‌ها
# ==========================================

print("\n========== SOLUTION VALIDATION ==========")

solutions_to_check = {
    "Greedy": greedy_solution,
    "Dynamic Programming": dp_solution,
    "Simulated Annealing": best_sa_solution,
    "Hill Climbing": best_hc_solution
}

for name, solution in solutions_to_check.items():

    print(
        name,
        "| Weight:", total_weight(solution),
        "| Value:", total_value(solution),
        "| Valid:", is_valid(solution)
    )

    assert is_valid(solution), (
        f"{name} produced an invalid solution!"
    )

    assert total_value(solution) <= optimal_value, (
        f"{name} exceeded the DP optimum!"
    )

print("\nAll solutions passed validation.")

print("\nExperiment completed successfully.")
