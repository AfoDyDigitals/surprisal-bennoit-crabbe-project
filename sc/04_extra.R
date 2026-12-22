# Ex 4(c)(d): does surprisal explain the distance and condition effects?
#   Rscript sc/04_extra.R data/sc_verbs.csv 2      <- second argument: lambda_nat
library(lme4)
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1])
lam <- paste0("surp_lam", args[2])
stopifnot(lam %in% names(d))
add <- function(m, s) update(m, as.formula(paste(". ~ . +", s, "+", paste0(s, "_prev"))))

m0 <- lmer(logRT ~ freq + length + freq_prev + length_prev +
             (1 | subject) + (1 | item), data = d, REML = FALSE)

m_dist <- update(m0, . ~ . + distance)
b <- c(alone = fixef(m_dist)[["distance"]],
       with_full = fixef(add(m_dist, "surp_full"))[["distance"]],
       with_lossy = fixef(add(m_dist, lam))[["distance"]])
cat("Ex 4(c): coefficient of distance\n"); print(b)
cat("percent shrinkage\n"); print(round(100 * (1 - b[-1] / b[["alone"]]), 1))

d$condition <- relevel(factor(d$condition), ref = "Baseline")
m_cond <- update(m0, . ~ . + condition, data = d)
m_cond_lam <- add(m_cond, lam)
k <- grep("^condition", names(fixef(m_cond)), value = TRUE)
cat("\nEx 4(d): condition coefficients\n")
print(cbind(alone = fixef(m_cond)[k], with_lossy = fixef(m_cond_lam)[k]))
