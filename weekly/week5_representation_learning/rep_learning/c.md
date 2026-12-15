Hybrid search means using two different retrieval techniques together: keyword-based search (Lexical/BM25) and semantic search (Dense/Vector).

Let me explain to you how it works and its benefits:

Lexical Search (Keyword): It specializes in finding accurate words. This is very important when you have to search for a specific name, unique ID, or a particular error code where words should match perfectly.

Dense Search (semantic): It understands the meaning behind the sentences, as we saw in the previous question ("money back" = "refund").

There are some shortcomings in relying on only one way. If you only use semantic search, sometimes it ignores the exact keywords (such as a specific software version).

In hybrid search, the system extracts different results in both of these ways and then combines their scores. This is usually done with the Reciprocal Rank Fusion (RRF) technique, which reranks the results from both sides and brings the most relevant chunks to the top.

This architecture works in exactly the same way that in hybrid recommendation systems, more accurate results are achieved by combining models such as knowledge graph embeddings and BERT. Adding different types of input signals and techniques greatly increases the accuracy and reliability of overall retrieval

Replacing HNSW's upper hierarchy ($L_{\max} \dots L_1$) with an **$O(1)$ pre-computed mapping** eliminates the $O(\log N)$ tree-descent overhead during both graph construction and query routing.

### 1. Why HNSW Takes $O(\log N)$

In standard HNSW, layers $L_{\max}$ down to $L_1$ exist solely to find a good **entry point** in the dense base layer ($L_0$).

* **Search:** Costs $O(\log N)$ hops through upper layers before refining locally in $L_0$.
* **Construction:** Inserting each of the $N$ nodes requires an $O(\log N)$ search to wire its edges, leading to $O(N \log N)$ build complexity.

### 2. $O(1)$ Pre-Computed Entry Mapping (Skipping Upper Layers)

Instead of traversing hierarchical skip-list layers, map vectors directly into the $L_0$ neighborhood in $O(1)$ time using a deterministic projection:

* **Locality-Sensitive Hashing (LSH) Direct Entry:**
  Project query or document vector $x \in \mathbb{R}^d$ using $b$ random hyperplanes $W \in \mathbb{R}^{b \times d}$:

$$h(x) = \text{sign}(W x) \in \{0, 1\}^b$$



Convert the $b$-bit signature into an integer index in $[0, 2^b - 1]$. Use a flat lookup array `entry_table[h(x)]` that points directly to a pre-assigned hub node in $L_0$ in **$O(1)$** time.
* **Product Quantization (PQ) / Lattice Quantizer Lookup:**
  Split vector $x$ into $m$ sub-vectors and quantize each against small codebooks in $O(1)$ operations. The resulting code maps directly to a pre-computed entry node in $L_0$.
* **Pre-Computed Cross-Encoder Adjacency Cache (Offline Graph):**
  During offline indexing, pre-compute the Cross-Encoder scores between each document and its $k$-nearest bi-encoder neighbors, storing only the top-$m$ verified edges in a flat array. At runtime, traversing to the best Cross-Encoder neighbor is an $O(1)$ memory read or a 1-hop lookup.

### 3. $O(1)$ Per-Node Graph Construction ($O(N)$ Total Build)

To construct the base proximity graph without $O(\log N)$ search per insertion:

* **Hash-Bucket Neighborhood Wiring:**
1. Compute the $O(1)$ multi-probe LSH bucket ID for each document vector $x_i$.
2. Append $x_i$ to `buckets[bucket_id]`.
3. Connect $x_i$ directly to up to $M$ existing nodes inside the same bucket (and 1-bit Hamming distance neighbor buckets).
4. **Result:** Per-node insertion drops from $O(\log N)$ to **$O(M) = O(1)$**, reducing total graph construction from $O(N \log N)$ to **$O(N)$**.



### 4. Minimal PyTorch / NumPy Implementation ($O(1)$ LSH Entry + Flat NSW)

```python
import numpy as np


class O1PrecomputedNSW:

  def __init__(self, dim: int, num_bits: int = 12, max_degree: int = 16):
    self.num_buckets = 1 << num_bits
    self.max_degree = max_degree
    # Fixed random projection matrix for O(1) hashing
    self.planes = np.random.randn(dim, num_bits).astype(np.float32)
    self.powers = (1 << np.arange(num_bits)).astype(np.int32)

    # O(1) Pre-computed lookup structures
    self.bucket_entry = np.full(self.num_buckets, -1, dtype=np.int32)
    self.bucket_members = [[] for _ in range(self.num_buckets)]
    self.adj_list = []

  def _hash_o1(self, vecs: np.ndarray) -> np.ndarray:
    # O(1) wrt N: matrix multiply (N x dim) @ (dim x num_bits) -> bit-pack to int
    bits = (vecs @ self.planes) > 0
    return bits.dot(self.powers)

  def build_o1_per_node(self, vectors: np.ndarray):
    N = len(vectors)
    self.adj_list = [[] for _ in range(N)]
    hashes = self._hash_o1(vectors)

    for idx, h in enumerate(hashes):
      members = self.bucket_members[h]
      # Connect to up to max_degree existing nodes in the same bucket in O(1)
      neighbors = members[-self.max_degree :]
      for nb in neighbors:
        self.adj_list[idx].append(nb)
        if len(self.adj_list[nb]) < self.max_degree:
          self.adj_list[nb].append(idx)

      members.append(idx)
      if self.bucket_entry[h] == -1:
        self.bucket_entry[h] = idx  # Register O(1) entry point

  def get_entry_and_candidates_o1(self, query_vec: np.ndarray) -> list[int]:
    # O(1) direct jump to base layer entry node and its 1-hop neighborhood
    h = int(self._hash_o1(query_vec[None, :])[0])
    entry_node = self.bucket_entry[h]
    if entry_node == -1:
      return []
    return [entry_node] + self.adj_list[entry_node]

```

### Complexity Comparison

| Operation | Standard HNSW | LSH / Quantized $O(1)$-Mapped NSW |
| --- | --- | --- |
| **Entry Point Lookup** | $O(\log N)$ hierarchical hops | **$O(1)$** hash/table lookup |
| **Per-Node Construction** | $O(\log N)$ greedy search | **$O(1)$** bucket link assignment |
| **Total Build Time** | $O(N \log N)$ | **$O(N)$** |
| **Cross-Encoder Rerank Calls** | $O(d \log N)$ | **$O(d)$** (1-hop from $O(1)$ entry) |

The easiest way to remember the quantization family in representation learning and vector search is by **how each method slices or approximates a vector**:

### Quick Mental Model ("How It Cuts the Vector")

* **Scalar Quantization (SQ / FSQ):** Rounds **each single number** independently (e.g., `float32` $\to$ `int8`).
* **Vector Quantization (VQ / VQ-VAE):** Replaces the **entire vector** at once with the closest vector from a single learned codebook.
* **Product Quantization (PQ):** Chops the vector **horizontally into $M$ smaller chunks** (sub-vectors) and quantizes each chunk separately.
* **Residual Vector Quantization (RVQ / RQ):** Quantizes the whole vector, then **quantizes the leftover error (residual)** step-by-step in a stack.
* **Binary Quantization / LSH (SimHash):** Compresses each dimension or random projection into a **single bit (`0` or `1`)** based on its sign.

### Comparison of Quantization Techniques in Representation Learning

| Name & Acronym | Core Mechanism | Where You See It Used |
| --- | --- | --- |
| **Vector Quantization (VQ / VQ-VAE)** | Maps full vector $x \in \mathbb{R}^D$ to 1 nearest centroid in codebook $C$ | Image/audio tokens (VQ-VAE, VQGAN) |
| **Product Quantization (PQ)** | Splits $D$-dim vector into $M$ sub-vectors of size $D/M$; quantizes each independently | FAISS (`IndexPQ`), **wav2vec 2.0** speech representations |
| **Optimized PQ (OPQ)** | Multiplies vector by a learned rotation matrix $R$ before running PQ to balance variance | FAISS high-accuracy vector compression |
| **Residual Quantization (RVQ / RQ)** | Iteratively quantizes the error: $\hat{x} = c_1(x) + c_2(x - c_1(x)) + \dots$ | Neural audio codecs (EnCodec, SoundStream), RQ-Transformer |
| **Additive Quantization (AQ)** | Represents vector as the sum of $M$ full-dimensional codebook vectors without stage-wise greedy residuals | Extreme vector compression |
| **Finite Scalar Quantization (FSQ)** | Projects to a low dimension (e.g., $d=6$) and rounds each scalar to fixed integer levels (no codebook lookup) | Modern replacement for VQ-VAE (no codebook collapse) |
| **Inverted File (IVF)** | Coarse K-Means clustering that partitions the whole space into Voronoi buckets | First-stage coarse routing in `IVF-PQ` |

### 3-Second Mnemonic to Remember the Big Three

* **VQ = "One Big Lookup"** (1 whole vector $\to$ 1 ID).
* **PQ = "Split & Lookup"** (Chop vector into $M$ pieces $\to$ $M$ IDs side-by-side, Cartesian *product* of codebooks).
* **RVQ = "Pass-the-Error Lookup"** (Quantize $\to$ subtract $\to$ quantize the remainder $\to$ $M$ IDs stacked in depth).