import pickle
import os
import networkx as nx

GRAPH_STORE_DIR = "/Users/anuragkrishnavennela/Projects/Evidence-Extraction/Evidence-Extraction/graph_store"
graph_path = os.path.join(GRAPH_STORE_DIR, "eval_jimmywilson.gpickle")

with open(graph_path, 'rb') as f:
    G = pickle.load(f)

print(G.nodes["Summary"])
