
# ============================================================
# SCRIPT 20
# DOCUMENTATION & DATA DICTIONARY AUDIT
# E-NOSE PROJECT: EIGHT DATASETS
# ============================================================

rm(list = ls())
options(stringsAsFactors = FALSE)

# 1. PROJECT PATHS
dataset_root <- "D:/SPS/Datasets"

output_root <- "D:/R_Research/Project/Output/20_documentation_audit"

dir.create(
  output_root,
  recursive = TRUE,
  showWarnings = FALSE
)

# 2. IDENTIFY EIGHT DATASETS

dataset_map <- data.frame(
  Dataset_ID = sprintf("DS%02d", 1:8),
  Dataset_Name = c(
    "Calibration chemicals selection for electronic noses based on Silhouette coefficient",
    "Dataset for electronic nose from various beef cuts",
    "Mixed explosives dataset",
    "MOS-Based Gas and NIR Spectral Sensors Data for Quality Analysis of Fruits and Vegetables",
    "Multi-Task Spiking Neural Network for Simultaneous Vapor Recognition and Concentration Estimation",
    "NH3H2 Gas mixture dataset for Electronic Nose system",
    "Staircase thermal modulation artificial OB dataset",
    "The dataset for pork adulteration from electronic nose system"
  ),
  stringsAsFactors = FALSE
)

# 3. CHECK DATASET FOLDERS

folder_names <- basename(
  list.dirs(dataset_root, recursive = FALSE, full.names = TRUE)
)

dataset_map$Folder_Exists <- dataset_map$Dataset_Name %in% folder_names

cat("\n=== DATASET FOLDER CHECK ===\n")
print(dataset_map)

# 4. COLLECT ALL FILES

all_files <- list.files(
  dataset_root,
  recursive = TRUE,
  full.names = TRUE,
  all.files = TRUE,
  no.. = TRUE
)

all_files <- all_files[file.info(all_files)$isdir == FALSE]

# Exclude macOS metadata and temporary files
all_files <- all_files[
  !grepl("/__MACOSX/", all_files, fixed = TRUE) &
  !grepl("/._", all_files, fixed = TRUE) &
  !grepl("\\.DS_Store$", all_files)
]

# Exclude the duplicate ZIP archive at the root level
# from dataset folder inventory
all_files <- all_files[
  dirname(all_files) != dataset_root
]

# Identify dataset ID from parent folder
get_dataset_id <- function(path) {

  relative_path <- substring(
    path,
    nchar(dataset_root) + 2
  )

  first_folder <- strsplit(
    relative_path,
    "/|\\\\"
  )[[1]][1]

  match_id <- match(
    first_folder,
    dataset_map$Dataset_Name
  )

  if (is.na(match_id)) {
    return(NA_character_)
  }

  dataset_map$Dataset_ID[match_id]
}

dataset_ids <- vapply(
  all_files,
  get_dataset_id,
  character(1)
)

file_info <- file.info(all_files)

inventory <- data.frame(
  Dataset_ID = dataset_ids,
  File_Name = basename(all_files),
  File_Path = normalizePath(
    all_files,
    winslash = "/",
    mustWork = FALSE
  ),
  Extension = tolower(
    tools::file_ext(all_files)
  ),
  File_Size_KB = round(
    file_info$size / 1024,
    2
  ),
  stringsAsFactors = FALSE
)

write.csv(
  inventory,
  file.path(output_root, "20A_file_inventory.csv"),
  row.names = FALSE
)

# 5. FILE SUMMARY PER DATASET

file_summary <- do.call(
  rbind,
  lapply(dataset_map$Dataset_ID, function(id) {

    subset_data <- inventory[
      inventory$Dataset_ID == id,
    ]

    data.frame(
      Dataset_ID = id,
      Total_Files = nrow(subset_data),
      Total_Size_MB = round(
        sum(subset_data$File_Size_KB, na.rm = TRUE) / 1024,
        2
      ),
      CSV = sum(subset_data$Extension == "csv"),
      TXT = sum(subset_data$Extension == "txt"),
      XLSX = sum(subset_data$Extension == "xlsx"),
      XLS = sum(subset_data$Extension == "xls"),
      H5 = sum(subset_data$Extension == "h5"),
      ZIP = sum(subset_data$Extension == "zip"),
      PDF = sum(subset_data$Extension == "pdf")
    )
  })
)

write.csv(
  file_summary,
  file.path(output_root, "20B_dataset_file_summary.csv"),
  row.names = FALSE
)

# 6. IDENTIFY DOCUMENTATION FILES

documentation_files <- inventory[
  grepl(
    "readme|documentation|description|instruction|guide",
    inventory$File_Name,
    ignore.case = TRUE
  ),
]

write.csv(
  documentation_files,
  file.path(output_root, "20C_documentation_files.csv"),
  row.names = FALSE
)

# 7. IDENTIFY TABLE STRUCTURES

detect_separator <- function(line) {

  separators <- c(
    "," = ",",
    ";" = ";",
    "TAB" = "\t"
  )

  counts <- sapply(
    separators,
    function(x) {
      lengths(regmatches(
        line,
        gregexpr(x, line, fixed = TRUE)
      ))
    }
  )

  if (max(counts) == 0) {
    return("")
  }

  separators[which.max(counts)]
}

inspect_table <- function(path, dataset_id) {

  ext <- tolower(tools::file_ext(path))

  result <- tryCatch({

    if (ext %in% c("csv", "txt")) {

      first_line <- readLines(
        path,
        n = 1,
        warn = FALSE
      )

      if (length(first_line) == 0) {
        return(NULL)
      }

      sep <- detect_separator(first_line)

      if (sep == "") {
        header <- FALSE
        sep <- ""
      } else {
        header <- TRUE
      }

      dat <- read.table(
        path,
        header = header,
        sep = sep,
        nrows = 3,
        fill = TRUE,
        quote = "\"",
        comment.char = "",
        check.names = FALSE,
        stringsAsFactors = FALSE
      )

      columns <- if (header) {
        paste(names(dat), collapse = " | ")
      } else {
        paste0("V", seq_len(ncol(dat)), collapse = " | ")
      }

      data.frame(
        Dataset_ID = dataset_id,
        File_Name = basename(path),
        Format = ext,
        Sample_Rows = nrow(dat),
        Column_Count = ncol(dat),
        Column_Names = columns,
        Status = "Inspected"
      )

    } else {
      NULL
    }

  }, error = function(e) {

    data.frame(
      Dataset_ID = dataset_id,
      File_Name = basename(path),
      Format = ext,
      Sample_Rows = NA,
      Column_Count = NA,
      Column_Names = NA,
      Status = paste("Error:", conditionMessage(e))
    )
  })

  result
}

table_files <- inventory[
  inventory$Extension %in% c("csv", "txt"),
]

table_results <- lapply(
  seq_len(nrow(table_files)),
  function(i) {

    inspect_table(
      table_files$File_Path[i],
      table_files$Dataset_ID[i]
    )
  }
)

table_results <- Filter(
  Negate(is.null),
  table_results
)

if (length(table_results) > 0) {

  table_schema <- do.call(rbind, table_results)

  write.csv(
    table_schema,
    file.path(output_root, "20D_table_schema.csv"),
    row.names = FALSE
  )
}

# 8. EXCEL WORKBOOK INSPECTION

excel_files <- inventory[
  inventory$Extension %in% c("xlsx", "xls"),
]

excel_results <- list()

if (requireNamespace("readxl", quietly = TRUE)) {

  for (i in seq_len(nrow(excel_files))) {

    path <- excel_files$File_Path[i]

    sheets <- tryCatch(
      readxl::excel_sheets(path),
      error = function(e) character(0)
    )

    for (sheet in sheets) {

      dat <- tryCatch(
        readxl::read_excel(
          path,
          sheet = sheet,
          n_max = 5
        ),
        error = function(e) NULL
      )

      if (!is.null(dat)) {

        excel_results[[length(excel_results) + 1]] <-
          data.frame(
            Dataset_ID = excel_files$Dataset_ID[i],
            File_Name = basename(path),
            Sheet_Name = sheet,
            Column_Count = ncol(dat),
            Column_Names = paste(
              names(dat),
              collapse = " | "
            )
          )
      }
    }
  }

  if (length(excel_results) > 0) {

    excel_schema <- do.call(rbind, excel_results)

    write.csv(
      excel_schema,
      file.path(output_root, "20E_excel_sheet_schema.csv"),
      row.names = FALSE
    )
  }

} else {

  cat("\nPackage readxl belum tersedia.",
      "\nPemeriksaan Excel dilewati.\n")
}

# 9. HDF5 FILE IDENTIFICATION

h5_files <- inventory[
  inventory$Extension == "h5",
]

write.csv(
  h5_files,
  file.path(output_root, "20F_hdf5_inventory.csv"),
  row.names = FALSE
)

# 10. FINAL SUMMARY

cat("\n====================================\n")
cat("SCRIPT 20 COMPLETED\n")
cat("DOCUMENTATION & DATA DICTIONARY AUDIT\n")
cat("====================================\n")

print(file_summary)

cat("\nTotal datasets:", nrow(dataset_map))
cat("\nFolders found:", sum(dataset_map$Folder_Exists))
cat("\nTotal files:", nrow(inventory))

cat("\n\nOUTPUT DIRECTORY:\n")
cat(output_root)

cat("\n\nSCRIPT 20 FINISHED SUCCESSFULLY!\n")