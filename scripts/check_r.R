#!/usr/bin/env Rscript
# Check R packages and a small analysis in the Codespace.
suppressPackageStartupMessages({
  library(data.table)
  library(ggplot2)
  library(testthat)
})

# Fictional GWAS-style data; no workshop data are needed.
data <- data.table(position = c(100, 200, 300), p_value = c(0.1, 0.01, 0.001))
data[, minus_log10_p := -log10(p_value)]
expect_equal(data$minus_log10_p, c(1, 2, 3))

output <- tempfile(fileext = ".png")
plot <- ggplot(data, aes(position, minus_log10_p)) +
  geom_point() + labs(x = "Position", y = "-log10(p)")
ggsave(output, plot, width = 4, height = 3, units = "in")
if (!file.exists(output) || file.info(output)$size == 0) stop("Could not create the test plot")
unlink(output)
cat("R check passed: data.table, ggplot2 and testthat are available;\n")
cat("a small table was analysed and a test plot was created in a temporary file.\n")
