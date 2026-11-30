suppressPackageStartupMessages(library(goldfish))

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 3) stop("usage: fit_founder_event_model.R <nodes.csv> <events.csv> <out.csv>")
nodes_path <- args[[1]]
events_path <- args[[2]]
out_path <- args[[3]]

nodes <- read.csv(nodes_path, stringsAsFactors = FALSE)
nodes$label <- as.character(nodes$label)
nodes$exposed <- as.integer(nodes$exposed)
events <- read.csv(events_path, stringsAsFactors = FALSE)
events$sender <- as.character(events$sender)
events$receiver <- as.character(events$receiver)
events$increment <- 1
nodes <- defineNodes(nodes)
network <- defineNetwork(nodes = nodes, directed = TRUE)
network <- linkEvents(x = network, changeEvent = events, nodes = nodes)
dependent <- defineDependentEvents(events = events, nodes = nodes, defaultNetwork = network)

rate <- estimate(
  dependent ~ 1 + indeg(network) + outdeg(network),
  model = "DyNAM", subModel = "rate", verbose = FALSE
)
choice <- estimate(
  dependent ~ inertia(network, window = 14) + recip(network, window = 14) +
    trans(network, window = 14) + indeg(network) + outdeg(network) +
    same(nodes$exposed),
  model = "DyNAM", subModel = "choice", verbose = FALSE
)
res <- data.frame(
  model = c(rep("rate", length(coef(rate))), rep("choice", length(coef(choice)))),
  term = c(names(coef(rate)), names(coef(choice))),
  estimate = c(as.numeric(coef(rate)), as.numeric(coef(choice))),
  se = c(as.numeric(rate$standardErrors), as.numeric(choice$standardErrors))
)
write.csv(res, out_path, row.names = FALSE)
cat("rate logLik", as.numeric(logLik(rate)), "choice logLik", as.numeric(logLik(choice)), "\n")
