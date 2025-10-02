# Question 2 

# 1. Generate 100 Exponential Values
set.seed(2025)
random_numbers <- rexp(100, rate = 2)  # mean = 0.5

# 2. Define Combined Subintervals (grouping higher tail)
sub_intervals <- c(0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, Inf)

# 3. Observed Frequencies
observed <- table(cut(random_numbers, breaks = sub_intervals, right = FALSE))

# 4. Expected Probabilities/Frequencies using exponential CDF
expected_probs <- pexp(sub_intervals[-1], rate = 2) - pexp(sub_intervals[-length(sub_intervals)], rate = 2)
expected_counts <- expected_probs * length(random_numbers)

# 5. Chi-square test
chisq_test <- chisq.test(x = observed, p = expected_probs, rescale.p = TRUE)

# 6. Output
print(chisq_test)

# 7. Check expected counts
print(expected_counts)

