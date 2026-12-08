
# ============================================
# TEMPORAL ANOMALY ANALYSIS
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
  stringsAsFactors = FALSE
)

# Timestamp
timestamp <- as.POSIXct(
  paste(data$V3, data$V4),
  format = "%Y/%m/%d %H:%M:%S",
  tz = "UTC"
)

elapsed <- as.numeric(
  difftime(timestamp, timestamp[1], units = "secs")
)

# Output directory
out <- "D:/R_Research/Project/Output/Figures"

dir.create(
  out,
  recursive = TRUE,
  showWarnings = FALSE
)

# 1. Inspect V21 around anomaly
window <- 20

idx <- 559:565
start <- min(idx) - window
end <- max(idx) + window

png(
  file.path(out, "V21_anomaly_window.png"),
  width = 1400,
  height = 700,
  res = 130
)

plot(
  elapsed[start:end],
  data$V21[start:end],
  type = "l",
  col = "blue",
  lwd = 2,
  xlab = "Elapsed Time (seconds)",
  ylab = "Sensor Value",
  main = "V21 Temporal Anomaly Investigation"
)

points(
  elapsed[idx],
  data$V21[idx],
  col = "red",
  pch = 19
)

dev.off()

# 2. Inspect initial values
png(
  file.path(out, "initial_sensor_behavior.png"),
  width = 1400,
  height = 900,
  res = 130
)

par(mfrow = c(3, 2))

selected <- c("V15", "V16", "V17", "V18", "V29", "V30")

for (sensor in selected) {

  plot(
    elapsed[1:30],
    data[[sensor]][1:30],
    type = "b",
    col = "blue",
    xlab = "Elapsed Time (seconds)",
    ylab = "Sensor Value",
    main = paste(sensor, "Initial Response")
  )
}

dev.off()

# 3. Duplicate timestamp investigation
duplicate <- which(duplicated(timestamp))

cat("\nDUPLICATE ROWS:\n")

if (length(duplicate) > 0) {

  for (i in duplicate) {

    cat("\nDuplicate row:", i + 1, "\n")

    print(
      data[
        max(1, i - 2):min(nrow(data), i + 2),
        1:16
      ]
    )
  }

} else {
  cat("No duplicate timestamps found.\n")
}

cat("\nTEMPORAL ANALYSIS COMPLETED!\n")