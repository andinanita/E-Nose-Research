
# ============================================
# EXPERIMENT METADATA ANALYSIS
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

# Event window
idx <- which(elapsed >= 530 & elapsed <= 590)

# Metadata columns
metadata <- data.frame(
  Row = idx,
  Time = elapsed[idx],
  Code = data$V5[idx],
  V6 = data$V6[idx],
  V7 = data$V7[idx],
  V8 = data$V8[idx],
  V9 = data$V9[idx],
  V10 = data$V10[idx]
)

cat("\n=== EXPERIMENT METADATA ===\n")
print(metadata, row.names = FALSE)

cat("\n=== METADATA SUMMARY ===\n")
print(summary(metadata))

# Plot environmental variables
output <- "D:/R_Research/Project/Output/Figures"

dir.create(
  output,
  recursive = TRUE,
  showWarnings = FALSE
)

png(
  file.path(output, "environmental_metadata.png"),
  width = 1500,
  height = 900,
  res = 140
)

par(mfrow = c(3, 2))

for (v in c("V6", "V7", "V8", "V9", "V10")) {

  plot(
    metadata$Time,
    metadata[[v]],
    type = "l",
    col = "blue",
    main = paste("Metadata", v),
    xlab = "Elapsed Time (seconds)",
    ylab = "Recorded Value"
  )
}

dev.off()

# Save
write.csv(
  metadata,
  "D:/R_Research/Project/Output/Tables/experiment_metadata.csv",
  row.names = FALSE
)

cat("\nMETADATA ANALYSIS COMPLETED!\n")