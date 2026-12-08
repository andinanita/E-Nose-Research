
# ============================================
# ELECTRONIC NOSE RESEARCH
# DATASET INVENTORY
# ============================================

# 1. Menentukan lokasi dataset asli
data_path <- "D:/SPS/Datasets"

# 2. Memeriksa keberadaan folder
if (!dir.exists(data_path)) {
  stop("Folder dataset tidak ditemukan!")
}

# 3. Membaca seluruh daftar file
files <- list.files(
  path = data_path,
  recursive = TRUE,
  full.names = TRUE,
  all.files = FALSE
)

# 4. Mengambil informasi file
inventory <- data.frame(
  File_Name = basename(files),
  File_Path = files,
  Extension = tools::file_ext(files),
  File_Size_KB = round(
    file.info(files)$size / 1024, 2
  )
)

# 5. Melihat hasil inventarisasi
print(head(inventory, 20))

# 6. Menghitung jumlah file berdasarkan format
format_summary <- as.data.frame(
  table(inventory$Extension)
)

colnames(format_summary) <- c(
  "Format",
  "Total_Files"
)

print(format_summary)

# 7. Menyimpan hasil inventarisasi
output_path <- "D:/R_Research/Project/Output/Tables"

dir.create(
  output_path,
  recursive = TRUE,
  showWarnings = FALSE
)

write.csv(
  inventory,
  file.path(output_path, "dataset_inventory.csv"),
  row.names = FALSE
)

write.csv(
  format_summary,
  file.path(output_path, "format_summary.csv"),
  row.names = FALSE
)

print("INVENTARISASI DATASET BERHASIL!")