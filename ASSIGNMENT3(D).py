#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Mar 21 02:17:33 2025

@author: Anika
"""

import pandas as pd
import gurobipy as gp
from gurobipy import GRB

def solve_benchmark_no_constraints(csv_file_path="price_response.csv"):
    """
    Reads the 17-week price-response data from the specified CSV file,
    ignores all Table 1 constraints, and solves a 2*17 variable QP
    to find the unconstrained optimal revenue.
    """
    # 1) Read CSV
    df = pd.read_csv(csv_file_path)

    # Expect 34 rows total: 17 for Air Fryer, 17 for Instant Pot
    df_AF = df[df['Product'] == 'ProCook Air Fryer'].sort_values('Week')
    df_IP = df[df['Product'] == 'SmartChef Instant Pot'].sort_values('Week')
    
    if len(df_AF) != 17 or len(df_IP) != 17:
        raise ValueError("Expected 17 rows for each product. Check your CSV file.")
    
    intercept_AF = df_AF['Intercept'].values
    own_AF      = df_AF['Own_Price_Coefficient'].values
    cross_AF    = df_AF['Cross_Price_Coefficient'].values

    intercept_IP = df_IP['Intercept'].values
    own_IP      = df_IP['Own_Price_Coefficient'].values
    cross_IP    = df_IP['Cross_Price_Coefficient'].values
    
    # 2) Build model
    model = gp.Model("Benchmark_NoConstraints")

    # If Gurobi flags nonconvex, uncomment:
    # model.setParam('NonConvex', 2)

    # 3) Create 2 price variables per week
    P_AF = []
    P_IP = []
    for w in range(17):
        P_AF.append(model.addVar(lb=0.0, name=f"AF_week{w+1}"))
        P_IP.append(model.addVar(lb=0.0, name=f"IP_week{w+1}"))
    
    # 4) Objective: sum of weekly revenues
    revenue = gp.QuadExpr()
    for w in range(17):
        # Demand for AF in week w
        dAF = intercept_AF[w] + own_AF[w]*P_AF[w] + cross_AF[w]*P_IP[w]
        # Demand for IP in week w
        dIP = intercept_IP[w] + own_IP[w]*P_IP[w] + cross_IP[w]*P_AF[w]
        
        revenue.add(P_AF[w]*dAF)
        revenue.add(P_IP[w]*dIP)
    
    model.setObjective(revenue, GRB.MAXIMIZE)
    
    # 5) Solve
    model.optimize()
    
    # 6) Print results
    if model.status == GRB.OPTIMAL:
        print(f"\nUnconstrained Optimal Revenue = {model.objVal:,.2f}\n")
        for w in range(17):
            print(f"Week {w+1:2d}: AF Price={P_AF[w].X:8.2f}, IP Price={P_IP[w].X:8.2f}")
    else:
        print("No optimal solution found. Status code:", model.status)

if __name__ == "__main__":
    solve_benchmark_no_constraints("price_response.csv")
