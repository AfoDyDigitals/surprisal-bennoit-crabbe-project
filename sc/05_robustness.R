# How firm is lambda_sc?  Rscript sc/05_robustness.R data/sc_verbs.csv [resamples]
library(lme4)
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1])
B <- if (length(args) > 1) as.integer(args[2]) else 100
surps <- grep("^surp_(full|lam[0-9]+)$", names(d), value = TRUE)
ctl <- lmerControl(calc.derivs = FALSE)
base <- "logRT ~ freq + length + freq_prev + length_prev + (1 | subject) + (1 | item)"
fit <- function(x, extra = "") lmer(as.formula(paste(base, extra)), x, REML = FALSE, control = ctl)
curve <- function(x, form = "+ %s + %s_prev") {
  l0 <- logLik(fit(x))
  sapply(surps, function(s) (logLik(fit(x, gsub("%s", s, form))) - l0) / nrow(x))
}
show <- function(lab, v) cat(sprintf("%-34s", lab), sprintf("%8.5f", v), " best:", names(which.max(v[-1])), "\n")
cat(sprintf("%-34s", ""), sprintf("%8s", sub("surp_", "", surps)), "\n")
show("all trials", curve(d))
show("critical sentences only", curve(d[d$split == "critical", ]))
show("control sentences only", curve(d[d$split == "control", ]))
if ("accuracy" %in% names(d)) show("readers with accuracy >= 70%", curve(d[d$accuracy >= .7, ]))
show("verb's surprisal only (no _prev)", curve(d, "+ %s"))
show("on top of distance", {
  l0 <- logLik(fit(d, "+ distance"))
  sapply(surps, function(s) (logLik(fit(d, paste0("+ distance + ", s, " + ", s, "_prev"))) - l0) / nrow(d))
})
cat("\nCoefficients per SD (verb, previous word), t in brackets\n")
for (s in surps) {
  k <- coef(summary(fit(d, paste0("+ ", s, " + ", s, "_prev"))))[c(s, paste0(s, "_prev")), ]
  cat(sprintf("%-11s %+.4f (%.1f)  %+.4f (%.1f)\n", s, k[1, 1], k[1, 3], k[2, 1], k[2, 3]))
}
if (B > 0) {
  set.seed(1)
  by <- split(d, d$item); isc <- grepl("^crit", names(by))
  # all draws are made here, before the parallel part, so that the seed fixes the result
  draws <- lapply(seq_len(B), function(b)
    c(sample(which(isc), replace = TRUE), sample(which(!isc), replace = TRUE)))
  one <- function(ids) {
    x <- do.call(rbind, Map(function(i, k) transform(by[[i]], item = paste0("b", k)), ids, seq_along(ids)))
    curve(x)
  }
  r <- do.call(rbind, parallel::mclapply(draws, one, mc.cores = if (.Platform$OS.type == "windows") 1 else 2))
  cat("\nBest lambda over", B, "resamples of the item sets\n")
  print(table(factor(surps[-1][max.col(r[, -1])], surps[-1])))
  cat("resamples where the best lambda beats full surprisal:", mean(apply(r[, -1], 1, max) > r[, 1]), "\n")
  cat("lam16 - lam8, 95% interval:", signif(quantile(r[, "surp_lam16"] - r[, "surp_lam8"], c(.025, .975)), 3), "\n")
  cat("lam8 - full, 95% interval:", signif(quantile(r[, "surp_lam8"] - r[, "surp_full"], c(.025, .975)), 3), "\n")
}
