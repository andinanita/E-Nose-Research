
# ============================================
# ELECTRONIC NOSE RESEARCH
# DATASET GROUPING
# ============================================

# 1. Lokasi dataset
data_path <- "D:/SPS/Datasets"

# 2. Memeriksa folder
if (!dir.exists(data_path)) {
  stop("Folder dataset tidak ditemukan!")
}

# 3. Membaca seluruh file
files <- list.files(
  path = data_path,
  recursive = TRUE,
  full.names = TRUE,
  all.files = FALSE
)

# 4. Membuat path relatif
root <- normalizePath(data_path, winslash = "/")
full_paths <- normalizePath(
  files,
  winslash = "/",
  mustWork = FALSE
)

relative_paths <- substring(
  full_paths,
  nchar(root) + 2
)

# 5. Mengidentifikasi kelompok dataset
dataset_name <- vapply(
  strsplit(relative_paths, "/", fixed = TRUE),
  function(x) {
    if (length(x) > 1) x[1] else "(Root)"
  },
  character(1)
)

# 6. Mengidentifikasi ekstensi
extension <- tolower(
  tools::file_ext(files)
)

# 7. Membuat tabel
dataset_summary <- data.frame(
  Dataset = dataset_name,
  Extension = extension
)

# 8. Menghitung jumlah file
summary_table <- as.data.frame(
  table(
    dataset_summary$Dataset,
    dataset_summary$Extension
  )
)

colnames(summary_table) <- c(
  "Dataset",
  "Extension",
  "Total_File"
)

summary_table <- summary_table[
  summary_table$Total_File > 0, 
]

# 9. Menampilkan hasil
print(
  summary_table,
  row.names = FALSE
)

# 10. Membuat folder output
output_path <- "D:/R_Research/Project/Output/Tables"

dir.create(
  output_path,
  recursive = TRUE,
  showWarnings = FALSE
)

# 11. Menyimpan hasil
write.csv(
  summary_table,
  file.path(output_path, "dataset_grouping.csv"),
  row.names = FALSE
)

# 12. Pesan keberhasilan
cat("\nDATASET GROUPING BERHASIL!\n")