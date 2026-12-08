
# ============================================
# ELECTRONIC NOSE RESEARCH
# SIGNAL DATA AUDIT
# ============================================

# 1. Memilih satu file TXT
file_path <- paste0(
  "D:/SPS/Datasets/",
  "Calibration chemicals selection for electronic noses based on Silhouette coefficient/",
  "data/dataset/jiaozhdf/",
  "20220414-bingtong-30ppm-1.txt"
)

# 2. Memeriksa keberadaan file
if (!file.exists(file_path)) {
  stop("File TXT tidak ditemukan!")
}

# 3. Membaca data mentah
raw_data <- read.table(
  file_path,
  header = FALSE,
  sep = "",
  stringsAsFactors = FALSE,
  check.names = FALSE,
  fill = TRUE,
  quote = "",
  comment.char = ""
)

# 4. Informasi dasar
cat("\n===== DATA DIMENSION =====\n")
print(dim(raw_data))

cat("\n===== NUMBER OF ROWS =====\n")
print(nrow(raw_data))

cat("\n===== NUMBER OF COLUMNS =====\n")
print(ncol(raw_data))

# 5. Melihat enam baris pertama
cat("\n===== FIRST SIX ROWS =====\n")
print(head(raw_data))

# 6. Memeriksa tipe data
cat("\n===== DATA STRUCTURE =====\n")
str(raw_data)

# 7. Memeriksa missing values
cat("\n===== MISSING VALUES =====\n")
missing_data <- colSums(is.na(raw_data))
print(missing_data)

# 8. Ringkasan data
cat("\n===== DATA SUMMARY =====\n")
print(summary(raw_data))

# 9. Menyimpan hasil audit
output_path <- "D:/R_Research/Project/Output/Tables"

dir.create(
  output_path,
  recursive = TRUE,
  showWarnings = FALSE
)

write.csv(
  data.frame(
    Column = seq_len(ncol(raw_data)),
    Missing_Values = missing_data
  ),
  file.path(output_path, "signal_audit_missing.csv"),
  row.names = FALSE
)

cat("\nSIGNAL AUDIT COMPLETED!\n")