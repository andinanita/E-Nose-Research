
# ============================================
# ELECTRONIC NOSE RESEARCH
# RAW SIGNAL VISUALIZATION
# ============================================

# 1. Membaca data
file_path <- paste0(
  "D:/SPS/Datasets/",
  "Calibration chemicals selection for electronic noses based on Silhouette coefficient/",
  "data/dataset/jiaozhdf/",
  "20220414-bingtong-30ppm-1.txt"
)

raw_data <- read.table(
  file_path,
  header = FALSE,
  sep = "",
  stringsAsFactors = FALSE,
  check.names = FALSE
)

# 2. Membuat timestamp
time_data <- as.POSIXct(
  paste(raw_data$V3, raw_data$V4),
  format = "%Y/%m/%d %H:%M:%S",
  tz = "UTC"
)

elapsed_time <- as.numeric(
  difftime(time_data, time_data[1], units = "secs")
)

# 3. Mengidentifikasi kandidat kanal sensor
sensor_data <- raw_data[, 11:51]

# 4. Membuat folder output
output_path <- "D:/R_Research/Project/Output/Figures"

dir.create(
  output_path,
  recursive = TRUE,
  showWarnings = FALSE
)

# 5. Grafik raw signal enam kanal pertama
png(
  file.path(output_path, "raw_signal_6_sensors.png"),
  width = 1600,
  height = 1000,
  res = 150
)

par(mfrow = c(3, 2), mar = c(4, 4, 3, 1))

for (i in 1:6) {
  plot(
    elapsed_time,
    sensor_data[[i]],
    type = "l",
    xlab = "Elapsed Time (seconds)",
    ylab = "Raw Sensor Value",
    main = paste("Candidate Sensor", i),
    col = "blue"
  )
}

dev.off()

# 6. Statistik setiap kandidat sensor
sensor_summary <- data.frame(
  Sensor = names(sensor_data),
  Mean = sapply(sensor_data, mean),
  SD = sapply(sensor_data, sd),
  Minimum = sapply(sensor_data, min),
  Maximum = sapply(sensor_data, max),
  Range = sapply(sensor_data, function(x) diff(range(x))),
  Values_below_minus_1000 = sapply(
    sensor_data,
    function(x) sum(x < -1000)
  )
)

# 7. Menyimpan statistik
write.csv(
  sensor_summary,
  file.path(output_path, "..", "Tables",
            "raw_sensor_summary.csv"),
  row.names = FALSE
)

# 8. Memeriksa interval waktu
time_interval <- diff(elapsed_time)

cat("\nTIME INTERVAL SUMMARY\n")
print(summary(time_interval))

cat("\nSENSOR SUMMARY\n")
print(sensor_summary)

cat("\nRAW SIGNAL VISUALIZATION COMPLETED!\n")