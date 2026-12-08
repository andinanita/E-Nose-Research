
# ============================================
# ELECTRONIC NOSE RESEARCH
# SIGNAL QUALITY ASSESSMENT
# ============================================

# 1. Read raw data
file_path <- paste0(
  "D:/SPS/Datasets/",
  "Calibration chemicals selection for electronic noses based on Silhouette coefficient/",
  "data/dataset/jiaozhdf/",
  "20220414-bingtong-30ppm-1.txt"
)

data <- read.table(
  file_path,
  header = FALSE,
  sep = "",
  stringsAsFactors = FALSE
)

# 2. Create timestamp
timestamp <- as.POSIXct(
  paste(data$V3, data$V4),
  format = "%Y/%m/%d %H:%M:%S",
  tz = "UTC"
)

elapsed <- as.numeric(
  difftime(timestamp, timestamp[1], units = "secs")
)

# 3. Check sampling interval
interval <- diff(elapsed)

cat("\n=== SAMPLING INTERVAL ===\n")
print(summary(interval))
print(table(interval, useNA = "ifany"))

cat("\nDuplicate timestamps:", sum(duplicated(timestamp)), "\n")

# 4. Select candidate sensor columns
sensors <- data[, 11:51]

# 5. Signal quality indicators
quality <- data.frame(
  Sensor = names(sensors),
  Zero_Count = sapply(
    sensors, function(x) sum(x == 0, na.rm = TRUE)
  ),
  Extreme_Negative = sapply(
    sensors, function(x) sum(x < -1000, na.rm = TRUE)
  ),
  Constant_Count = sapply(
    sensors, function(x) length(unique(x))
  ),
  SD = sapply(sensors, sd),
  MAD = sapply(sensors, mad)
)

# 6. Detect possible robust outliers
quality$Robust_Outliers <- sapply(
  sensors,
  function(x) {
    center <- median(x, na.rm = TRUE)
    spread <- mad(x, na.rm = TRUE)

    if (spread == 0) return(0)

    sum(
      abs(x - center) / spread > 6,
      na.rm = TRUE
    )
  }
)

# 7. Check initial zero values
quality$Initial_Zero <- sapply(
  sensors,
  function(x) isTRUE(x[1] == 0)
)

cat("\n=== SENSOR QUALITY SUMMARY ===\n")
print(quality, row.names = FALSE)

# 8. Save results
output <- "D:/R_Research/Project/Output/Tables"

dir.create(
  output,
  recursive = TRUE,
  showWarnings = FALSE
)

write.csv(
  quality,
  file.path(output, "signal_quality_assessment.csv"),
  row.names = FALSE
)

cat("\nSIGNAL QUALITY ASSESSMENT COMPLETED!\n")