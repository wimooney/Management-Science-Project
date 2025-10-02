# Generate 60 random numbers. 
# Using runif() function to generate 60 random numbers in the interval [0, 1], with a seed of 2025 for reproducibility.
# Set seed for reproducibility
set.seed(2025)
# Generate 60 random numbers between 0 and 1
random_numbers <- runif(60, min = 0, max = 1)
# Split into two sets
R1 <- round(random_numbers[1:30], 2)
R2 <- round(random_numbers[31:60], 2)
# Print the rounded random numbers
print(R1)
print(R2)
