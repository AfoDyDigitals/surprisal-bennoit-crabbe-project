# Shared regression script. Usage:
#   Rscript shared/regress.R ns_verbs.csv results/ns_loglik.csv
# Both halves run the same models, so the two deltaLogLik curves are comparable.

library(lme4)

args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1])

# lmer silently drops rows with missing values, separately for each model. The models
# would then be fitted on different rows and their log-likelihoods not comparable.
surps <- c("surp_full", "surp_lam1", "surp_lam2", "surp_lam4", "surp_lam8")
used <- c("logRT", "subject", "item", "freq", "length", "freq_prev", "length_prev",
          "distance", surps, paste0(surps, "_prev"))
stopifnot(all(used %in% names(d)), !anyNA(d[used]))

m0 <- lmer(logRT ~ freq + length + freq_prev + length_prev +
             (1 | subject) + (1 | item), data = d, REML = FALSE)
m_dist <- update(m0, . ~ . + distance)
m_full <- update(m0, . ~ . + surp_full + surp_full_prev)
m_lam1 <- update(m0, . ~ . + surp_lam1 + surp_lam1_prev)
m_lam2 <- update(m0, . ~ . + surp_lam2 + surp_lam2_prev)
m_lam4 <- update(m0, . ~ . + surp_lam4 + surp_lam4_prev)
m_lam8 <- update(m0, . ~ . + surp_lam8 + surp_lam8_prev)

print(anova(m0, m_dist))              # does distance help at all?
print(fixef(m_dist)["distance"])      # positive = longer dependency, slower

ll <- c(base = logLik(m0), full = logLik(m_full), lam1 = logLik(m_lam1),
        lam2 = logLik(m_lam2), lam4 = logLik(m_lam4), lam8 = logLik(m_lam8))
write.csv(data.frame(model = names(ll), loglik = as.numeric(ll), n = nrow(d)),
          args[2], row.names = FALSE)
