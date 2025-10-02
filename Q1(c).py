import numpy as np
import pandas as pd

# Set seed for reproducibility
np.random.seed(2025)

# Define CDFs and changes
changes = [0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0]
increase_cdf = [0.40, 0.57, 0.69, 0.79, 0.87, 0.94, 0.98, 1.00]
decrease_cdf = [0.12, 0.27, 0.45, 0.66, 0.80, 0.90, 0.95, 1.00]

# Function to get change amount
def get_change(r, cdf):
    for i, threshold in enumerate(cdf):
        if r <= threshold:
            return changes[i]

# Start price
price = 62.00
prices = [price]

# Simulate for 365 days
for _ in range(365):
    r1 = np.random.uniform()
    if r1 <= 0.45:
        movement = 'up'
        r2 = np.random.uniform()
        change = get_change(r2, increase_cdf)
        price += change
    elif r1 <= 0.75:
        movement = 'same'
        change = 0
    else:
        movement = 'down'
        r2 = np.random.uniform()
        change = get_change(r2, decrease_cdf)
        price -= change
    prices.append(price)

# Convert to DataFrame
df = pd.DataFrame({
    'Day': range(366),
    'Price': prices
})
# Show final result
print(df.tail(1))


import matplotlib.pyplot as plt
# Plot the stock price over time
plt.figure(figsize=(12, 6))
plt.plot(df['Day'], df['Price'], label='Stock Price', color='dodgerblue')
plt.title('1-Year Monte Carlo Simulation of Stock Price')
plt.xlabel('Day')
plt.ylabel('Price (€)')
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
