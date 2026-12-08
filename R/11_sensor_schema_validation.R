
# ==========================================================
# 11. SENSOR SCHEMA VALIDATION & STANDARDIZATION
# E-NOSE DATASET
# ==========================================================

# 1. DIRECTORIES
input_dir <- paste0(
  "D:/SPS/Datasets/",
  "Calibration chemicals selection for electronic noses based on Silhouette coefficient/",
  "data/dataset/jiaozhdf"
)

output_dir <- "D:/R_Research/Project/Output"

dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(file.path(output_dir, "Tables"), showWarnings = FALSE)
dir.create(file.path(output_dir, "Processed"), showWarnings = FALSE)
dir.create(file.path(output_dir, "Figures"), showWarnings = FALSE)

# 2. INPUT FILES
files <- c(
  "20220414-bingtong-30ppm-1.txt",
  "20220414-bingtong-30ppm-2.txt"
)

# 3. STORAGE
all_summary <- list()
all_quality <- list()
all_transitions <- list()

# 4. PROCESS EACH FILE
for (file_name in files) {

  cat("\n====================================\n")
  cat("PROCESSING:", file_name, "\n")
  cat("====================================\n")

  file_path <- file.path(input_dir, file_name)

  if (!file.exists(file_path)) {
    stop(paste("File not found:", file_path))
  }

  # Read raw data
  dat <- read.table(
    file_path,
    header = FALSE,
    sep = "",
    stringsAsFactors = FALSE,
    check.names = FALSE
  )

  # Validate structure
  if (ncol(dat) != 56) {
    stop(paste("Unexpected column count:", file_name))
  }

  names(dat) <- paste0("V", 1:56)

  # Identify columns
  metadata <- dat[, c(1:5, 52:56)]
  environment <- dat[, 6:12]
  sensors <- dat[, 13:51]

  # Convert sensor columns to numeric
  sensors[] <- lapply(sensors, as.numeric)
  environment[] <- lapply(environment, as.numeric)

  # Timestamp
  timestamp <- as.POSIXct(
    paste(dat$V3, dat$V4),
    format = "%Y/%m/%d %H:%M:%S",
    tz = "UTC"
  )

  elapsed <- as.numeric(
    difftime(timestamp, timestamp[1], units = "secs")
  )

  # Experiment code
  experiment_code <- as.character(dat$V5)

  # Sampling interval
  sampling_interval <- diff(elapsed)

  # Sensor quality
  quality <- data.frame(
    Dataset = file_name,
    Sensor = names(sensors),
    Zero_Count = sapply(sensors, function(x) sum(x == 0, na.rm = TRUE)),
    Negative_Count = sapply(sensors, function(x) sum(x < 0, na.rm = TRUE)),
    Mean = sapply(sensors, mean, na.rm = TRUE),
    SD = sapply(sensors, sd, na.rm = TRUE),
    MAD = sapply(sensors, mad, na.rm = TRUE),
    Min = sapply(sensors, min, na.rm = TRUE),
    Max = sapply(sensors, max, na.rm = TRUE),
    Constant_Count = sapply(
      sensors,
      function(x) sum(diff(x) == 0, na.rm = TRUE)
    )
  )

  # Code transitions
  transition_rows <- which(
    experiment_code[-1] != experiment_code[-length(experiment_code)]
  ) + 1

  transitions <- data.frame(
    Dataset = file_name,
    Row = transition_rows,
    Elapsed_Seconds = elapsed[transition_rows],
    Previous_Code = experiment_code[transition_rows - 1],
    New_Code = experiment_code[transition_rows]
  )

  # Summary
  summary_data <- data.frame(
    Dataset = file_name,
    Rows = nrow(dat),
    Columns = ncol(dat),
    Sensor_Channels = ncol(sensors),
    Environment_Channels = ncol(environment),
    Missing_Values = sum(is.na(dat)),
    Duplicate_Timestamps = sum(duplicated(timestamp)),
    Minimum_Interval = min(sampling_interval, na.rm = TRUE),
    Median_Interval = median(sampling_interval, na.rm = TRUE),
    Mean_Interval = mean(sampling_interval, na.rm = TRUE),
    Maximum_Interval = max(sampling_interval, na.rm = TRUE),
    Initial_All_Sensor_Zero = all(sensors[1, ] == 0),
    Experiment_Codes = paste(unique(experiment_code), collapse = ", ")
  )

  # Standardized dataset
  standardized <- data.frame(
    Row = seq_len(nrow(dat)),
    Timestamp = timestamp,
    Elapsed_Seconds = elapsed,
    Experiment_Code = experiment_code,
    environment,
    sensors,
    metadata[, 6:10, drop = FALSE],
    check.names = FALSE
  )

  # Export standardized data
  output_name <- tools::file_path_sans_ext(file_name)

  write.csv(
    standardized,
    file.path(
      output_dir,
      "Processed",
      paste0(output_name, "_standardized.csv")
    ),
    row.names = FALSE
  )

  # Save individual results
  all_summary[[file_name]] <- summary_data
  all_quality[[file_name]] <- quality
  all_transitions[[file_name]] <- transitions

  cat("\nRows:", nrow(dat))
  cat("\nSensor channels:", ncol(sensors))
  cat("\nEnvironment channels:", ncol(environment))
  cat("\nMissing values:", sum(is.na(dat)))
  cat("\nDuplicate timestamps:", sum(duplicated(timestamp)))
  cat("\n")
}

# 5. COMBINE RESULTS
summary_final <- do.call(rbind, all_summary)
quality_final <- do.call(rbind, all_quality)
transitions_final <- do.call(rbind, all_transitions)

# 6. EXPORT TABLES
write.csv(
  summary_final,
  file.path(output_dir, "Tables", "11_dataset_validation_summary.csv"),
  row.names = FALSE
)

write.csv(
  quality_final,
  file.path(output_dir, "Tables", "11_sensor_quality_summary.csv"),
  row.names = FALSE
)

write.csv(
  transitions_final,
  file.path(output_dir, "Tables", "11_experiment_transitions.csv"),
  row.names = FALSE
)

# 7. SENSOR COMPARISON PLOT
png(
  file.path(output_dir, "Figures", "11_sensor_quality_comparison.png"),
  width = 1600,
  height = 1000,
  res = 140
)

par(mfrow = c(2, 2), mar = c(8, 4, 3, 1))

metrics <- c("Mean", "SD", "Zero_Count", "Negative_Count")

for (metric in metrics) {

  values <- quality_final[[metric]]

  barplot(
    values,
    names.arg = paste(
      quality_final$Sensor,
      ifelse(grepl("-1.txt", quality_final$Dataset), "D1", "D2"),
      sep = "\n"
    ),
    las = 2,
    cex.names = 0.45,
    main = paste("Sensor", metric, "Comparison"),
    ylab = metric
  )
}

dev.off()

# 8. PRINT RESULTS
cat("\n=== DATASET VALIDATION SUMMARY ===\n")
print(summary_final)

cat("\n=== EXPERIMENT TRANSITIONS ===\n")
print(transitions_final)

cat("\n=== SENSOR QUALITY SUMMARY ===\n")
print(quality_final)

cat("\n====================================\n")
cat("SENSOR SCHEMA VALIDATION COMPLETED!\n")
cat("====================================\n")