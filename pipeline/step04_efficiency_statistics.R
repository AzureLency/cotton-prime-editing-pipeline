# From the repository root, run the Python demo first.
args <- commandArgs(trailingOnly = TRUE)
output <- if (length(args)) args[[1]] else file.path("results", "demo")
source_csv <- file.path(output, "tables", "ngs_summary.csv")
if (!file.exists(source_csv)) {
  stop("Missing ", source_csv, ". Run python pipeline/run_demo.py first.")
}

samples <- read.csv(source_csv)
if (!all(c("editing_rate", "data_source") %in% names(samples)) ||
    !nrow(samples) || !isTRUE(all(samples$data_source == "synthetic")) ||
    !is.numeric(samples$editing_rate) || any(!is.finite(samples$editing_rate)) ||
    any(samples$editing_rate < 0 | samples$editing_rate > 100)) {
  stop("Expected synthetic demo rows with numeric editing_rate values in [0, 100].")
}

message("Synthetic demo only")
print(summary(samples$editing_rate))
figures <- file.path(output, "figures")
dir.create(figures, recursive = TRUE, showWarnings = FALSE)
plot_path <- file.path(figures, "editing_rate_hist.png")
png(plot_path, width = 960, height = 640, res = 120)
hist(samples$editing_rate, breaks = seq(0, 100, 10),
     main = "Editing rates in synthetic demo data",
     xlab = "Simulated editing rate (%)", ylab = "Sample count",
     col = "#247568", border = "white")
dev.off()
message("Wrote ", plot_path)
