# Question 3 
set.seed(2025)

simulate_registration <- function(n_students = 500,
                                  arrival_rate = 10,       # 10 students/hour
                                  service_type = "exp",    # "exp" or "const"
                                  service_mean = 5,        # mean or fixed service time (in minutes)
                                  hourly_cost = 20) {
  
  # Convert arrival rate to interarrival time mean (in minutes)
  mean_interarrival <- 60 / arrival_rate
  
  # 1. Generate arrival times (Poisson arrivals)
  interarrivals <- rexp(n_students, rate = 1 / mean_interarrival)
  arrival_times <- cumsum(interarrivals)
  
  # 2. Generate service times
  if (service_type == "exp") {
    service_times <- rexp(n_students, rate = 1 / service_mean)
  } else if (service_type == "const") {
    service_times <- rep(service_mean, n_students)
  }
  
  # 3. Simulate the queue
  start_times <- numeric(n_students)
  end_times <- numeric(n_students)
  wait_times <- numeric(n_students)
  
  for (i in 1:n_students) {
    if (i == 1) {
      start_times[i] <- arrival_times[i]
    } else {
      start_times[i] <- max(arrival_times[i], end_times[i - 1])
    }
    wait_times[i] <- start_times[i] - arrival_times[i]
    end_times[i] <- start_times[i] + service_times[i]
  }
  
  total_duration_mins <- max(end_times)  # total simulation time
  total_duration_hrs <- total_duration_mins / 60
  
  # 4. Costs
  avg_wait_per_student <- mean(wait_times) / 60  # in hours
  total_wait_cost <- avg_wait_per_student * 2 * arrival_rate  # €2 per student per hour
  total_cost_per_hour <- hourly_cost + total_wait_cost
  
  # Return result summary
  list(
    total_time_hr = round(total_duration_hrs, 2),
    avg_wait_min = round(mean(wait_times), 2),
    staff_or_system_cost = hourly_cost,
    wait_cost = round(total_wait_cost, 2),
    total_cost_per_hour = round(total_cost_per_hour, 2)
  )
}

# Run simulations for each system
system1 <- simulate_registration(service_type = "exp", service_mean = 5, hourly_cost = 20)
system2 <- simulate_registration(service_type = "const", service_mean = 4, hourly_cost = 7)
system3 <- simulate_registration(service_type = "exp", service_mean = 3, hourly_cost = 32)

# Combine and print results
results <- data.frame(
  System = c("Current Registrar", "Computerised", "Efficient Registrar"),
  Avg_Wait_Min = c(system1$avg_wait_min, system2$avg_wait_min, system3$avg_wait_min),
  Total_Time_Hr = c(system1$total_time_hr, system2$total_time_hr, system3$total_time_hr),
  Wait_Cost_EUR = c(system1$wait_cost, system2$wait_cost, system3$wait_cost),
  Staff_System_Cost = c(system1$staff_or_system_cost, system2$staff_or_system_cost, system3$staff_or_system_cost),
  Total_Cost_Per_Hr = c(system1$total_cost_per_hour, system2$total_cost_per_hour, system3$total_cost_per_hour)
)

print(results)

