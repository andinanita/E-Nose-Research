
# ============================================
# ELECTRONIC NOSE RESEARCH
# ANOMALY INVESTIGATION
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

# 3. Identify duplicate timestamps
duplicate_rows <- which(duplicated(timestamp))

cat("\n=== DUPLICATE TIMESTAMP ===\n")
print(duplicate_rows)

if (length(duplicate_rows) > 0) {
  print(data[duplicate_rows, 1:12])
}

# 4. Identify extreme negative values
sensor_data <- data[, 11:51]

anomaly_list <- list()

for (i in seq_along(sensor_data)) {

  x <- sensor_data[[i]]

  idx <- which(x < -1000)

  if (length(idx) > 0) {

    anomaly_list[[length(anomaly_list) + 1]] <-
      data.frame(
        Row = idx,
        Timestamp = as.character(timestamp[idx]),
        Sensor = names(sensor_data)[i],
        Value = x[idx]
      )
  }
}

if (length(anomaly_list) > 0) {
  anomalies <- do.call(rbind, anomaly_list)
} else {
  anomalies <- data.frame(
    Row = integer(),
    Timestamp = character(),
    Sensor = character(),
    Value = numeric()
  )
}

cat("\n=== EXTREME NEGATIVE VALUES ===\n")
print(anomalies)

# 5. Inspect initial sensor values
initial_values <- data.frame(
  Sensor = names(sensor_data),
  Row_1 = sapply(sensor_data, function(x) x[1]),
  Row_2 = sapply(sensor_data, function(x) x[2]),
  Row_3 = sapply(sensor_data, function(x) x[3]),
  Row_4 = sapply(sensor_data, function(x) x[4]),
  Row_5 = sapply(sensor_data, function(x) x[5])
)

cat("\n=== INITIAL SENSOR VALUES ===\n")
print(initial_values, row.names = FALSE)

# 6. Save results
output_path <- "D:/R_Research/Project/Output/Tables"

dir.create(
  output_path,
  recursive = TRUE,
  showWarnings = FALSE
)

write.csv(
  anomalies,
  file.path(output_path, "extreme_value_locations.csv"),
  row.names = FALSE
)

write.csv(
  initial_values,
  file.path(output_path, "initial_sensor_values.csv"),
  row.names = FALSE
)

cat("\nANOMALY INVESTIGATION COMPLETED!\n")