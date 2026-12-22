# Shared regression script. Usage:
#   Rscript shared/regress.R ns_verbs.csv results/ns_loglik.csv
# Both halves run the same models, so the two deltaLogLik curves are comparable.
# Fits one model per surprisal column in the table (surp_full, surp_lam1, ..., surp_lam32).

library(lme4)

args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1])

surps <- grep("^surp_(full|lam[0-9]+)$", names(d), value = TRUE)
# lmer silently drops rows with missing values, separately for each model. The models
# would then be fitted on different rows and their log-likelihoods not comparable.
used <- c("logRT", "subject", "item", "freq", "length", "freq_prev", "length_prev",
          "distance", surps, paste0(surps, "_prev"))
stopifnot("surp_full" %in% surps, all(used %in% names(d)), !anyNA(d[used]))

m0 <- lmer(logRT ~ freq + length + freq_prev + length_prev +
             (1 | subject) + (1 | item), data = d, REML = FALSE)
m_dist <- update(m0, . ~ . + distance)

print(anova(m0, m_dist))              # does distance help at all?
print(fixef(m_dist)["distance"])      # positive = longer dependency, slower

ll <- c(base = logLik(m0), sapply(surps, function(s)
  logLik(update(m0, as.formula(paste(". ~ . +", s, "+", paste0(s, "_prev")))))))
names(ll) <- c("base", sub("^surp_", "", surps))     # base, full, lam1, lam2, ...
write.csv(data.frame(model = names(ll), loglik = as.numeric(ll), n = nrow(d)),
          args[2], row.names = FALSE)
