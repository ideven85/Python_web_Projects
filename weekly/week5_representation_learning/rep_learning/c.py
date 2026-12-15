# %% [markdown]
# Replacing HNSW's upper hierarchy ($L_{\max} \dots L_1$) with an **$O(1)$ pre-computed mapping** eliminates the $O(\log N)$ tree-descent overhead during both graph construction and query routing.
#
# ### 1. Why HNSW Takes $O(\log N)$
#
# In standard HNSW, layers $L_{\max}$ down to $L_1$ exist solely to find a good **entry point** in the dense base layer ($L_0$).
#
# * **Search:** Costs $O(\log N)$ hops through upper layers before refining locally in $L_0$.
# * **Construction:** Inserting each of the $N$ nodes requires an $O(\log N)$ search to wire its edges, leading to $O(N \log N)$ build complexity.
#
# ### 2. $O(1)$ Pre-Computed Entry Mapping (Skipping Upper Layers)
#
# Instead of traversing hierarchical skip-list layers, map vectors directly into the $L_0$ neighborhood in $O(1)$ time using a deterministic projection:
#
# * **Locality-Sensitive Hashing (LSH) Direct Entry:**
# Project query or document vector $x \in \mathbb{R}^d$ using $b$ random hyperplanes $W \in \mathbb{R}^{b \times d}$:
#
# $$h(x) = \text{sign}(W x) \in \{0, 1\}^b$$
#
#
#
# Convert the $b$-bit signature into an integer index in $[0, 2^b - 1]$. Use a flat lookup array `entry_table[h(x)]` that points directly to a pre-assigned hub node in $L_0$ in **$O(1)$** time.
# * **Product Quantization (PQ) / Lattice Quantizer Lookup:**
# Split vector $x$ into $m$ sub-vectors and quantize each against small codebooks in $O(1)$ operations. The resulting code maps directly to a pre-computed entry node in $L_0$.
# * **Pre-Computed Cross-Encoder Adjacency Cache (Offline Graph):**
# During offline indexing, pre-compute the Cross-Encoder scores between each document and its $k$-nearest bi-encoder neighbors, storing only the top-$m$ verified edges in a flat array. At runtime, traversing to the best Cross-Encoder neighbor is an $O(1)$ memory read or a 1-hop lookup.
#
# ### 3. $O(1)$ Per-Node Graph Construction ($O(N)$ Total Build)
#
# To construct the base proximity graph without $O(\log N)$ search per insertion:
#
# * **Hash-Bucket Neighborhood Wiring:**
# 1. Compute the $O(1)$ multi-probe LSH bucket ID for each document vector $x_i$.
# 2. Append $x_i$ to `buckets[bucket_id]`.
# 3. Connect $x_i$ directly to up to $M$ existing nodes inside the same bucket (and 1-bit Hamming distance neighbor buckets).
# 4. **Result:** Per-node insertion drops from $O(\log N)$ to **$O(M) = O(1)$**, reducing total graph construction from $O(N \log N)$ to **$O(N)$**.
#
#
#
# ### 4. Minimal PyTorch / NumPy Implementation ($O(1)$ LSH Entry + Flat NSW)
#
# ```python
# import numpy as np
#
#
# class O1PrecomputedNSW:
#
#     def __init__(self, dim: int, num_bits: int = 12, max_degree: int = 16):
#         self.num_buckets = 1 << num_bits
#         self.max_degree = max_degree
#         # Fixed random projection matrix for O(1) hashing
#         self.planes = np.random.randn(dim, num_bits).astype(np.float32)
#         self.powers = (1 << np.arange(num_bits)).astype(np.int32)
#
#         # O(1) Pre-computed lookup structures
#         self.bucket_entry = np.full(self.num_buckets, -1, dtype=np.int32)
#         self.bucket_members = [[] for _ in range(self.num_buckets)]
#         self.adj_list = []
#
#     def _hash_o1(self, vecs: np.ndarray) -> np.ndarray:
#         # O(1) wrt N: matrix multiply (N x dim) @ (dim x num_bits) -> bit-pack to int
#         bits = (vecs @ self.planes) > 0
#         return bits.dot(self.powers)
#
#     def build_o1_per_node(self, vectors: np.ndarray):
#         N = len(vectors)
#         self.adj_list = [[] for _ in range(N)]
#         hashes = self._hash_o1(vectors)
#
#         for idx, h in enumerate(hashes):
#             members = self.bucket_members[h]
#             # Connect to up to max_degree existing nodes in the same bucket in O(1)
#             neighbors = members[-self.max_degree :]
#             for nb in neighbors:
#                 self.adj_list[idx].append(nb)
#                 if len(self.adj_list[nb]) < self.max_degree:
#                     self.adj_list[nb].append(idx)
#
#             members.append(idx)
#             if self.bucket_entry[h] == -1:
#                 self.bucket_entry[h] = idx  # Register O(1) entry point
#
#     def get_entry_and_candidates_o1(self, query_vec: np.ndarray) -> list[int]:
#         # O(1) direct jump to base layer entry node and its 1-hop neighborhood
#         h = int(self._hash_o1(query_vec[None, :])[0])
#         entry_node = self.bucket_entry[h]
#         if entry_node == -1:
#             return []
#         return [entry_node] + self.adj_list[entry_node]
#
# ```
#
# ### Complexity Comparison
#
# | Operation | Standard HNSW | LSH / Quantized $O(1)$-Mapped NSW |
# | --- | --- | --- |
# | **Entry Point Lookup** | $O(\log N)$ hierarchical hops | **$O(1)$** hash/table lookup |
# | **Per-Node Construction** | $O(\log N)$ greedy search | **$O(1)$** bucket link assignment |
# | **Total Build Time** | $O(N \log N)$ | **$O(N)$** |
# | **Cross-Encoder Rerank Calls** | $O(d \log N)$ | **$O(d)$** (1-hop from $O(1)$ entry) |
