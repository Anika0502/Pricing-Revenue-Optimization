#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Mar 21 03:52:42 2025

@author: Anika
"""

import matplotlib.pyplot as plt

# Weeks (1 through 17)
weeks = list(range(1, 18))

# Unconstrained optimal prices by week (from your Gurobi solution)
AF_prices = [
    235.15, 166.58, 171.17, 186.22, 200.35, 326.74, 258.75, 316.26, 249.97,
    211.65, 236.67, 218.11, 148.43, 146.58, 186.43, 253.46, 228.32
]
IP_prices = [
    356.18, 177.96, 256.79, 146.27, 277.15, 291.50, 310.56, 243.84, 292.86,
    188.69, 272.63, 167.44, 180.36, 244.84, 322.59, 165.97, 187.63
]

plt.figure(figsize=(9, 5))
plt.plot(weeks, AF_prices, marker='o', label='ProCook Air Fryer')
plt.plot(weeks, IP_prices, marker='s', label='SmartChef Instant Pot')
plt.title("Unconstrained Optimal Prices over 17 Weeks\n(Total Revenue = $2,351,541.11)")
plt.xlabel("Week")
plt.ylabel("Price ($)")
plt.xticks(weeks)
plt.grid(True)
plt.legend()
plt.show()
