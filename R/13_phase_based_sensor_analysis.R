
# =====================================================
# 13. PHASE-BASED SENSOR COMPARISON
# =====================================================

input_dir <- "D:/R_Research/Project/Output/Processed"
output_dir <- "D:/R_Research/Project/Output"

d1 <- read.csv(
  file.path(input_dir,
  "20220414-bingtong-30ppm-1_standardized.csv")
)

d2 <- read.csv(
  file.path(input_dir,
  "20220414-bingtong-30ppm-2_standardized.csv")
)

sensors <- paste0("V", 13:51)
codes <- c("P13", "P14", "P15", "P18")

correlation_results <- list()
summary_results <- list()

# Process each experiment phase
for (code in codes) {

  x1 <- d1[d1$Experiment_Code == code, ]
  x2 <- d2[d2$Experiment_Code == code, ]

  cat("\nProcessing phase:", code, "\n")
  cat("Dataset 1:", nrow(x1), "rows\n")
  cat("Dataset 2:", nrow(x2), "rows\n")

  # Align observations within phase by sequence
  n <- min(nrow(x1), nrow(x2))

  if (n < 3) next

  x1 <- x1[seq_len(n), ]
  x2 <- x2[seq_len(n), ]

  for (sensor in sensors) {

    a <- x1[[sensor]]
    b <- x2[[sensor]]

    valid <- is.finite(a) & is.finite(b)

    correlation <- NA_real_

    if (sum(valid) >= 3 &&
        sd(a[valid]) > 0 &&
        sd(b[valid]) > 0) {

      correlation <- cor(
        a[valid],
        b[valid],
        method = "pearson"
      )
    }

    correlation_results[[length(correlation_results) + 1]] <-
      data.frame(
        Phase = code,
        Sensor = sensor,
        Observations = sum(valid),
        Correlation = correlation
      )

    summary_results[[length(summary_results) + 1]] <-
      data.frame(
        Phase = code,
        Sensor = sensor,
        Mean_D1 = mean(a, na.rm = TRUE),
        Mean_D2 = mean(b, na.rm = TRUE),
        SD_D1 = sd(a, na.rm = TRUE),
        SD_D2 = sd(b, na.rm = TRUE)
      )
  }
}

correlation_final <- do.call(
  rbind, correlation_results
)

summary_final <- do.call(
  rbind, summary_results
)

# Export
write.csv(
  correlation_final,
  file.path(
    output_dir, "Tables",
    "13_phase_sensor_correlation.csv"
  ),
  row.names = FALSE
)

write.csv(
  summary_final,
  file.path(
    output_dir, "Tables",
    "13_phase_sensor_summary.csv"
  ),
  row.names = FALSE
)

# Correlation heatmap
png(
  file.path(
    output_dir, "Figures",
    "13_phase_correlation_heatmap.png"
  ),
  width = 1500,
  height = 1100,
  res = 150
)

matrix_data <- xtabs(
  Correlation ~ Sensor + Phase,
  data = correlation_final
)

image(
  1:ncol(matrix_data),
  1:nrow(matrix_data),
  t(matrix_data[nrow(matrix_data):1, ]),
  axes = FALSE,
  xlab = "Experiment Phase",
  ylab = "Sensor",
  main = "Sensor Correlation by Experiment Phase",
  col = hcl.colors(100, "Blue-Red 3")
)

axis(1, at = 1:ncol(matrix_data),
     labels = colnames(matrix_data))

axis(2, at = 1:nrow(matrix_data),
     labels = rev(rownames(matrix_data)),
     las = 2)

dev.off()

cat("\nPHASE-BASED ANALYSIS COMPLETED!\n")