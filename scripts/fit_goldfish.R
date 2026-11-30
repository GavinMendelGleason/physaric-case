suppressPackageStartupMessages(library(goldfish))

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2) stop("usage: fit_goldfish.R <nodes.csv> <events.csv> <out.csv>")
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

model <- estimate(
  dependent ~ inertia(network, window = 14) + recip(network, window = 14) +
    trans(network, window = 14) + indeg(network) + outdeg(network) +
    same(nodes$exposed),
  model = "DyNAM",
  subModel = "choice",
  verbose = FALSE
)
print(summary(model))
cat("\nCOEF\n")
print(coef(model))
cat("\nNAMES\n")
print(names(model))
coef <- data.frame(term = names(coef(model)), estimate = as.numeric(coef(model)), se = as.numeric(model$standardErrors))
write.csv(coef, out_path, row.names = FALSE)
