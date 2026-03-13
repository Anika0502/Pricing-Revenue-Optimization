import matplotlib.pyplot as plt

# 1) Define the week numbers
weeks = list(range(1, 18))

# 2) Insert your final price-block results:

# --- ProCook Air Fryer ---
# Blocks (1) Weeks 1–2, (2) Weeks 3–6, (3) Weeks 7–10,
#        (4) Weeks 11–12, (5) Weeks 13–15, (6) Week 16, (7) Week 17
P_AF_12   = 208.44
P_AF_36   = 196.44
P_AF_710  = 245.91
P_AF_1112 = 179.44
P_AF_1315 = 196.44
P_AF_16   = 187.44
P_AF_17   = 206.91

# --- SmartChef Instant Pot ---
P_IP_12   = 241.90
P_IP_36   = 217.90
P_IP_710  = 241.90
P_IP_1112 = 182.58
P_IP_1315 = 241.90
P_IP_16   = 190.58
P_IP_17   = 256.90

# 3) “Expand” each block to create a list of 17 weekly prices
prices_AF = (
    [P_AF_12]*2   +   # weeks 1–2
    [P_AF_36]*4   +   # weeks 3–6
    [P_AF_710]*4  +   # weeks 7–10
    [P_AF_1112]*2 +   # weeks 11–12
    [P_AF_1315]*3 +   # weeks 13–15
    [P_AF_16]     +   # week 16
    [P_AF_17]         # week 17
)

prices_IP = (
    [P_IP_12]*2   +   # weeks 1–2
    [P_IP_36]*4   +   # weeks 3–6
    [P_IP_710]*4  +   # weeks 7–10
    [P_IP_1112]*2 +   # weeks 11–12
    [P_IP_1315]*3 +   # weeks 13–15
    [P_IP_16]     +   # week 16
    [P_IP_17]         # week 17
)

# 4) Plot both products on a single figure
plt.figure(figsize=(10, 6))
plt.plot(weeks, prices_AF, marker='o', label='ProCook Air Fryer')
plt.plot(weeks, prices_IP, marker='s', label='SmartChef Instant Pot')

plt.title("Optimal Prices over 17 Weeks")
plt.xlabel("Week")
plt.ylabel("Price ($)")
plt.xticks(weeks)
plt.grid(True)
plt.legend()
plt.show()
