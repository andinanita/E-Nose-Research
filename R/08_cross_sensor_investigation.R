
# ============================================
# CROSS SENSOR INVESTIGATION
# ============================================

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
  stringsAsFactors = FALSE,
  check.names = FALSE
)

# Create timestamp
timestamp <- as.POSIXct(
  paste(data$V3, data$V4),
  format = "%Y/%m/%d %H:%M:%S",
  tz = "UTC"
)

elapsed <- as.numeric(
  difftime(timestamp, timestamp[1], units = "secs")
)

# Explicit row indexing
timestamp_check <- data.frame(
  Row = seq_len(nrow(data)),
  Timestamp = as.character(timestamp),
  Elapsed = elapsed
)

# Find duplicate timestamps
duplicate_check <- timestamp_check[
  duplicated(timestamp_check$Timestamp) |
  duplicated(timestamp_check$Timestamp, fromLast = TRUE),
]

cat("\n=== DUPLICATE TIMESTAMP CHECK ===\n")
print(duplicate_check)

# Inspect event around V21 anomaly
idx <- which(elapsed >= 535 & elapsed <= 590)

selected_sensors <- c(
  "V11", "V12", "V13", "V14", "V15",
  "V16", "V17", "V18", "V19", "V20",
  "V21", "V22", "V23", "V24", "V25",
  "V26", "V27", "V28", "V29", "V30"
)

event_data <- data.frame(
  Row = idx,
  Time = elapsed[idx],
  data[idx, selected_sensors]
)

# Plot all selected channels
output <- "D:/R_Research/Project/Output/Figures"

dir.create(
  output,
  recursive = TRUE,
  showWarnings = FALSE
)

png(
  file.path(output, "cross_sensor_event.png"),
  width = 1800,
  height = 1400,
  res = 150
)

par(mfrow = c(5, 4), mar = c(3, 3, 2, 1))

for (sensor in selected_sensors) {

  plot(
    elapsed[idx],
    data[[sensor]][idx],
    type = "l",
    col = "blue",
    main = sensor,
    xlab = "Time (s)",
    ylab = "Value"
  )
}

dev.off()

# Save event data
write.csv(
  event_data,
  "D:/R_Research/Project/Output/Tables/cross_sensor_event.csv",
  row.names = FALSE
)

cat("\nCROSS SENSOR INVESTIGATION COMPLETED!\n")