
# ============================================
# EXPERIMENT CODE ANALYSIS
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

# 1. Identify all experiment codes
cat("\n=== EXPERIMENT CODE FREQUENCY ===\n")
print(table(data$V5))

# 2. Identify code transitions
transition_rows <- which(
  data$V5[-1] != data$V5[-nrow(data)]
) + 1

transitions <- data.frame(
  Row = transition_rows,
  Time = elapsed[transition_rows],
  Previous_Code = data$V5[transition_rows - 1],
  New_Code = data$V5[transition_rows]
)

cat("\n=== EXPERIMENT CODE TRANSITIONS ===\n")
print(transitions)

# 3. Metadata summary by code
metadata_summary <- aggregate(
  data[, 6:10],
  by = list(Experiment_Code = data$V5),
  FUN = function(x) mean(x, na.rm = TRUE)
)

cat("\n=== METADATA MEAN BY CODE ===\n")
print(metadata_summary)

# 4. Save outputs
output <- "D:/R_Research/Project/Output/Tables"

dir.create(
  output,
  recursive = TRUE,
  showWarnings = FALSE
)

write.csv(
  transitions,
  file.path(output, "experiment_code_transitions.csv"),
  row.names = FALSE
)

write.csv(
  metadata_summary,
  file.path(output, "metadata_by_experiment_code.csv"),
  row.names = FALSE
)

cat("\nEXPERIMENT CODE ANALYSIS COMPLETED!\n")