
# ============================================================
# SCRIPT 15: MASTER INVENTORY OF 8 E-NOSE DATASETS
# Project: E-Nose Multi-Dataset Signal Analysis
# ============================================================

# 1. ROOT DIRECTORY
root_dir <- "D:/SPS/Datasets"

# 2. OUTPUT DIRECTORY
output_dir <- "D:/R_Research/Project/outputs/15_master_inventory"

dir.create(
  output_dir,
  recursive = TRUE,
  showWarnings = FALSE
)

# 3. CHECK ROOT DIRECTORY
if (!dir.exists(root_dir)) {
  stop("Dataset directory tidak ditemukan: ", root_dir)
}

# 4. IDENTIFY ALL DATASET FOLDERS
dataset_dirs <- list.dirs(
  root_dir,
  recursive = FALSE,
  full.names = TRUE
)

dataset_dirs <- dataset_dirs[
  !grepl("^\\.", basename(dataset_dirs))
]

cat("\n====================================\n")
cat("MASTER DATASET INVENTORY\n")
cat("====================================\n")

cat("\nJumlah folder dataset:", length(dataset_dirs), "\n")

# 5. COLLECT FILE INFORMATION
inventory_list <- list()

for (i in seq_along(dataset_dirs)) {

  current_dir <- dataset_dirs[i]
  dataset_name <- basename(current_dir)

  files <- list.files(
    current_dir,
    recursive = TRUE,
    full.names = TRUE,
    all.files = FALSE,
    include.dirs = FALSE
  )

  if (length(files) == 0) next

  info <- file.info(files)

  valid <- !is.na(info$size)

  files <- files[valid]
  info <- info[valid, , drop = FALSE]

  extensions <- tools::file_ext(files)

  extensions[extensions == ""] <- "[no extension]"

  inventory_list[[i]] <- data.frame(
    Dataset_ID = paste0("DS", sprintf("%02d", i)),
    Dataset_Name = dataset_name,
    File_Name = basename(files),
    File_Path = normalizePath(
      files,
      winslash = "/",
      mustWork = FALSE
    ),
    Extension = tolower(extensions),
    Size_KB = round(info$size / 1024, 2),
    stringsAsFactors = FALSE
  )
}

# 6. COMBINE INVENTORY
if (length(inventory_list) == 0) {
  stop("Tidak ditemukan file di dalam folder dataset.")
}

master_inventory <- do.call(rbind, inventory_list)

# 7. SUMMARY PER DATASET
dataset_summary <- aggregate(
  cbind(Size_KB) ~ Dataset_ID + Dataset_Name,
  data = master_inventory,
  FUN = sum
)

file_counts <- aggregate(
  File_Name ~ Dataset_ID + Dataset_Name,
  data = master_inventory,
  FUN = length
)

names(file_counts)[3] <- "Total_Files"

dataset_summary <- merge(
  dataset_summary,
  file_counts,
  by = c("Dataset_ID", "Dataset_Name")
)

dataset_summary$Size_MB <- round(
  dataset_summary$Size_KB / 1024, 2
)

# 8. SUMMARY BY FILE FORMAT
format_summary <- aggregate(
  File_Name ~ Dataset_ID + Extension,
  data = master_inventory,
  FUN = length
)

names(format_summary)[3] <- "Total_Files"

# 9. SAVE RESULTS
write.csv(
  master_inventory,
  file.path(output_dir, "master_inventory.csv"),
  row.names = FALSE
)

write.csv(
  dataset_summary,
  file.path(output_dir, "dataset_summary.csv"),
  row.names = FALSE
)

write.csv(
  format_summary,
  file.path(output_dir, "format_summary.csv"),
  row.names = FALSE
)

# 10. DISPLAY RESULTS
cat("\n=== DATASET SUMMARY ===\n")
print(dataset_summary, row.names = FALSE)

cat("\n=== FILE FORMAT SUMMARY ===\n")
print(format_summary, row.names = FALSE)

cat("\n=== TOTAL FILES ===\n")
cat(nrow(master_inventory), "\n")

cat("\n=== TOTAL DATASET FOLDERS ===\n")
cat(length(dataset_dirs), "\n")

cat("\nMASTER INVENTORY COMPLETED!\n")
cat("Output directory:", output_dir, "\n")