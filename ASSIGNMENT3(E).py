#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Mar 21 04:07:11 2025

@author: Anika
"""

import pandas as pd
import gurobipy as gp
from gurobipy import GRB

def solve_same_price_all_weeks(csv_file_path="price_response.csv"):
    """
    Reads the 17-week price-response data from the specified CSV file.
    Creates exactly two decision variables:
      - P_AF (ProCook Air Fryer price, constant across all 17 weeks)
      - P_IP (SmartChef Instant Pot price, constant across all 17 weeks)
    Maximizes total revenue, ignoring any multi-week constraints,
    but forcing the same price for each product in every week.
    """
    # 1) Read the CSV file into a DataFrame
    df = pd.read_csv(csv_file_path)

    # Separate data for each product and sort by Week
    df_AF = df[df['Product'] == 'ProCook Air Fryer'].sort_values('Week')
    df_IP = df[df['Product'] == 'SmartChef Instant Pot'].sort_values('Week')

    if len(df_AF) != 17 or len(df_IP) != 17:
        raise ValueError("CSV must have 17 rows for each product (ProCook Air Fryer, SmartChef Instant Pot).")

    # Extract arrays
    intercept_AF = df_AF['Intercept'].values
    own_AF      = df_AF['Own_Price_Coefficient'].values
    cross_AF    = df_AF['Cross_Price_Coefficient'].values

    intercept_IP = df_IP['Intercept'].values
    own_IP      = df_IP['Own_Price_Coefficient'].values
    cross_IP    = df_IP['Cross_Price_Coefficient'].values

    # 2) Build the Gurobi model
    model = gp.Model("SinglePriceForAllWeeks")

    # If Gurobi flags nonconvex, uncomment:
    # model.setParam('NonConvex', 2)

    # 3) Create just two price variables (constant across weeks)
    P_AF = model.addVar(lb=0.0, name="P_AF")  # single price for Air Fryer
    P_IP = model.addVar(lb=0.0, name="P_IP")  # single price for Instant Pot

    # 4) Build the revenue objective
    revenue = gp.QuadExpr()

    for w in range(17):
        # Demand for Air Fryer in week w
        dAF = intercept_AF[w] + own_AF[w] * P_AF + cross_AF[w] * P_IP
        # Demand for Instant Pot in week w
        dIP = intercept_IP[w] + own_IP[w] * P_IP + cross_IP[w] * P_AF

        # Revenue contribution for week w
        revenue.add(P_AF * dAF)
        revenue.add(P_IP * dIP)

    model.setObjective(revenue, GRB.MAXIMIZE)

    # 5) Solve the model
    model.optimize()

    # 6) Print results
    if model.status == GRB.OPTIMAL:
        print(f"\nOptimal total revenue (single price each product) = {model.objVal:,.2f}\n")
        print(f"  Optimal constant Air Fryer price = {P_AF.X:8.2f}")
        print(f"  Optimal constant Instant Pot price = {P_IP.X:8.2f}")
    else:
        print("No optimal solution found. Status code:", model.status)

if __name__ == "__main__":
    # By default, reads from "price_response.csv" in the same folder
    solve_same_price_all_weeks("price_response.csv")
