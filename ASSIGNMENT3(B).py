import pandas as pd
import gurobipy as gp
from gurobipy import GRB

def solve_kitchen_essentials(csv_file_path="price_response.csv"):
    """
    Reads the 17-week price-response data from the specified CSV file,
    builds a NONLINEAR (quadratic) Gurobi model with 7 price blocks
    (1–2, 3–6, 7–10, 11–12, 13–15, 16, 17) per product,
    enforces the constraints from the attached table,
    and prints the optimal prices and total revenue.
    """

    # 1) Read the CSV file into a DataFrame
    df = pd.read_csv(csv_file_path)

    # We expect 34 rows total: 2 products × 17 weeks
    df_AF = df[df['Product'] == 'ProCook Air Fryer'].sort_values('Week')
    df_IP = df[df['Product'] == 'SmartChef Instant Pot'].sort_values('Week')

    if len(df_AF) != 17 or len(df_IP) != 17:
        raise ValueError("CSV must have 17 rows for each product (ProCook Air Fryer, SmartChef Instant Pot).")

    # Extract arrays in ascending week order (1..17)
    intercept_AF = df_AF['Intercept'].values
    own_AF      = df_AF['Own_Price_Coefficient'].values
    cross_AF    = df_AF['Cross_Price_Coefficient'].values

    intercept_IP = df_IP['Intercept'].values
    own_IP      = df_IP['Own_Price_Coefficient'].values
    cross_IP    = df_IP['Cross_Price_Coefficient'].values

    # 2) Create the Gurobi model
    model = gp.Model("KitchenEssentials_7Blocks")

    # If Gurobi flags nonconvex, you can uncomment this:
    # model.setParam('NonConvex', 2)

    # 3) Define 7 price-block variables for EACH product

    # ProCook Air Fryer
    P_AF_12    = model.addVar(lb=0, name="P_AF_Weeks1_2")
    P_AF_36    = model.addVar(lb=0, name="P_AF_Weeks3_6")
    P_AF_710   = model.addVar(lb=0, name="P_AF_Weeks7_10")
    P_AF_1112  = model.addVar(lb=0, name="P_AF_Weeks11_12")
    P_AF_1315  = model.addVar(lb=0, name="P_AF_Weeks13_15")
    P_AF_16    = model.addVar(lb=0, name="P_AF_Week16")
    P_AF_17    = model.addVar(lb=0, name="P_AF_Week17")

    # SmartChef Instant Pot
    P_IP_12    = model.addVar(lb=0, name="P_IP_Weeks1_2")
    P_IP_36    = model.addVar(lb=0, name="P_IP_Weeks3_6")
    P_IP_710   = model.addVar(lb=0, name="P_IP_Weeks7_10")
    P_IP_1112  = model.addVar(lb=0, name="P_IP_Weeks11_12")
    P_IP_1315  = model.addVar(lb=0, name="P_IP_Weeks13_15")
    P_IP_16    = model.addVar(lb=0, name="P_IP_Week16")
    P_IP_17    = model.addVar(lb=0, name="P_IP_Week17")

    # 4) Add constraints from the table:

    # (a) Weeks 3–6 must be at least $12 lower than Weeks 1–2
    model.addConstr(P_AF_36 + 12 <= P_AF_12)
    model.addConstr(P_IP_36 + 12 <= P_IP_12)

    # (b) Weeks 7–10 must be at least $24 higher than Weeks 3–6
    model.addConstr(P_AF_710 >= P_AF_36 + 24)
    model.addConstr(P_IP_710 >= P_IP_36 + 24)

    # (c) Weeks 11–12 should be the lowest of any week, by at least $7
    #     => P_{11-12} + 7 <= every other block
    for block_AF in [P_AF_12, P_AF_36, P_AF_710, P_AF_1315, P_AF_16, P_AF_17]:
        model.addConstr(P_AF_1112 + 7 <= block_AF)

    for block_IP in [P_IP_12, P_IP_36, P_IP_710, P_IP_1315, P_IP_16, P_IP_17]:
        model.addConstr(P_IP_1112 + 7 <= block_IP)

    # (d) Weeks 13–15: prices between Weeks 1–2 and Weeks 3–6
    model.addConstr(P_AF_1315 >= P_AF_36)
    model.addConstr(P_AF_1315 <= P_AF_12)
    model.addConstr(P_IP_1315 >= P_IP_36)
    model.addConstr(P_IP_1315 <= P_IP_12)

    # (e) Week 16: at least $8 higher than Weeks 11–12, and at least $9 lower than any other week
    model.addConstr(P_AF_16 >= P_AF_1112 + 8)
    model.addConstr(P_IP_16 >= P_IP_1112 + 8)

    # "At least $9 lower than any other week" => P_{16} + 9 <= each other block
    for block_AF in [P_AF_12, P_AF_36, P_AF_710, P_AF_1315, P_AF_17]:
        model.addConstr(P_AF_16 + 9 <= block_AF)

    for block_IP in [P_IP_12, P_IP_36, P_IP_710, P_IP_1315, P_IP_17]:
        model.addConstr(P_IP_16 + 9 <= block_IP)

    # (f) Week 17: should be the highest of any week, by at least $15
    # => P_{17} >= P_b + 15 for all b in {1–2, 3–6, 7–10, 11–12, 13–15, 16}
    for block_AF in [P_AF_12, P_AF_36, P_AF_710, P_AF_1112, P_AF_1315, P_AF_16]:
        model.addConstr(P_AF_17 >= block_AF + 15)

    for block_IP in [P_IP_12, P_IP_36, P_IP_710, P_IP_1112, P_IP_1315, P_IP_16]:
        model.addConstr(P_IP_17 >= block_IP + 15)

    # 5) Build the revenue objective (sum over weeks 1..17).
    revenue = gp.QuadExpr()

    for w in range(17):  # w=0..16 => week = w+1
        week = w + 1

        # Determine which price block applies to this week
        if 1 <= week <= 2:
            pAF = P_AF_12
            pIP = P_IP_12
        elif 3 <= week <= 6:
            pAF = P_AF_36
            pIP = P_IP_36
        elif 7 <= week <= 10:
            pAF = P_AF_710
            pIP = P_IP_710
        elif 11 <= week <= 12:
            pAF = P_AF_1112
            pIP = P_IP_1112
        elif 13 <= week <= 15:
            pAF = P_AF_1315
            pIP = P_IP_1315
        elif week == 16:
            pAF = P_AF_16
            pIP = P_IP_16
        else:  # week == 17
            pAF = P_AF_17
            pIP = P_IP_17

        # Demand for Air Fryer in week w
        dAF = intercept_AF[w] + own_AF[w]*pAF + cross_AF[w]*pIP
        # Demand for Instant Pot in week w
        dIP = intercept_IP[w] + own_IP[w]*pIP + cross_IP[w]*pAF

        # Revenue = price * demand
        revenue.add(pAF * dAF)
        revenue.add(pIP * dIP)

    # Maximize total revenue
    model.setObjective(revenue, GRB.MAXIMIZE)

    # 6) Solve
    model.optimize()

    # 7) Print Results
    if model.status == GRB.OPTIMAL:
        print(f"\nOptimal total revenue = {model.objVal:,.2f}\n")

        print("Optimal Price Blocks for ProCook Air Fryer:")
        print(f"  Weeks 1–2:   {P_AF_12.X:8.2f}")
        print(f"  Weeks 3–6:   {P_AF_36.X:8.2f}")
        print(f"  Weeks 7–10:  {P_AF_710.X:8.2f}")
        print(f"  Weeks 11–12: {P_AF_1112.X:8.2f}")
        print(f"  Weeks 13–15: {P_AF_1315.X:8.2f}")
        print(f"  Week 16:     {P_AF_16.X:8.2f}")
        print(f"  Week 17:     {P_AF_17.X:8.2f}\n")

        print("Optimal Price Blocks for SmartChef Instant Pot:")
        print(f"  Weeks 1–2:   {P_IP_12.X:8.2f}")
        print(f"  Weeks 3–6:   {P_IP_36.X:8.2f}")
        print(f"  Weeks 7–10:  {P_IP_710.X:8.2f}")
        print(f"  Weeks 11–12: {P_IP_1112.X:8.2f}")
        print(f"  Weeks 13–15: {P_IP_1315.X:8.2f}")
        print(f"  Week 16:     {P_IP_16.X:8.2f}")
        print(f"  Week 17:     {P_IP_17.X:8.2f}")
    else:
        print("No optimal solution found. Status code:", model.status)

if __name__ == "__main__":
    # Run the function on "price_response.csv" in the same directory
    solve_kitchen_essentials("price_response.csv")

