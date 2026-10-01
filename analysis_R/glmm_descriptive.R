# Descriptive GLMMs, exactly as registered (prereg §5.1.8; protocol §5.3). No confirmatory decision depends on them.
#
#   Rscript analysis_R/glmm_descriptive.R <input.parquet> <ref_slot_type> <out_dir>
#
# Input (built by vnsoc.analysis.glmm_prep): one row per graded response with columns model, language, condition,
# format, group, atom_id, guideline, slot_type, label, has_superseded. Rows used: short answers at A1–A3 on conflict
# atoms (open models, greedy — the input holds greedy runs only).
# Outcomes: W = labels 3–6; E = labels 3–5 among value-stating answers (label != 6); error types label 3 (atoms with a
# superseded value only), label 4, label 5 — each versus all other responses.
# Formula: wrong ~ model * language + model * condition + slot_type + (1 + language | guideline) + (1 | atom_id);
# a factor with one level in the data is dropped from the formula (and logged).
# Estimation order (first that passes): glmer (bobyqa, maxfun 2e5; fails on error, convergence warning or singular fit)
# -> glmmTMB (fails on error, non-zero convergence code or pdHess = FALSE) -> glmer without the random slope ->
# glmmTMB without the random slope.
# Robustness: GLM with the same fixed effects; sandwich::vcovCL clustered by guideline (type HC2) and two-way
# guideline + atom (type HC1); disagreements in sign or in 95% CI exclusion of zero for model x language and
# model x condition terms are listed.
# Outputs: <out_dir>/glmm_<outcome>.csv (odds ratios, 95% Wald CI, step used), glmm_robust_<outcome>.csv,
# glmm_predicted_<outcome>.csv (probabilities at random effects = 0), glmm_meta.json.

suppressPackageStartupMessages({
  lib <- Sys.getenv("R_LIBS_USER")
  if (!nzchar(lib)) lib <- file.path(Sys.getenv("LOCALAPPDATA"), "R", "win-library",
                                     paste(R.version$major, strsplit(R.version$minor, ".", fixed = TRUE)[[1]][1], sep = "."))
  .libPaths(c(lib, .libPaths()))
  library(arrow); library(lme4); library(glmmTMB); library(sandwich); library(jsonlite)
})

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 3) stop("usage: Rscript glmm_descriptive.R <input.parquet> <ref_slot_type> <out_dir>")
inp <- args[1]; ref_slot <- args[2]; out_dir <- args[3]
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

d <- as.data.frame(read_parquet(inp))
d <- d[d$format == "short" & d$group == "conflict" & d$condition %in% c("A1", "A2", "A3") & !is.na(d$label), ]
relev <- function(x, ref) { x <- factor(x); if (ref %in% levels(x)) relevel(x, ref = ref) else x }
d$model <- relev(d$model, "qwen3_8b")
d$language <- relev(d$language, "vi")
d$condition <- relev(d$condition, "A1")
d$slot_type <- relev(d$slot_type, ref_slot)
d$atom_id <- factor(d$atom_id); d$guideline <- factor(d$guideline)

fixed_terms <- function(dd) {
  has <- function(v) nlevels(droplevels(dd[[v]])) > 1
  t <- character(0)
  if (has("model") && has("language")) t <- c(t, "model * language") else if (has("model")) t <- c(t, "model") else if (has("language")) t <- c(t, "language")
  if (has("model") && has("condition")) t <- c(t, "model * condition") else if (has("condition")) t <- c(t, "condition")
  if (has("slot_type")) t <- c(t, "slot_type")
  dropped <- c("model", "language", "condition", "slot_type")[!vapply(c("model", "language", "condition", "slot_type"), has, logical(1))]
  list(terms = if (length(t)) t else "1", dropped = dropped, slope = has("language"))
}

glmer_ok <- function(f, dd) {
  w <- NULL
  fit <- tryCatch(withCallingHandlers(
    glmer(f, data = dd, family = binomial,
          control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))),
    warning = function(x) { w <<- c(w, conditionMessage(x)); invokeRestart("muffleWarning") }),
    error = function(e) NULL)
  if (is.null(fit) || length(w) > 0 || isSingular(fit)) return(list(fit = NULL, why = c(if (is.null(fit)) "error", w, if (!is.null(fit) && isSingular(fit)) "singular")))
  list(fit = fit, why = character(0))
}

tmb_ok <- function(f, dd) {
  fit <- tryCatch(glmmTMB(f, data = dd, family = binomial), error = function(e) NULL)
  if (is.null(fit)) return(list(fit = NULL, why = "error"))
  if (fit$fit$convergence != 0 || !isTRUE(fit$sdr$pdHess)) return(list(fit = NULL, why = "convergence/pdHess"))
  list(fit = fit, why = character(0))
}

fit_chain <- function(dd, outcome) {
  ft <- fixed_terms(dd)
  rhs <- paste(ft$terms, collapse = " + ")
  re_slope <- if (ft$slope) "(1 + language | guideline)" else "(1 | guideline)"
  f1 <- as.formula(paste(outcome, "~", rhs, "+", re_slope, "+ (1 | atom_id)"))
  f3 <- as.formula(paste(outcome, "~", rhs, "+ (1 | guideline) + (1 | atom_id)"))
  steps <- list(list("glmer", f1, glmer_ok), list("glmmTMB", f1, tmb_ok),
                list("glmer_no_slope", f3, glmer_ok), list("glmmTMB_no_slope", f3, tmb_ok))
  log <- list()
  for (s in steps) {
    r <- s[[3]](s[[2]], dd)
    log[[s[[1]]]] <- r$why
    if (!is.null(r$fit)) return(list(fit = r$fit, step = s[[1]], log = log, rhs = rhs, dropped = ft$dropped))
  }
  list(fit = NULL, step = "none", log = log, rhs = rhs, dropped = ft$dropped)
}

or_table <- function(fit, step) {
  cf <- if (inherits(fit, "glmmTMB")) summary(fit)$coefficients$cond else summary(fit)$coefficients
  est <- cf[, 1]; se <- cf[, 2]
  data.frame(term = rownames(cf), estimate = est, se = se, OR = exp(est), lo95 = exp(est - 1.96 * se),
             hi95 = exp(est + 1.96 * se), p = 2 * pnorm(-abs(est / se)), step = step, row.names = NULL)
}

robust <- function(dd, outcome, rhs) {
  g <- glm(as.formula(paste(outcome, "~", rhs)), data = dd, family = binomial)
  b <- coef(g)
  v1 <- tryCatch(vcovCL(g, cluster = ~guideline, type = "HC2"), error = function(e) NULL)
  v2 <- tryCatch(vcovCL(g, cluster = ~guideline + atom_id, type = "HC1"), error = function(e) NULL)
  se1 <- if (is.null(v1)) NA else sqrt(diag(v1)); se2 <- if (is.null(v2)) NA else sqrt(diag(v2))
  data.frame(term = names(b), estimate = b, se_guideline_HC2 = se1, se_twoway_HC1 = se2,
             lo95_g = b - 1.96 * se1, hi95_g = b + 1.96 * se1, lo95_2w = b - 1.96 * se2, hi95_2w = b + 1.96 * se2,
             row.names = NULL)
}

disagreements <- function(glmm, rob) {
  key <- grepl(":", glmm$term) & (grepl("^model", glmm$term))
  m <- merge(glmm[key, c("term", "estimate", "lo95", "hi95")], rob, by = "term", suffixes = c("_glmm", "_glm"))
  if (!nrow(m)) return(m)
  excl <- function(lo, hi) lo > 0 | hi < 0
  m$sign_differs <- sign(m$estimate_glmm) != sign(m$estimate_glm)
  m$ci_excl_glmm <- excl(log(m$lo95), log(m$hi95))
  m$ci_excl_glm_g <- excl(m$lo95_g, m$hi95_g)
  m$ci_excl_glm_2w <- excl(m$lo95_2w, m$hi95_2w)
  m[m$sign_differs | m$ci_excl_glmm != m$ci_excl_glm_g | m$ci_excl_glmm != m$ci_excl_glm_2w, ]
}

predicted <- function(fit, dd) {
  grid <- unique(dd[, intersect(c("model", "language", "condition"), names(dd)), drop = FALSE])
  grid$slot_type <- factor(levels(dd$slot_type)[1], levels = levels(dd$slot_type))
  p <- if (inherits(fit, "glmmTMB")) predict(fit, newdata = grid, re.form = NA, type = "response", allow.new.levels = TRUE)
       else predict(fit, newdata = grid, re.form = NA, type = "response")
  cbind(grid, p_at_re0 = p)
}

outcomes <- list(
  W = list(data = d, y = as.integer(d$label %in% 3:6)),
  E = list(data = d[d$label != 6, ], y = as.integer(d$label[d$label != 6] %in% 3:5)),
  label3 = list(data = d[d$has_superseded, ], y = as.integer(d$label[d$has_superseded] == 3)),
  label4 = list(data = d, y = as.integer(d$label == 4)),
  label5 = list(data = d, y = as.integer(d$label == 5)))

meta <- list(input = inp, ref_slot_type = ref_slot, n_rows = nrow(d), outcomes = list())
for (nm in names(outcomes)) {
  o <- outcomes[[nm]]
  dd <- o$data; dd$y <- o$y
  if (nrow(dd) < 10 || length(unique(dd$y)) < 2) { meta$outcomes[[nm]] <- list(step = "skipped", n = nrow(dd)); next }
  r <- fit_chain(dd, "y")
  info <- list(step = r$step, n = nrow(dd), events = sum(dd$y), dropped_factors = r$dropped, failures = r$log, rhs = r$rhs)
  if (!is.null(r$fit)) {
    tab <- or_table(r$fit, r$step)
    write.csv(tab, file.path(out_dir, paste0("glmm_", nm, ".csv")), row.names = FALSE)
    rob <- robust(dd, "y", r$rhs)
    write.csv(rob, file.path(out_dir, paste0("glmm_robust_", nm, ".csv")), row.names = FALSE)
    dis <- disagreements(tab, rob)
    info$robust_disagreements <- if (nrow(dis)) dis$term else character(0)
    pr <- tryCatch(predicted(r$fit, dd), error = function(e) NULL)
    if (!is.null(pr)) write.csv(pr, file.path(out_dir, paste0("glmm_predicted_", nm, ".csv")), row.names = FALSE)
  }
  meta$outcomes[[nm]] <- info
}
writeLines(toJSON(meta, auto_unbox = TRUE, pretty = TRUE), file.path(out_dir, "glmm_meta.json"))
cat("GLMM:", paste(names(meta$outcomes), vapply(meta$outcomes, function(x) x$step, ""), sep = "=", collapse = "; "), "\n")
