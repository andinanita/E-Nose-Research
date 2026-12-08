
# ==================================================
# 12. DATASET COMPARATIVE ANALYSIS
# ==================================================

input_dir <- "D:/R_Research/Project/Output/Processed"

output_dir <- "D:/R_Research/Project/Output"

file1 <- file.path(
  input_dir,
  "20220414-bingtong-30ppm-1_standardized.csv"
)

file2 <- file.path(
  input_dir,
  "20220414-bingtong-30ppm-2_standardized.csv"
)

d1 <- read.csv(file1, check.names = FALSE)
d2 <- read.csv(file2, check.names = FALSE)

# Sensor columns
sensor_names <- paste0("V", 13:51)

# Verify columns
stopifnot(all(sensor_names %in% names(d1)))
stopifnot(all(sensor_names %in% names(d2)))

# Calculate descriptive statistics
get_stats <- function(data, dataset_name) {

  sensors <- data[, sensor_names]

  data.frame(
    Dataset = dataset_name,
    Sensor = sensor_names,
    Mean = sapply(sensors, mean, na.rm = TRUE),
    SD = sapply(sensors, sd, na.rm = TRUE),
    Min = sapply(sensors, min, na.rm = TRUE),
    Max = sapply(sensors, max, na.rm = TRUE),
    Range = sapply(
      sensors,
      function(x) diff(range(x, na.rm = TRUE))
    )
  )
}

stats1 <- get_stats(d1, "Dataset_1")
stats2 <- get_stats(d2, "Dataset_2")

# Combine statistics
comparison <- merge(
  stats1,
  stats2,
  by = "Sensor",
  suffixes = c("_D1", "_D2")
)

# Differences
comparison$Mean_Difference <-
  comparison$Mean_D2 - comparison$Mean_D1

comparison$SD_Difference <-
  comparison$SD_D2 - comparison$SD_D1

comparison$Range_Difference <-
  comparison$Range_D2 - comparison$Range_D1

# Correlation between two measurements
comparison$Correlation <- sapply(
  sensor_names,
  function(sensor) {

    x <- d1[[sensor]]
    y <- d2[[sensor]]

    n <- min(length(x), length(y))

    cor(
      x[1:n],
      y[1:n],
      use = "complete.obs"
    )
  }
)

# Save comparison
write.csv(
  comparison,
  file.path(
    output_dir,
    "Tables",
    "12_dataset_comparison.csv"
  ),
  row.names = FALSE
)

# Visualization
png(
  file.path(
    output_dir,
    "Figures",
    "12_sensor_mean_comparison.png"
  ),
  width = 1800,
  height = 900,
  res = 150
)

par(mar = c(8, 4, 3, 1))

barplot(
  rbind(
    comparison$Mean_D1,
    comparison$Mean_D2
  ),
  beside = TRUE,
  names.arg = comparison$Sensor,
  las = 2,
  col = c("steelblue", "orange"),
  main = "Mean Response Comparison",
  ylab = "Mean Sensor Response",
  legend.text = c("Dataset 1", "Dataset 2"),
  args.legend = list(x = "topright")
)

dev.off()

# Correlation plot
png(
  file.path(
    output_dir,
    "Figures",
    "12_sensor_correlation.png"
  ),
  width = 1400,
  height = 700,
  res = 140
)

barplot(
  comparison$Correlation,
  names.arg = comparison$Sensor,
  las = 2,
  col = "darkseagreen",
  ylim = c(-1, 1),
  main = "Sensor Response Correlation",
  ylab = "Pearson Correlation"
)

abline(h = 0, lty = 2)

dev.off()

cat("\n=== DATASET COMPARISON ===\n")
print(comparison)

cat("\nCOMPARATIVE ANALYSIS COMPLETED!\n")