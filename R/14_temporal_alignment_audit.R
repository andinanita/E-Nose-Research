
# =====================================================
# 14. TEMPORAL ALIGNMENT AUDIT
# =====================================================

input_dir <- "D:/R_Research/Project/Output/Processed"
output_dir <- "D:/R_Research/Project/Output"

d1 <- read.csv(file.path(
  input_dir,
  "20220414-bingtong-30ppm-1_standardized.csv"
))

d2 <- read.csv(file.path(
  input_dir,
  "20220414-bingtong-30ppm-2_standardized.csv"
))

dir.create(file.path(output_dir, "Tables"),
           showWarnings = FALSE)

dir.create(file.path(output_dir, "Figures"),
           showWarnings = FALSE)

codes <- c("P13", "P14", "P15", "P18")

sensors <- paste0("V", 13:51)

results <- list()

# Phase duration and temporal information
for (code in codes) {

  x1 <- d1[d1$Experiment_Code == code, ]
  x2 <- d2[d2$Experiment_Code == code, ]

  for (dataset in c("D1", "D2")) {

    x <- if (dataset == "D1") x1 else x2

    results[[length(results) + 1]] <- data.frame(
      Phase = code,
      Dataset = dataset,
      Observations = nrow(x),
      Start_Elapsed = min(x$Elapsed_Seconds),
      End_Elapsed = max(x$Elapsed_Seconds),
      Duration = max(x$Elapsed_Seconds) -
                 min(x$Elapsed_Seconds),
      Mean_Interval = mean(diff(x$Elapsed_Seconds)),
      Duplicate_Time = sum(duplicated(x$Elapsed_Seconds))
    )
  }
}

audit <- do.call(rbind, results)

write.csv(
  audit,
  file.path(
    output_dir,
    "Tables",
    "14_temporal_alignment_audit.csv"
  ),
  row.names = FALSE
)

# Compare sensor response by phase
# Original observation order is retained.
for (code in codes) {

  x1 <- d1[d1$Experiment_Code == code, ]
  x2 <- d2[d2$Experiment_Code == code, ]

  png(
    file.path(
      output_dir,
      "Figures",
      paste0("14_overlay_", code, ".png")
    ),
    width = 1800,
    height = 1200,
    res = 130
  )

  par(mfrow = c(4, 4), mar = c(3, 3, 3, 1))

  for (sensor in sensors[1:16]) {

    y1 <- x1[[sensor]]
    y2 <- x2[[sensor]]

    plot(
      seq_along(y1),
      y1,
      type = "l",
      col = "blue",
      main = paste(sensor, code),
      xlab = "Observation order",
      ylab = "Raw response"
    )

    lines(
      seq_along(y2),
      y2,
      col = "red"
    )

    legend(
      "topright",
      legend = c("Dataset 1", "Dataset 2"),
      col = c("blue", "red"),
      lty = 1,
      cex = 0.6
    )
  }

  dev.off()
}

cat("\n=== TEMPORAL ALIGNMENT AUDIT ===\n")
print(audit)

cat("\nTEMPORAL ALIGNMENT AUDIT COMPLETED!\n")