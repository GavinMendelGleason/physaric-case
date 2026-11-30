suppressPackageStartupMessages(library(goldfish))

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 5) stop("usage: score_fixed.R <nodes.csv> <all_events.csv> <dependent_events.csv> <coef.csv> <out.csv>")
nodes_path <- args[[1]]
all_path <- args[[2]]
dep_path <- args[[3]]
coef_path <- args[[4]]
out_path <- args[[5]]

nodes <- read.csv(nodes_path, stringsAsFactors = FALSE)
nodes$label <- as.character(nodes$label)
nodes$exposed <- as.integer(nodes$exposed)
all_events <- read.csv(all_path, stringsAsFactors = FALSE)
dep_events <- read.csv(dep_path, stringsAsFactors = FALSE)
for (d in list(all_events, dep_events)) {
  d$sender <- as.character(d$sender)
  d$receiver <- as.character(d$receiver)
  d$increment <- 1
}
nodes <- defineNodes(nodes)
network <- defineNetwork(nodes = nodes, directed = TRUE)
network <- linkEvents(x = network, changeEvent = all_events, nodes = nodes)
dependent <- defineDependentEvents(events = dep_events, nodes = nodes, defaultNetwork = network)
coefs <- read.csv(coef_path, stringsAsFactors = FALSE)
coefs <- coefs[match(c("inertia", "recip", "trans", "indeg", "outdeg", "same"), coefs$term), ]
stopifnot(!any(is.na(coefs$estimate)))
model <- estimate(
  dependent ~ inertia(network, window = 14) + recip(network, window = 14) +
    trans(network, window = 14) + indeg(network) + outdeg(network) +
    same(nodes$exposed),
  model = "DyNAM",
  subModel = "choice",
  estimationInit = list(
    initialParameters = as.numeric(coefs$estimate),
    fixedParameters = as.numeric(coefs$estimate),
    maxIterations = 0,
    returnIntervalLogL = TRUE
  ),
  verbose = FALSE
)
out <- data.frame(time = dependent$time, logL = model$intervalLogL)
write.csv(out, out_path, row.names = FALSE)
cat("n", nrow(out), "mean_logL", mean(out$logL), "logLik", as.numeric(logLik(model)), "\n")
