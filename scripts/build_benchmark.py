#!/usr/bin/env python3
"""Build and programmatically verify a 40-item multi-category reasoning benchmark."""

import json
import math
from itertools import permutations
from pathlib import Path


def verify_and_build():
    items = []

    # =========================================================================
    # Category 1: Multi-Step Arithmetic & Word Problems (10 items)
    # =========================================================================

    # A01: Compounding discount + tax + coupon
    p = 240
    p_after_disc = p * 0.75  # 180
    p_after_coupon = p_after_disc - 15  # 165
    p_final = p_after_coupon * 1.08  # 178.2 -> let's use exact integer
    # Let's pick p = 320, 25% off -> 240, -$40 coupon -> 200, +12% tax -> 224, buy 3 -> 672
    a01 = int(((320 * 0.75) - 40) * 1.12 * 3)
    assert a01 == 672
    items.append({
        "id": "AR01",
        "category": "arithmetic",
        "question": (
            "A jacket originally costs $320. During a sale, its price is reduced by 25%. "
            "After that discount, a $40 store coupon is subtracted from the discounted price. "
            "Finally, a 12% sales tax is applied to the remaining amount. "
            "What is the total cost in dollars for buying 3 identical jackets under these exact terms? "
            "Give only the integer number."
        ),
        "answer": "672",
    })

    # A02: Work rate with staggered start
    # Pipe A fills in 12h (rate 1/12), Pipe B fills in 18h (rate 1/18), Drain C empties in 36h (rate -1/36).
    # First 3 hours only A and B run: 3 * (1/12 + 1/18) = 3 * (5/36) = 15/36.
    # Remaining: 21/36. Then A, B, C all open: net rate = 1/12 + 1/18 - 1/36 = 4/36 = 1/9 per hour.
    # Additional hours = (21/36) / (4/36) = 5.25 hours -> 5h 15m -> total 8.25h = 495 minutes.
    rem = 1 - 3 * (1/12 + 1/18)
    net = 1/12 + 1/18 - 1/36
    total_mins = round((3 + rem / net) * 60)
    assert total_mins == 495
    items.append({
        "id": "AR02",
        "category": "arithmetic",
        "question": (
            "Pipe A can fill an empty tank in 12 hours, Pipe B can fill it in 18 hours, "
            "and Drain C can empty a full tank in 36 hours. Pipes A and B are opened together "
            "into an empty tank for 3 hours while Drain C is closed. After 3 hours, Drain C is "
            "also opened while A and B remain open. How many total minutes from the very start "
            "does it take to fill the tank completely? Give only the integer number."
        ),
        "answer": "495",
    })

    # A03: Sequential transfers
    # Alice, Bob, Carol start with 120, 80, 100.
    # Step 1: Alice gives 1/4 of hers to Bob. (A=90, B=110, C=100)
    # Step 2: Bob gives 2/5 of his current amount to Carol. (B=66, C=144)
    # Step 3: Carol gives 1/3 of her current amount to Alice. (C=96, A=138)
    # Difference between Alice and Bob at the end: 138 - 66 = 72
    a, b, c = 120, 80, 100
    t1 = a // 4; a -= t1; b += t1
    t2 = (b * 2) // 5; b -= t2; c += t2
    t3 = c // 3; c -= t3; a += t3
    assert a == 138 and b == 66 and c == 96 and (a - b) == 72
    items.append({
        "id": "AR03",
        "category": "arithmetic",
        "question": (
            "Alice, Bob, and Carol start with 120, 80, and 100 marbles respectively. "
            "First, Alice gives 1/4 of her marbles to Bob. Next, Bob gives 2/5 of his new total to Carol. "
            "Finally, Carol gives 1/3 of her new total to Alice. "
            "At the end, how many more marbles does Alice have than Bob? Give only the integer number."
        ),
        "answer": "72",
    })

    # A04: Weighted average / mixture
    # Solution X: 40L at 15% salt (6L salt). Solution Y: 60L at 40% salt (24L salt).
    # Mixed: 100L with 30L salt. Evaporate 25L pure water -> 75L with 30L salt -> 40% salt.
    # Then add 25L of 20% salt (5L salt) -> 100L with 35L salt -> 35%.
    salt = 40 * 0.15 + 60 * 0.40 + 25 * 0.20
    vol = 40 + 60 - 25 + 25
    pct = round(100 * salt / vol)
    assert pct == 35
    items.append({
        "id": "AR04",
        "category": "arithmetic",
        "question": (
            "A chemist mixes 40 liters of a 15% salt solution with 60 liters of a 40% salt solution. "
            "Then, 25 liters of pure water are evaporated from the mixture. "
            "Finally, 25 liters of a 20% salt solution are added. "
            "What is the final salt concentration as a whole-number percentage (without the % sign)?"
        ),
        "answer": "35",
    })

    # A05: Relative speed + meeting + dog running
    # Trains 420 km apart, speeds 65 km/h and 75 km/h -> meet in 420/140 = 3h.
    # Wait: make it slightly trickier: Train A leaves at 08:00 at 60 km/h, Train B leaves at 09:30 at 90 km/h
    # from 540 km away. By 09:30, A has covered 90 km, remaining = 450 km.
    # Combined speed = 150 km/h -> meet in 3h (at 12:30).
    # Drone starts at 09:30 flying back and forth at 120 km/h until they meet -> 120 * 3 = 360 km.
    # Ask: total distance traveled by Train A when they meet = 60 * 4.5 = 270 km.
    dist_a = int(60 * (1.5 + (540 - 90) / (60 + 90)))
    assert dist_a == 270
    items.append({
        "id": "AR05",
        "category": "arithmetic",
        "question": (
            "Stations P and Q are 540 km apart. Train A departs Station P toward Q at 08:00 traveling at 60 km/h. "
            "Train B departs Station Q toward P at 09:30 traveling at 90 km/h. "
            "How many kilometers from Station P are the two trains when they meet? Give only the integer number."
        ),
        "answer": "270",
    })

    # A06: Age system
    # Currently: M = 3S + 4. In 6 years: M + 6 = 2(S + 6) + 7 => 3S + 10 = 2S + 19 => S = 9, M = 31.
    # Sum of their ages 4 years ago: (31-4) + (9-4) = 27 + 5 = 32.
    for s in range(1, 100):
        m = 3 * s + 4
        if m + 6 == 2 * (s + 6) + 7:
            a06 = (m - 4) + (s - 4)
    assert a06 == 32
    items.append({
        "id": "AR06",
        "category": "arithmetic",
        "question": (
            "Today, Maya is 4 years older than three times Sam's age. "
            "Six years from now, Maya will be 7 years older than twice Sam's age at that time. "
            "What was the sum of Maya's and Sam's ages 4 years ago? Give only the integer number."
        ),
        "answer": "32",
    })

    # A07: Tiered pricing
    # Electricity: first 100 kWh at $0.12, next 150 kWh (101-250) at $0.18, above 250 at $0.25.
    # Usage = 340 kWh -> 100*0.12 + 150*0.18 + 90*0.25 = 12 + 27 + 22.5 = 61.5.
    # Make integer: usage = 360 kWh -> 12 + 27 + 110*0.25 = 66.5; usage = 370 -> 12+27+120*0.25 = 69.
    bill = round(100 * 0.12 + 150 * 0.18 + 120 * 0.25)
    assert bill == 69
    items.append({
        "id": "AR07",
        "category": "arithmetic",
        "question": (
            "A utility company charges $0.12 per kWh for the first 100 kWh, "
            "$0.18 per kWh for the next 150 kWh (from 101 to 250 kWh), "
            "and $0.25 per kWh for all usage above 250 kWh. "
            "If a household uses 370 kWh in a month, what is its total bill in dollars? "
            "Give only the integer number."
        ),
        "answer": "69",
    })

    # A08: Combinatorics with constraint
    # Committee of 4 from 5 engineers and 4 designers, must have at least 2 engineers and at least 1 designer.
    # Cases: (3E,1D) = C(5,3)*C(4,1) = 10*4=40; (2E,2D) = C(5,2)*C(4,2) = 10*6=60. Total = 100.
    a08 = math.comb(5, 3) * math.comb(4, 1) + math.comb(5, 2) * math.comb(4, 2)
    assert a08 == 100
    items.append({
        "id": "AR08",
        "category": "arithmetic",
        "question": (
            "A team of 4 people is to be selected from 5 engineers and 4 designers. "
            "The team must include at least 2 engineers and at least 1 designer. "
            "How many different valid teams can be formed? Give only the integer number."
        ),
        "answer": "100",
    })

    # A09: Inventory & profit margin
    # Buys 80 books at $15 each ($1200). Sells 50 at $24 ($1200), 20 at $18 ($360), 6 at $10 ($60), 4 damaged ($0).
    # Net profit = 1200 + 360 + 60 - 1200 = 420.
    a09 = 50 * 24 + 20 * 18 + 6 * 10 - 80 * 15
    assert a09 == 420
    items.append({
        "id": "AR09",
        "category": "arithmetic",
        "question": (
            "A bookstore buys 80 hardcover books at $15 each. It sells 50 of them at $24 each, "
            "20 of them at $18 each, and 6 of them at a clearance price of $10 each. "
            "The remaining 4 books are water-damaged and discarded for $0. "
            "What is the bookstore's net profit in dollars? Give only the integer number."
        ),
        "answer": "420",
    })

    # A10: LCM + remainder scheduling
    # Smallest integer N > 50 such that N % 4 == 3, N % 5 == 2, N % 6 == 5
    # Wait: check solutions
    sols = [n for n in range(51, 500) if n % 4 == 3 and n % 5 == 2 and n % 6 == 5]
    assert sols[0] == 107
    items.append({
        "id": "AR10",
        "category": "arithmetic",
        "question": (
            "Find the smallest integer strictly greater than 50 that leaves a remainder of 3 when divided by 4, "
            "a remainder of 2 when divided by 5, and a remainder of 5 when divided by 6. "
            "Give only the integer number."
        ),
        "answer": "107",
    })

    # =========================================================================
    # Category 2: Logical Deduction & Constraint Satisfaction (10 items)
    # =========================================================================

    # LG01: 5-person linear ordering
    # People: A, B, C, D, E in positions 1..5 (left to right)
    # 1. A is immediately to the left of B (pos[A] + 1 == pos[B])
    # 2. C is somewhere to the right of D (pos[C] > pos[D])
    # 3. E is not at either end (pos[E] in {2,3,4})
    # 4. There is exactly one person between D and A (|pos[D] - pos[A]| == 2)
    # 5. C is at position 5
    valid = []
    for perm in permutations(["A", "B", "C", "D", "E"]):
        pos = {p: i + 1 for i, p in enumerate(perm)}
        if (pos["A"] + 1 == pos["B"] and pos["C"] > pos["D"] and pos["E"] in {2, 3, 4}
                and abs(pos["D"] - pos["A"]) == 2 and pos["C"] == 5 and pos["D"] < pos["A"]):
            valid.append(perm)
    assert len(valid) == 1, f"Expected 1, got {valid}"
    # valid[0] = ('D', 'E', 'A', 'B', 'C') -> middle person (pos 3) is A!
    assert valid[0][2] == "A"
    items.append({
        "id": "LG01",
        "category": "logic",
        "question": (
            "Five people—Alice (A), Ben (B), Clara (C), David (D), and Eva (E)—stand in a line from position 1 (left) to position 5 (right). "
            "1) A stands immediately to the left of B. "
            "2) C is at position 5. "
            "3) E is not at either end (not position 1 or 5). "
            "4) There is exactly one person standing between D and A, with D to the left of A. "
            "Who is standing in the middle (position 3)? Answer with a single capital letter (A, B, C, D, or E)."
        ),
        "answer": "A",
    })

    # LG02: Knights (always truth) & Knaves (always lie)
    # Three inhabitants P, Q, R.
    # P says: "Q is a Knight."
    # Q says: "P and R are of the same type."
    # R says: "Exactly one of us three is a Knight."
    kk_sols = []
    for p_k in [True, False]:
        for q_k in [True, False]:
            for r_k in [True, False]:
                p_stmt = q_k
                q_stmt = (p_k == r_k)
                r_stmt = (int(p_k) + int(q_k) + int(r_k) == 1)
                if (p_stmt == p_k) and (q_stmt == q_k) and (r_stmt == r_k):
                    kk_sols.append((p_k, q_k, r_k))
    assert len(kk_sols) == 1, f"Expected 1, got {kk_sols}"
    assert kk_sols[0] == (False, False, True)
    items.append({
        "id": "LG02",
        "category": "logic",
        "question": (
            "On an island, every inhabitant is either a Knight (who always tells the truth) or a Knave (who always lies). "
            "Three inhabitants—P, Q, and R—make the following statements: "
            "P says: 'Q is a Knight.' "
            "Q says: 'P and R are of the same type.' "
            "R says: 'Exactly one of us three is a Knight.' "
            "Which single inhabitant is a Knight? Answer with a single capital letter (P, Q, or R)."
        ),
        "answer": "R",
    })

    # LG03: 3-set Inclusion-Exclusion
    # 100 students: 52 Python (P), 45 Java (J), 38 C++ (C).
    # P&J = 18, P&C = 15, J&C = 12, P&J&C = 6.
    # How many study NONE? 100 - (52 + 45 + 38 - 18 - 15 - 12 + 6) = 100 - 96 = 4.
    # Wait, how many study EXACTLY ONE language?
    # Only P = 52 - 18 - 15 + 6 = 25; Only J = 45 - 18 - 12 + 6 = 21; Only C = 38 - 15 - 12 + 6 = 17. Sum = 63.
    only_one = (52 - 18 - 15 + 6) + (45 - 18 - 12 + 6) + (38 - 15 - 12 + 6)
    assert only_one == 63
    items.append({
        "id": "LG03",
        "category": "logic",
        "question": (
            "In a class of 100 computer science students, 52 know Python, 45 know Java, and 38 know C++. "
            "Moreover, 18 know both Python and Java, 15 know both Python and C++, 12 know both Java and C++, "
            "and 6 know all three languages. "
            "How many students know EXACTLY ONE of these three languages? Give only the integer number."
        ),
        "answer": "63",
    })

    # LG04: 4-box puzzle (only one statement is true)
    # 4 boxes: 1, 2, 3, 4. Exactly one has gold.
    # Box 1 says: "Gold is in Box 2."
    # Box 2 says: "Gold is not in Box 4."
    # Box 3 says: "Gold is not in Box 3."
    # Box 4 says: "Box 2's statement is false."
    # Exactly ONE statement is true.
    box_sols = []
    for g in [1, 2, 3, 4]:
        s1 = (g == 2)
        s2 = (g != 4)
        s3 = (g != 3)
        s4 = (not s2)
        if sum([s1, s2, s3, s4]) == 1:
            box_sols.append(g)
    # Check if unique:
    # g=1: F,T,T,F (2); g=2: T,T,T,F (3); g=3: F,T,F,F (1); g=4: F,F,T,T (2) -> UNIQUE! g=3!
    assert box_sols == [3], f"Got {box_sols}"
    items.append({
        "id": "LG04",
        "category": "logic",
        "question": (
            "Gold is hidden inside exactly one of four boxes numbered 1, 2, 3, and 4. Each box has a label: "
            "Box 1: 'The gold is in Box 2.' "
            "Box 2: 'The gold is not in Box 4.' "
            "Box 3: 'The gold is not in Box 3.' "
            "Box 4: 'Box 2's label is false.' "
            "If EXACTLY ONE of the four labels is true, which box contains the gold? Give only the integer (1, 2, 3, or 4)."
        ),
        "answer": "3",
    })

    # LG05: Scheduling with prerequisites & conflicts
    # 5 talks: M, N, O, P, Q on Mon(1)..Fri(5).
    # 1. Q is on Tuesday (day 2)
    # 2. O is immediately after P (O == P + 1)
    # 3. M is before N (M < N)
    # 4. N is not on Friday (N != 5)
    # 5. P is after Q (P > Q)
    sched = []
    for perm in permutations(["M", "N", "O", "P", "Q"]):
        day = {t: i + 1 for i, t in enumerate(perm)}
        if (day["Q"] == 2 and day["O"] == day["P"] + 1 and day["M"] < day["N"]
                and day["N"] != 5 and day["P"] > day["Q"]):
            sched.append(perm)
    assert len(sched) == 1, f"Got {sched}"
    lg05_ans = sched[0][4]  # Friday talk -> O
    assert lg05_ans == "O"
    items.append({
        "id": "LG05",
        "category": "logic",
        "question": (
            "Five talks—M, N, O, P, and Q—are scheduled one per day from Monday (day 1) to Friday (day 5). "
            "1) Q is on Tuesday (day 2). "
            "2) O is scheduled the day immediately after P. "
            "3) M is scheduled earlier in the week than N. "
            "4) N is not on Friday. "
            "5) P is scheduled later in the week than Q. "
            "Which talk is scheduled on Friday? Answer with a single capital letter (M, N, O, P, or Q)."
        ),
        "answer": lg05_ans,
    })

    # LG06: Propositional logic implication chain
    # Variables: A, B, C, D, E in {T, F}
    # 1. A -> B
    # 2. B -> ~C
    # 3. D -> C
    # 4. ~E -> D
    # 5. A is True
    # Which of {B, C, D, E} must be True? B=T, C=F, D=F, E=T -> count of True among {A,B,C,D,E} is 3!
    prop_sols = []
    for A in [True]:
        for B in [True, False]:
            for C in [True, False]:
                for D in [True, False]:
                    for E in [True, False]:
                        if ((not A or B) and (not B or not C) and (not D or C) and (E or D)):
                            prop_sols.append((A, B, C, D, E))
    assert len(prop_sols) == 1
    assert sum(prop_sols[0]) == 3
    items.append({
        "id": "LG06",
        "category": "logic",
        "question": (
            "Suppose five boolean variables A, B, C, D, and E satisfy all of the following rules: "
            "1) If A is true, then B is true. "
            "2) If B is true, then C is false. "
            "3) If D is true, then C is true. "
            "4) If E is false, then D is true. "
            "5) A is true. "
            "How many of the five variables (A, B, C, D, E) are true? Give only the integer number."
        ),
        "answer": "3",
    })

    # LG07: Comparative weights
    # 5 gems: Ruby(R), Sapphire(S), Topaz(T), Opal(O), Jade(J), distinct weights 1..5.
    # R > S, T < O, J > R, S > O => J > R > S > O > T (unique!)
    # Ask: second lightest gem -> O (Opal). Let's make it slightly trickier:
    # 1) R is heavier than S but lighter than J.
    # 2) O is heavier than T.
    # 3) S is heavier than O.
    # Ask: Which gem is the second lightest? Answer: O
    w_sols = []
    for perm in permutations(["R", "S", "T", "O", "J"]):
        w = {g: i + 1 for i, g in enumerate(perm)}  # 1 lightest .. 5 heaviest
        if w["S"] < w["R"] < w["J"] and w["O"] > w["T"] and w["S"] > w["O"]:
            w_sols.append(perm)
    assert len(w_sols) == 1 and w_sols[0][1] == "O"
    items.append({
        "id": "LG07",
        "category": "logic",
        "question": (
            "Five gems—Ruby (R), Sapphire (S), Topaz (T), Opal (O), and Jade (J)—all have different weights. "
            "1) Ruby is heavier than Sapphire, but lighter than Jade. "
            "2) Opal is heavier than Topaz. "
            "3) Sapphire is heavier than Opal. "
            "Which gem is the second lightest? Answer with a single capital letter (R, S, T, O, or J)."
        ),
        "answer": "O",
    })

    # LG08: Round-robin tournament points
    # 4 teams A,B,C,D play each other once (6 games). Win=3, Draw=1, Loss=0.
    # A has 7 pts (2W 1D), B has 5 pts (1W 2D), C has 3 pts (1W 0D 2L or 0W 3D).
    # Wait: total wins = total losses. Let's enumerate valid D scores!
    d_scores = set()
    # Outcomes for each of 6 pairs: (A,B),(A,C),(A,D),(B,C),(B,D),(C,D) in {30, 11, 03}
    pairs = [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
    def bt(idx, pts):
        if idx == 6:
            if pts[0] == 7 and pts[1] == 5 and pts[2] == 3:
                d_scores.add(pts[3])
            return
        u, v = pairs[idx]
        for du, dv in [(3,0), (1,1), (0,3)]:
            pts[u] += du; pts[v] += dv
            bt(idx+1, pts)
            pts[u] -= du; pts[v] -= dv
    bt(0, [0,0,0,0])
    # Check if unique when we also say C had 0 draws:
    d_scores_nodraw_c = set()
    def bt2(idx, pts, c_draws):
        if idx == 6:
            if pts[0] == 7 and pts[1] == 5 and pts[2] == 3 and c_draws == 0:
                d_scores_nodraw_c.add(pts[3])
            return
        u, v = pairs[idx]
        for du, dv in [(3,0), (1,1), (0,3)]:
            pts[u] += du; pts[v] += dv
            bt2(idx+1, pts, c_draws + (1 if du == 1 and (u == 2 or v == 2) else 0))
            pts[u] -= du; pts[v] -= dv
    bt2(0, [0,0,0,0], 0)
    assert d_scores_nodraw_c == {1}, f"Got {d_scores_nodraw_c}"
    items.append({
        "id": "LG08",
        "category": "logic",
        "question": (
            "Four teams (A, B, C, and D) play a single round-robin tournament where every pair of teams plays once. "
            "A win earns 3 points, a draw earns 1 point, and a loss earns 0 points. "
            "At the end of the tournament, Team A has 7 points, Team B has 5 points, Team C has 3 points, "
            "and Team C had no draws. How many points does Team D have? Give only the integer number."
        ),
        "answer": "1",
    })

    # LG09: Family relation / age-parity logic -> let's do a crisp 4x4 assignment puzzle
    # 4 friends: K, L, M, N live in Red, Blue, Green, Yellow houses (1 each).
    # 1) K does not live in Red or Blue.
    # 2) L lives in neither Green nor Yellow.
    # 3) M lives in Blue.
    # 4) N does not live in Green.
    # Unique: M=Blue -> L=Red -> K=Green -> N=Yellow!
    h_sols = []
    for perm in permutations(["Red", "Blue", "Green", "Yellow"]):
        h = dict(zip(["K", "L", "M", "N"], perm))
        if h["K"] not in {"Red", "Blue"} and h["L"] not in {"Green", "Yellow"} and h["M"] == "Blue" and h["N"] != "Green":
            h_sols.append(h)
    assert len(h_sols) == 1 and h_sols[0]["N"] == "Yellow"
    items.append({
        "id": "LG09",
        "category": "logic",
        "question": (
            "Four friends—K, L, M, and N—each live in a different colored house: Red, Blue, Green, or Yellow. "
            "1) K does not live in the Red or Blue house. "
            "2) L lives in neither the Green nor the Yellow house. "
            "3) M lives in the Blue house. "
            "4) N does not live in the Green house. "
            "What color house does N live in? Answer with one word (Red, Blue, Green, or Yellow)."
        ),
        "answer": "Yellow",
    })

    # LG10: Day-of-week modular logic
    # "If the day after tomorrow is 3 days before Thursday, what day was 10 days before yesterday?"
    # Let Mon=0, Tue=1, Wed=2, Thu=3, Fri=4, Sat=5, Sun=6.
    # day_after_tomorrow = (today + 2) % 7 = (3 - 3) % 7 = 0 (Mon) => today = 5 (Sat).
    # 10 days before yesterday = (today - 1 - 10) % 7 = (5 - 11) % 7 = 1 (Tuesday).
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    today = (3 - 3 - 2) % 7  # 5 = Saturday
    target_day = days[(today - 1 - 10) % 7]
    assert target_day == "Tuesday"
    items.append({
        "id": "LG10",
        "category": "logic",
        "question": (
            "If the day after tomorrow is 3 days before Thursday, "
            "what day of the week was 10 days before yesterday? "
            "Answer with a single capitalized weekday name (e.g., Monday)."
        ),
        "answer": "Tuesday",
    })

    # =========================================================================
    # Category 3: Algorithmic State Tracking & Discrete Math (10 items)
    # =========================================================================

    # AL01: Loop state trace
    x = 1
    for i in range(1, 9):
        if i % 3 == 0:
            x = x * 2 - 1
        elif i % 2 == 0:
            x = x + i
        else:
            x = x + 3
    assert x == 46
    items.append({
        "id": "AL01",
        "category": "algorithmic",
        "question": (
            "Start with x = 1. For i = 1, 2, 3, 4, 5, 6, 7, 8 in order, apply the FIRST matching rule: "
            "- If i is divisible by 3, replace x with (2 * x - 1). "
            "- Else if i is even, replace x with (x + i). "
            "- Else, replace x with (x + 3). "
            "What is the final value of x after i = 8? Give only the integer number."
        ),
        "answer": "46",
    })

    # AL02: Stack simulation
    stack = []
    ops = [("push", 4), ("push", 7), ("push", 2), ("pop",), ("push", 5), ("add",), ("push", 3), ("mul",), ("push", 6), ("sub",)]
    # add: pop a, pop b, push b+a; mul: pop a, pop b, push b*a; sub: pop a, pop b, push b-a
    for op in ops:
        if op[0] == "push": stack.append(op[1])
        elif op[0] == "pop": stack.pop()
        elif op[0] == "add": a, b = stack.pop(), stack.pop(); stack.append(b + a)
        elif op[0] == "mul": a, b = stack.pop(), stack.pop(); stack.append(b * a)
        elif op[0] == "sub": a, b = stack.pop(), stack.pop(); stack.append(b - a)
    assert stack == [4, 30] and sum(stack) == 34
    items.append({
        "id": "AL02",
        "category": "algorithmic",
        "question": (
            "Start with an empty stack. Execute these operations in order: "
            "PUSH 4, PUSH 7, PUSH 2, POP, PUSH 5, ADD, PUSH 3, MUL, PUSH 6, SUB. "
            "Here, POP removes the top element; ADD pops the top two elements (top = a, second = b) and pushes (b + a); "
            "MUL pops a then b and pushes (b * a); SUB pops a then b and pushes (b - a). "
            "What is the sum of all numbers remaining in the stack at the end? Give only the integer number."
        ),
        "answer": "34",
    })

    # AL03: Bitwise XOR and shift
    val = ((45 ^ 27) << 2) - (45 & 27)
    # 45 = 101101, 27 = 011011 -> XOR = 110110 = 54; <<2 = 216; AND = 001001 = 9; 216 - 9 = 207
    assert val == 207
    items.append({
        "id": "AL03",
        "category": "algorithmic",
        "question": (
            "Compute the integer value of ((45 XOR 27) << 2) - (45 AND 27), "
            "where XOR and AND are bitwise operators and << 2 is a left bit shift by 2 positions. "
            "Give only the integer number."
        ),
        "answer": "207",
    })

    # AL04: Grid robot movement
    # Starts at (0,0) facing North (0,1). Commands: F3, R, F2, R, F1, L, F4, L, F5.
    # Return Manhattan distance from (0,0).
    x, y = 0, 0
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # N, E, S, W
    d = 0
    for cmd in [("F", 3), ("R", 1), ("F", 2), ("R", 1), ("F", 1), ("L", 1), ("F", 4), ("L", 1), ("F", 5)]:
        if cmd[0] == "F":
            x += dirs[d][0] * cmd[1]
            y += dirs[d][1] * cmd[1]
        elif cmd[0] == "R":
            d = (d + 1) % 4
        elif cmd[0] == "L":
            d = (d - 1) % 4
    manhattan = abs(x) + abs(y)
    assert (x, y) == (6, 7) and manhattan == 13
    items.append({
        "id": "AL04",
        "category": "algorithmic",
        "question": (
            "A robot starts at (0, 0) on a 2D grid facing North. It executes the following commands in order: "
            "move forward 3, turn right 90 degrees, move forward 2, turn right 90 degrees, move forward 1, "
            "turn left 90 degrees, move forward 4, turn left 90 degrees, move forward 5. "
            "What is the robot's final Manhattan distance (|x| + |y|) from the origin (0, 0)? Give only the integer number."
        ),
        "answer": "13",
    })

    # AL05: Recurrence relation
    # f(0)=2, f(1)=3, f(n) = 2*f(n-1) - f(n-2) + n for n >= 2. Find f(7).
    f = [2, 3]
    for n in range(2, 8):
        f.append(2 * f[n - 1] - f[n - 2] + n)
    assert f[7] == 86
    items.append({
        "id": "AL05",
        "category": "algorithmic",
        "question": (
            "A sequence is defined by f(0) = 2, f(1) = 3, and f(n) = 2*f(n-1) - f(n-2) + n for all n >= 2. "
            "What is the value of f(7)? Give only the integer number."
        ),
        "answer": "86",
    })

    # AL06: Weighted graph shortest path
    # Directed graph nodes S, A, B, C, D, T:
    # S->A:4, S->B:2, A->C:3, B->A:1, B->D:7, A->D:5, C->T:4, D->C:1, D->T:2, C->D:1
    edges = {
        "S": [("A", 4), ("B", 2)],
        "A": [("C", 3), ("D", 5)],
        "B": [("A", 1), ("D", 7)],
        "C": [("T", 4), ("D", 1)],
        "D": [("T", 2)],
        "T": [],
    }
    dist = {k: 10**9 for k in edges}
    dist["S"] = 0
    for _ in range(len(edges)):
        for u in edges:
            for v, w in edges[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
    # S->B(2)->A(3)->C(6)->D(7)->T(9) vs S->B(2)->A(3)->D(8)->T(10) vs S->B(2)->A(3)->C(6)->T(10)
    assert dist["T"] == 9
    items.append({
        "id": "AL06",
        "category": "algorithmic",
        "question": (
            "In a directed weighted graph with edges: "
            "S->A (4), S->B (2), B->A (1), B->D (7), A->C (3), A->D (5), C->D (1), C->T (4), D->T (2). "
            "What is the length of the shortest path from S to T? Give only the integer number."
        ),
        "answer": "9",
    })

    # AL07: Modular exponentiation
    al07 = pow(3, 19, 13)
    assert al07 == 3
    items.append({
        "id": "AL07",
        "category": "algorithmic",
        "question": (
            "What is the remainder when 3^19 (3 raised to the 19th power) is divided by 13? "
            "Give only the integer number."
        ),
        "answer": "3",
    })

    # AL08: Base conversion arithmetic
    # Convert 101101_2 + 234_5 into base 10.
    al08 = int("101101", 2) + int("234", 5)  # 45 + 69 = 114
    assert al08 == 114
    items.append({
        "id": "AL08",
        "category": "algorithmic",
        "question": (
            "Add the binary number 101101 (base 2) and the base-5 number 234 (base 5). "
            "Express the sum in standard decimal (base 10). Give only the integer number."
        ),
        "answer": "114",
    })

    # AL09: Counting grid paths with a blocked cell
    # 4x4 grid of steps from (0,0) to (3,3) (moving only Right or Up), with (1,2) blocked.
    dp = [[0] * 4 for _ in range(4)]
    dp[0][0] = 1
    for i in range(4):
        for j in range(4):
            if (i, j) == (1, 2):
                dp[i][j] = 0
                continue
            if i > 0: dp[i][j] += dp[i - 1][j]
            if j > 0: dp[i][j] += dp[i][j - 1]
    assert dp[3][3] == 11
    items.append({
        "id": "AL09",
        "category": "algorithmic",
        "question": (
            "How many shortest paths are there from (0, 0) to (3, 3) on an integer grid, "
            "moving only 1 unit Right (+1, 0) or 1 unit Up (0, +1) at each step, "
            "if the point (1, 2) is blocked and cannot be visited? Give only the integer number."
        ),
        "answer": "11",
    })

    # AL10: Array / sorting swap count (inversions)
    arr = [5, 2, 6, 1, 4, 3]
    inv = sum(1 for i in range(len(arr)) for j in range(i + 1, len(arr)) if arr[i] > arr[j])
    assert inv == 9
    items.append({
        "id": "AL10",
        "category": "algorithmic",
        "question": (
            "Consider the array [5, 2, 6, 1, 4, 3]. "
            "How many inversions (pairs of indices i < j such that arr[i] > arr[j]) does this array contain? "
            "Give only the integer number."
        ),
        "answer": "9",
    })

    # =========================================================================
    # Category 4: Counterfactual & Cognitive Reflection Traps (10 items)
    # =========================================================================

    # CF01: Modified bat-and-ball
    # A notebook and a pen cost $3.40 total. Notebook costs $2.80 more than pen. Pen in cents?
    # p + (p + 280) = 340 => 2p = 60 => p = 30 cents.
    assert 30 + (30 + 280) == 340
    items.append({
        "id": "CF01",
        "category": "counterfactual",
        "question": (
            "A notebook and a pen together cost $3.40. The notebook costs $2.80 more than the pen. "
            "How many cents does the pen cost? Give only the integer number."
        ),
        "answer": "30",
    })

    # CF02: Modified lily pad (triples every day, not doubles!)
    # Patch TRIPLES in size every day. Takes 20 days to cover the entire lake.
    # How many days to cover 1/9 of the lake? 20 - 2 = 18 days!
    assert 3 ** 2 == 9 and (20 - 2) == 18
    items.append({
        "id": "CF02",
        "category": "counterfactual",
        "question": (
            "In a lake, a patch of lily pads TRIPLES in area every day (not doubles). "
            "If it takes 20 days for the patch to cover the entire lake, "
            "how many days did it take to cover 1/9 of the lake? Give only the integer number."
        ),
        "answer": "18",
    })

    # CF03: Modified widget machines (non-identical scaling!)
    # 6 machines take 6 minutes to make 6 widgets -> 1 machine makes 1 widget in 6 min.
    # How many minutes for 12 machines to make 36 widgets? 36/12 = 3 widgets per machine -> 3 * 6 = 18 min!
    assert (36 // 12) * 6 == 18
    items.append({
        "id": "CF03",
        "category": "counterfactual",
        "question": (
            "If 6 identical machines take 6 minutes to produce 6 widgets in total, "
            "how many minutes would it take 12 of those machines to produce 36 widgets? "
            "Give only the integer number."
        ),
        "answer": "18",
    })

    # CF04: Snail in a well (final day escape trap!)
    # Well is 23 meters deep. Climbs 5m by day, slips 3m by night.
    # Day 9 end: after 9 days it's at 18m? Wait simulate carefully!
    h = 0
    day = 0
    while True:
        day += 1
        h += 5
        if h >= 23:
            break
        h -= 3
    assert day == 10
    items.append({
        "id": "CF04",
        "category": "counterfactual",
        "question": (
            "A snail is at the bottom of a 23-meter-deep well. Each day it climbs up 5 meters, "
            "and each night it slips back down 3 meters. On which day does the snail first reach the top of the well? "
            "Give only the integer number."
        ),
        "answer": "10",
    })

    # CF05: Harmonic mean round-trip speed trap
    # Drives uphill 60 km at 30 km/h (2h), returns downhill 60 km at 60 km/h (1h).
    # Average speed = 120 / 3 = 40 km/h (NOT 45!).
    avg_speed = round(120 / (60 / 30 + 60 / 60))
    assert avg_speed == 40
    items.append({
        "id": "CF05",
        "category": "counterfactual",
        "question": (
            "A cyclist rides 60 km uphill at a constant speed of 30 km/h, and immediately rides back down "
            "the same 60 km route at a constant speed of 60 km/h. "
            "What is the cyclist's average speed for the entire round trip in km/h? Give only the integer number."
        ),
        "answer": "40",
    })

    # CF06: Asymmetric percentage increase/decrease trap
    # Price increases by 25%, then decreases by 20% -> 1.25 * 0.80 = 1.00 (0% change!).
    # Let's make it: starts at $200, increases by 50% ($300), decreases by 40% ($180), increases by 10% ($198).
    cf06 = round(200 * 1.50 * 0.60 * 1.10)
    assert cf06 == 198
    items.append({
        "id": "CF06",
        "category": "counterfactual",
        "question": (
            "A stock starts at $200. In Week 1 it rises by 50%. In Week 2 it falls by 40%. "
            "In Week 3 it rises by 10%. What is the stock's price in dollars at the end of Week 3? "
            "Give only the integer number."
        ),
        "answer": "198",
    })

    # CF07: Fencepost / cutting log trap
    # Takes 12 minutes to saw a log into 4 equal pieces (3 cuts -> 4 min/cut).
    # How many minutes to saw an identical log into 7 equal pieces (6 cuts -> 24 min)?
    assert (12 // (4 - 1)) * (7 - 1) == 24
    items.append({
        "id": "CF07",
        "category": "counterfactual",
        "question": (
            "A carpenter takes 12 minutes to saw a wooden log into 4 equal pieces (making one straight cut at a time). "
            "At the same cutting speed, how many minutes will it take to saw an identical log into 7 equal pieces? "
            "Give only the integer number."
        ),
        "answer": "24",
    })

    # CF08: Pigeonhole worst-case socks trap
    # Drawer has 10 red, 8 blue, 6 green, 4 yellow socks.
    # Minimum draws in the dark to guarantee at least 3 socks of the SAME color?
    # Worst case: 2 of each of 4 colors = 8, plus 1 = 9!
    cf08 = 4 * 2 + 1
    assert cf08 == 9
    items.append({
        "id": "CF08",
        "category": "counterfactual",
        "question": (
            "A dark drawer contains 10 red, 8 blue, 6 green, and 4 yellow socks. "
            "What is the minimum number of socks you must pull out without looking to guarantee "
            "that you have at least 3 socks of the same color? Give only the integer number."
        ),
        "answer": "9",
    })

    # CF09: Modified handshake with non-shaking pairs
    # 8 people at a meeting: 4 couples. Everyone shakes hands with everyone EXCEPT themselves and their own partner.
    # Each person shakes 6 hands -> 8 * 6 / 2 = 24 handshakes.
    cf09 = (8 * 6) // 2
    assert cf09 == 24
    items.append({
        "id": "CF09",
        "category": "counterfactual",
        "question": (
            "Four married couples (8 people total) attend a dinner party. "
            "Every person shakes hands once with every other person EXCEPT their own spouse. "
            "How many total handshakes occur? Give only the integer number."
        ),
        "answer": "24",
    })

    # CF10: Race overtaking + dropping position trap
    # Running in a race of 20 people. You overtake the person in 3rd place (now you are 3rd).
    # Then 2 people overtake you (now you are 5th). Then you overtake the person immediately ahead of you (now 4th).
    # What place are you in? 4.
    pos = 3 + 2 - 1
    assert pos == 4
    items.append({
        "id": "CF10",
        "category": "counterfactual",
        "question": (
            "In a 20-person marathon, you overtake the runner who is currently in 3rd place. "
            "A minute later, two runners pass you. Finally, right before the finish line, "
            "you overtake the runner immediately ahead of you. What place do you finish in? "
            "Give only the integer number."
        ),
        "answer": "4",
    })

    assert len(items) == 40
    out_path = Path("/Users/yaoyao/prompt-paper/data/benchmark.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(items, indent=2), encoding="utf-8")
    print(f"Verified and wrote {len(items)} benchmark items to {out_path}")
    for cat in ["arithmetic", "logic", "algorithmic", "counterfactual"]:
        cnt = sum(1 for x in items if x["category"] == cat)
        print(f"  {cat}: {cnt} items")


if __name__ == "__main__":
    verify_and_build()
