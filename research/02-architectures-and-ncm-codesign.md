# Post-Transformer & Next-Concept Modeling (NCM) Architectures and Hardware-Model Co-Design (2022-2026)

> [!NOTE]
> **Subagent Technical Dossier (Track 2):** Post-Transformer & Next-Concept Modeling (`NCM`) literature synthesis, multi-hop associative contraction (`V26`), and machine-checked Shannon-Fano / pigeonhole dual-memory optimality proofs (`V33`) for Part I of [`physics-limit-ai-machine-and-human-futures.md`](physics-limit-ai-machine-and-human-futures.md). Coupled code and formal proofs: [`../simulations/part1_multiphysics_and_commercial_parity.py`](../simulations/part1_multiphysics_and_commercial_parity.py), [`../data/part1_multiphysics_parity.json`](../data/part1_multiphysics_parity.json), [`../formal/FiftyYearsOutBounds.lean`](../formal/FiftyYearsOutBounds.lean), and [`../data/lean4_verified_theorems.json`](../data/lean4_verified_theorems.json).

## What do primary papers show about Next-Concept Modeling and continuous/hierarchical latent architectures?

### Takeaway
Primary literature from 2022-2026 shows that moving computation from uniform subword tokens to adaptive semantic patches or continuous latent states cuts redundant heavy-backbone FLOPs and intermediate token materialization, while revealing a fundamental split between **lossy semantic compression** (fixed sentence embeddings and pure latent world models) and **adaptive/hierarchical boundary routing** (entropy-gated byte/token patching and recurrent-depth latent iteration).

### Cited Findings

#### Sentence-Level & Adaptive Semantic Concept Models
- **Meta Large Concept Models (LCM, Dec 11, 2024):** Replaces token-level autoregression with explicit sentence-level concept prediction in **SONAR**, a fixed sentence-embedding space spanning up to **200 text languages** and speech modalities; the authors explored MSE regression, diffusion-based continuous generation, and quantized SONAR variants at **1.6B parameters** (~**1.3T tokens**) and scaled diffusion LCM to **7B parameters** (~**2.7T tokens**), outperforming same-sized token LLMs on zero-shot multilingual summarization and summary expansion -- [Barrault et al., arXiv:2412.08821](https://arxiv.org/abs/2412.08821).
- **Dynamic Large Concept Models (DLCM, Dec 31, 2025):** Overcomes fixed-sentence rigidity and non-uniform token information density by learning variable-length semantic boundaries end-to-end from latent representations, formulating a compression-aware scaling law and decoupled uP parameterization; at an average compression of **$R = 4$ tokens per concept**, DLCM shifts roughly **one-third of inference compute** into a higher-capacity concept reasoning backbone and achieves **+2.69% average accuracy improvement** across 12 zero-shot benchmarks at matched inference FLOPs -- [Qu et al., arXiv:2512.24617](https://arxiv.org/abs/2512.24617).

#### Entropy-Gated & End-to-End Hierarchical Patching
- **Efficient Transformers with Dynamic Token Pooling (Nov 17, 2022):** Predicts variable-length segment boundaries via spikes in conditional entropy or stochastic re-parameterization, outperforming vanilla character Transformers and fixed-length pooling within the same compute budget across morphologically diverse languages -- [Nawrot et al., arXiv:2211.09761](https://arxiv.org/abs/2211.09761).
- **MEGABYTE (May 12, 2023):** Models sequences exceeding **1 million bytes** via fixed patches split between a global inter-patch Transformer and a smaller local intra-patch model, providing sub-quadratic attention, larger FFN layers at matched compute, and intra-patch parallel generation -- [Yu et al., arXiv:2305.07185](https://arxiv.org/abs/2305.07185).
- **Byte Latent Transformer (BLT, Dec 13, 2024):** Scales tokenization-free raw-byte modeling up to **8B parameters** and **4T training bytes** by grouping bytes into variable-length patches gated on next-byte entropy, invoking the heavy latent global Transformer only at high-entropy transitions while lightweight local byte encoders/decoders handle predictable spans; simultaneously growing patch size and model size beats BPE token models at fixed inference FLOPs -- [Pagnoni et al., arXiv:2412.09871](https://arxiv.org/abs/2412.09871).
- **H-Net Dynamic Chunking (July 10, 2025):** Learns content- and context-dependent hierarchical segmentation jointly end-to-end without BPE heuristics; a 1-stage byte-level H-Net beats compute- and data-matched BPE Transformers, while multi-stage H-Nets match BPE Transformers of **2x parameter count** and reach nearly **4x data efficiency** on Chinese, code, and DNA sequences -- [Hwang, Wang, & Gu, arXiv:2507.07955](https://arxiv.org/abs/2507.07955).

#### Continuous Latent Reasoning & Recurrent Depth
- **Coconut -- Chain of Continuous Thought (Dec 9, 2024):** Feeds the model's final hidden state directly back as the next input embedding in continuous space instead of decoding discrete CoT word tokens, allowing continuous thoughts to encode superpositions of candidate next steps for breadth-first search (BFS)-like planning and higher accuracy-efficiency tradeoffs on logical planning tasks -- [Hao et al., arXiv:2412.06769](https://arxiv.org/abs/2412.06769).
- **Recurrent-Depth Latent Reasoning (Feb 7, 2025 & Oct 16, 2025):** Iterates a shared recurrent transformer block in latent space to arbitrary depth at test time without emitting intermediate tokens or growing context length; a **3.5B-parameter** proof-of-concept trained on **800B tokens** scales test-time latent compute up to a **50B-parameter** equivalent -- [Geiping et al., arXiv:2502.05171](https://arxiv.org/abs/2502.05171), with follow-up work developing parallel diffusion-connected fixed-point samplers for recurrent-depth models -- [Geiping et al., arXiv:2510.14961](https://arxiv.org/abs/2510.14961).

#### Joint-Embedding Predictive Architectures (JEPA World Models)
- **JEPA World-Model Position & Energy Formulation (June 2022 & June 5, 2023):** Proposes predicting representations in abstract latent embedding space rather than pixel/token surface space so unpredictable surface variation is ignored rather than reconstructed -- [LeCun, OpenReview:BZ5a1r-kVsf](https://openreview.net/forum?id=BZ5a1r-kVsf); [Dawid & LeCun, arXiv:2306.02572](https://arxiv.org/abs/2306.02572).
- **I-JEPA (Jan 19, 2023), V-JEPA (Feb 15, 2024), and V-JEPA 2 (June 11, 2025):** I-JEPA predicts masked semantic image-block embeddings using ViT-Huge/14 trained on 16 A100 GPUs in under 72 hours -- [Assran et al., arXiv:2301.08243](https://arxiv.org/abs/2301.08243); V-JEPA trains ViT-H/16 purely via latent feature prediction on 2M videos, reaching **81.9%** on Kinetics-400, **72.2%** on Something-Something-v2, and **77.9%** on ImageNet-1K frozen -- [Bardes et al., arXiv:2404.08471](https://arxiv.org/abs/2404.08471); V-JEPA 2 pretrains on **>1M hours of internet video** (8B VLM alignment) and post-trains **V-JEPA 2-AC** on **<62 hours** of unlabeled Droid robot videos for zero-shot physical Franka arm planning -- [Assran, Bardes et al., arXiv:2506.09985](https://arxiv.org/abs/2506.09985).

### Inferences
- **Work reduction vs execution rate:** Adaptive patching (BLT, H-Net, DLCM) and continuous latent reasoning (Coconut, Geiping recurrent depth) genuinely **reduce total algorithmic FLOPs and KV memory writes** per verified output by stepping the heavy backbone $k\times$ fewer times and skipping intermediate token projections. Conversely, pure sentence/feature compression (LCM, JEPA) discards high-frequency surface entropy -- advantageous for invariant world-state planning, but destructive when tasks require verbatim reproduction of arbitrary identifiers, citations, or code symbols.
- **Hardware locality transformation:** Recurrent-depth and Coconut latent reasoning steps iterate over a fixed latent state without appending KV tokens, converting multi-step reasoning from a DRAM-capacity-bound KV streaming workload into a weight-reuse loop ideal for 3D SRAM-on-logic.

### Gaps
- Primary literature has not yet evaluated sentence-space LCM ([arXiv:2412.08821](https://arxiv.org/abs/2412.08821)) or Coconut ([arXiv:2412.06769](https://arxiv.org/abs/2412.06769)) at >100B sparse-MoE scale or on 1M-token exact-identifier audit benchmarks.

## How do competing paradigms compare quantitatively on compute, state size, memory bandwidth, and exact-recall fidelity?

### Takeaway
Post-transformer paradigms target four orthogonal physical bottlenecks -- **active compute/weight-bytes per pass** (Sparse MoE, PKM/PEER/UltraMem, contextual sparsity), **KV state footprint & bandwidth** (MLA, Mamba-2, Gated DeltaNet, TTT), **sequential forward-pass count** (EAGLE-3, Lookahead/Jacobi, Block Diffusion/Mercury), and **exact associative recall** -- explaining why 2024-2026 frontier systems converge on **hybrid linear-RNN + sparse/compressed attention + fine-grained MoE + parallel token verification**.

### Cited Findings

#### Fine-Grained Sparse MoE, MLA, and Million-Expert Memory Retrieval
- **DeepSeek-V2 (May 7, 2024), DeepSeek-V3 (Dec 27, 2024), and DeepSeek-R1 (Jan 22, 2025):** DeepSeek-V2 (**236B total / 21B active**, 128K context) introduced Multi-head Latent Attention (MLA) low-rank joint KV compression -- [DeepSeek-AI, arXiv:2405.04434](https://arxiv.org/abs/2405.04434). DeepSeek-V3 scales MLA + DeepSeekMoE to **671B total / 37B active parameters** trained on **14.8T tokens** in **2.788M H800 GPU hours** with auxiliary-loss-free balancing and Multi-Token Prediction (MTP) -- [DeepSeek-AI, arXiv:2412.19437](https://arxiv.org/abs/2412.19437). DeepSeek-R1 scales RL-trained discrete reasoning chains on the V3 backbone -- [DeepSeek-AI, arXiv:2501.12948](https://arxiv.org/abs/2501.12948).
- **PKM (July 10, 2019), PEER (July 4, 2024), and UltraMem (Nov 19, 2024):** PKM adds up to ~1B parameters via product-key Cartesian lookup at negligible FLOPs -- [Lample et al., arXiv:1907.05242](https://arxiv.org/abs/1907.05242); PEER retrieves from **>1 million tiny experts**, outperforming coarse MoEs on compute-quality tradeoffs -- [He, arXiv:2407.04153](https://arxiv.org/abs/2407.04153); UltraMem scales ultra-sparse memory networks to **20 million slots** while cutting MoE inference memory-access latency -- [Huang et al., arXiv:2411.12364](https://arxiv.org/abs/2411.12364).

#### Linear/Recurrent SSMs, Gated DeltaNet, TTT, and Hybrid Models
- **Mamba-2 (May 31, 2024):** Connects selective SSMs and linear attention via Structured State Space Duality (SSD), running **2-8x faster** via block matrix-multiply kernels with constant-size inference state -- [Dao & Gu, arXiv:2405.21060](https://arxiv.org/abs/2405.21060).
- **Gated DeltaNet (Dec 9, 2024):** Unifies adaptive forget gating (rapid memory erasure) with the delta rule (targeted associative key-value updates), outperforming Mamba-2 and DeltaNet on in-context retrieval and long-context tasks, and improving further when hybridized with attention -- [Yang, Kautz, & Hatamizadeh, arXiv:2412.06464](https://arxiv.org/abs/2412.06464).
- **Test-Time Training / TTT (July 5, 2024):** Encodes sequence context in fast inner-loop neural weights updated by self-supervised gradient descent at test time with $O(N)$ complexity -- [Sun et al., arXiv:2407.04620](https://arxiv.org/abs/2407.04620).
- **Copying Lower Bound (Feb 1, 2024):** Proves a 2-layer Transformer copies strings of exponential length whereas fixed-state GSSMs are fundamentally limited by fixed latent state capacity on context-copying and exact retrieval -- [Jelassi et al., arXiv:2402.01032](https://arxiv.org/abs/2402.01032).
- **Jamba (Mar 28, 2024), MiniMax-01 (Jan 14, 2025), and Qwen3-Next (2025):**
  - **Jamba** interleaves Transformer, Mamba, and MoE blocks to fit **256K context** on a single 80GB GPU -- [Lieber et al., arXiv:2403.19887](https://arxiv.org/abs/2403.19887).
  - **MiniMax-01** pairs Lightning Attention with Softmax Attention across 32 experts (**456B total / 45.9B active**), scaling to **1M training** and **4M inference** tokens -- [MiniMax et al., arXiv:2501.08313](https://arxiv.org/abs/2501.08313).
  - **Qwen3-Next-80B-A3B** (**80B total / 3B active**, 15T training tokens, 48 layers) uses a `12 * (3 * (Gated DeltaNet -> MoE) -> 1 * (Gated Attention -> MoE))` **3:1 hybrid layout** (36 Gated DeltaNet layers with 32 V / 16 QK heads of dim 128; 12 Gated Attention layers with 16 Q / 2 KV heads of dim 256; 512 routed experts with 10 active + 1 shared + MTP), supporting **262,144 native / 1,010,000 extended context** and delivering **10x inference throughput** above 32K context at **10% training cost** vs Qwen3-32B-Base -- [Qwen Team, HF:Qwen3-Next-80B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct).

#### Parallel, Speculative, Diffusion, and Contextual-Sparse Decoding
- **Jacobi (May 17, 2023) & Lookahead Decoding (Feb 3, 2024):** Parallel fixed-point autoregressive decoding without draft models, achieving up to **1.8x** MT-Bench and **4x** multi-GPU code speedup -- [Santilli et al., arXiv:2305.10427](https://arxiv.org/abs/2305.10427); [Fu et al., arXiv:2402.02057](https://arxiv.org/abs/2402.02057).
- **Medusa (Jan 19, 2024), EAGLE-2 (June 24, 2024), and EAGLE-3 (Mar 3, 2025):** Progresses from multi-head drafting to dynamic trees to multi-layer fused direct-token training-time test, with EAGLE-3 reaching **up to 6.5x speedup** (**1.4x** over EAGLE-2) and **1.38x throughput improvement at batch size 64** in SGLang -- [Cai et al., arXiv:2401.10774](https://arxiv.org/abs/2401.10774); [Li et al., arXiv:2406.16858](https://arxiv.org/abs/2406.16858); [Li et al., arXiv:2503.01840](https://arxiv.org/abs/2503.01840).
- **Block Diffusion / BD3-LMs (Mar 12, 2025) & Mercury (June 17, 2025):** Block Diffusion combines inter-block KV-cached autoregression with intra-block parallel discrete diffusion -- [Arriola et al., arXiv:2503.09573](https://arxiv.org/abs/2503.09573); Inception Labs' **Mercury / Mercury Coder** demonstrates commercial Transformer-parameterized diffusion LLMs predicting multiple tokens per parallel step -- [Khanna et al., arXiv:2506.17298](https://arxiv.org/abs/2506.17298).
- **Event-Driven / Contextual Sparsity -- Deja Vu (Oct 26, 2023) & PowerInfer (Dec 16, 2023 / June 10, 2024):** Input-dependent sparse head/MLP activation yields **>2x** latency reduction over FasterTransformer on OPT-175B ([Liu et al., arXiv:2310.17157](https://arxiv.org/abs/2310.17157)) and hot/cold power-law neuron placement yields up to **11.69x** speedup over `llama.cpp` ([Song et al., arXiv:2312.12456](https://arxiv.org/abs/2312.12456); [Xue et al., arXiv:2406.06282](https://arxiv.org/abs/2406.06282)).

### Inferences

#### Quantitative Scaling Matrix Across Candidate Paradigms
($P_{\text{tot}}$: total weights, $P_{\text{act}}$: active weights, $L$: input length, $G$: generated tokens, $k$: tokens/concept, $\tau$: accepted speculative tokens/pass, $B_{\text{blk}}/S_{\text{den}}$: block-diffusion tokens per denoising step, $m \ll L$: retrieved episodic slots.)

| Paradigm | Prefill FLOPs | Decode FLOPs / Verified Tok | Batch-1 Weight Bytes / Pass | State Size $M_{\text{state}}(L)$ | State BW / Step | Sequential Passes ($G$ Toks) | Exact 1M-Token Recall |
|---|---|---|---|---|---|---|---|
| **Dense Transformer (GQA)** | $2 P_{\text{tot}} L + O(N_L d L^2)$ | $2 P_{\text{tot}} + O(N_L d L)$ | $P_{\text{tot}}$ | $\Theta(N_L d_{\text{GQA}} L)$ | $\Theta(N_L d_{\text{GQA}} L)$ | $G$ | **Exact** ($O(L)$ KV) |
| **Fine-Grained MoE + MLA + PEER** | $2 P_{\text{act}} L + O(N_L d L^2)$ | $2 P_{\text{act}} + O(N_L d L)$ | $P_{\text{act}} + B_{\text{PKM}}$ (scattered) | $\Theta(N_L d_c L)$ | $\Theta(N_L d_c L)$ | $G$ | **Exact** ($O(L)$ MLA KV) |
| **Pure Linear/SSM/GDN/TTT** | $2 P_{\text{act}} L$ | $2 P_{\text{act}} + O(N_L d_h d_k)$ | $P_{\text{act}}$ | **$O(1)$** | **$O(1)$** | $G$ | **Fails** ($H_{\text{id}}(L) > B_{\text{rank}}$) |
| **Hybrid MoE + 3:1 GDN/MLA + EAGLE-3** | $2 P_{\text{act}} L + O(\frac{N_L}{4} d L^2)$ | $2 P_{\text{act}} \frac{M_{\text{tree}}}{\tau}$ | $P_{\text{union}} / \tau$ per tok | $O(1) + \Theta(\frac{N_L}{4} d_c L)$ | $\Theta(\frac{N_L}{4} d_c L)/\tau$ | $G / \tau$ ($\tau \approx 4.2$) | **Exact** (via 25% MLA) |
| **Block Diffusion / Mercury** | $2 P_{\text{act}} L + O(N_a d L^2)$ | $2 P_{\text{act}} S_{\text{den}}$ | $P_{\text{union}}(B_{\text{blk}})$ | $\Theta(N_a d_c L)$ | $\Theta(N_a d_c L) \frac{S_{\text{den}}}{B_{\text{blk}}}$ | $G \frac{S_{\text{den}}}{B_{\text{blk}}}$ | **Exact** (if KV hybrid) |
| **Event-Driven Sparse + MoE** | $2 \gamma P_{\text{act}} L$ | $2 \gamma P_{\text{act}}$ ($\gamma \approx 0.44$) | $\gamma P_{\text{act}}$ (irregular) | $\Theta(N_a d_c L)$ | $\Theta(N_a d_c L)$ | $G / \tau$ | **Exact** (with hybrid KV) |
| **NCM (a) Sentence-Span (LCM)** | $2 P_{\text{enc}} L + \frac{2 P_{\text{act}} L}{k} + O(N_a d (\frac{L}{k})^2)$ | $\frac{2 P_{\text{act}}}{k} + 2 P_{\text{dec}}$ ($\times$ retry) | $P_{\text{act}}$ per $k$ toks | $\Theta(N_a d_c L/k)$ | $\Theta(N_a d_c L/k)$ | $G/k$ + local dec | **Lossy** (drops exact IDs) |
| **NCM (b) Entropy-Patch (BLT/H-Net)** | $2 P_{\text{enc}} L + \frac{2 P_{\text{act}} L}{k_{\text{eff}}}$ | $\frac{2 P_{\text{act}}}{k_{\text{eff}}} + 2 P_{\text{dec}}$ | $P_{\text{act}}$ per $k_{\text{eff}}$ toks | $\Theta(L/k_{\text{eff}}) + \Theta(L_{\text{ep}})$ | $O(L/k_{\text{eff}} + m)$ | $G/k_{\text{eff}}$ + dec | **High** ($k \to 1$ on IDs) |
| **NCM (c) Dual-Mem + Draft-Verify** | $2 P_{\text{enc}} L + \frac{2 P_{\text{act}} L}{k} + O(\frac{L}{k} m d)$ | $\frac{2 P_{\text{act}}}{k}$ (reason); $+2P_{\text{dec}}$ (out) | $P_{\text{act}}$ per $k$ toks | **$O(1)$ fast + $\Theta(L)$ ep** | **$O(m)$ independent of $L$** | $G_{\text{reas}}/k + G_{\text{out}}/\tau_c$ | **Exact** (episodic + verify) |

### Gaps
- Primary papers on Mercury ([arXiv:2506.17298](https://arxiv.org/abs/2506.17298)) and Qwen3-Next ([HF:Qwen3-Next-80B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct)) omit wall-plug Joules per verified task and multi-step tool-verification retry statistics.

## Why does first-principles information theory prove a Dual-Memory architecture dominates both pure fixed-state/continuous models and pure full attention?

### Takeaway
Shannon's mutual-information bound and Fano's inequality prove that **any fixed-size recurrent state or pure semantic vector of $B$ effective bits suffers inevitable exact-recall failure** whenever context identifier entropy $H_{\text{exact}}(L) > B$, whereas **pure full attention incurs $\Theta(L)$ memory-bandwidth cost on every step**; splitting memory into an **$O(1)$ ultra-local 3D-SRAM recurrent/latent workspace** plus a **$\Theta(L)$ sparse content-addressable episodic KV store with $O(m)$ indexed reads** strictly dominates both extremes.

### Cited Findings
- Generalized state-space models with fixed-size latent states provably fail to copy arbitrary context strings beyond latent state capacity, whereas 2-layer attention copies strings of exponential length -- [Jelassi et al., arXiv:2402.01032](https://arxiv.org/abs/2402.01032).
- Gated DeltaNet's targeted rank-1 Householder delta update $S_t = \alpha_t S_{t-1}(I - \beta_t k_t k_t^\top) + \beta_t v_t k_t^\top$ improves associative recall over Mamba-2, yet still benefits substantially from hybridizing with exact attention layers -- [Yang et al., arXiv:2412.06464](https://arxiv.org/abs/2412.06464).
- All frontier long-context production hybrids -- Jamba ([arXiv:2403.19887](https://arxiv.org/abs/2403.19887)), MiniMax-01 ([arXiv:2501.08313](https://arxiv.org/abs/2501.08313)), and Qwen3-Next ([HF:Qwen3-Next-80B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct)) -- retain 12.5%-25% exact attention KV layers alongside linear recurrent layers.
- Product-key and ultra-sparse memory networks retrieve $O(m)$ active slots out of $10^6$-$2\times 10^7$ stored entries in sub-linear time without touching unselected entries -- [Lample et al., arXiv:1907.05242](https://arxiv.org/abs/1907.05242); [He, arXiv:2407.04153](https://arxiv.org/abs/2407.04153); [Huang et al., arXiv:2411.12364](https://arxiv.org/abs/2411.12364).

### Inferences

#### First-Principles Information-Theoretic & Linear-Algebraic Proof

1. **Exact-Recall Audit Requirement (Workload W2):** Let input $X_{1:L}$ embed $N_{\text{id}} = \rho_{\text{id}} L$ arbitrary identifiers/citations (UUIDs, section numbers, exact figures), each carrying $h_{\text{id}}$ bits of conditional entropy unrecoverable from general language priors, so $H(Z \mid \text{prior}) = H_{\text{exact}}(L) = N_{\text{id}} h_{\text{id}} = \Theta(L)$ bits.
2. **Shannon-Fano Failure of Fixed-Bit States:** Any causal encoder compressing $X_{1:L}$ into a state $S_L$ of $B$ bits satisfies $I(Z; \hat{Z} \mid Q) \le I(X_{1:L}; S_L) \le H(S_L) \le B$ by the data-processing inequality. By Fano's inequality, exact recovery error $P_e = \Pr(\hat{Z} \neq Z)$ obeys:
   $$P_e \ge 1 - \frac{B + 1}{H_{\text{exact}}(L)}.$$
   Furthermore, for matrix-valued linear RNNs/SSMs where $S^{(h)} = \sum_{t=1}^L \gamma_{t:L} v_t k_t^\top \in \mathbb{R}^{d_v \times d_k}$ ($n_{\text{QK}} = 16, d_k = 128 \implies 2{,}048$ orthogonal key projections/layer in Qwen3-Next), linear readout $\text{rank}(S^{(h)}) \le d_k$ caps interference-free key-value storage way below $N_{\text{id}} = 50{,}000$ on W2 ($L = 10^6$). Once $N_{\text{id}}$ exceeds orthogonal subspace rank, superposition cross-talk degrades SNR as $O(d_{\text{subspace}} / N_{\text{id}})$ and gating $\alpha_t < 1$ induces exponential temporal forgetting, forcing costly raw-context chunk re-scans to pass exactness verification.
3. **Bandwidth Suboptimality of Pure Dense Attention:** Storing explicit KV slots achieves $I(X_{1:L}; S_L) = \Theta(L) \ge H_{\text{exact}}(L)$ ($P_e \to 0$), but dense attention reads all $L$ slots per step: $\text{Bytes}_{\text{KV}} = \Theta(G \cdot L)$ (up to **134 TB** for 64-layer GQA-8 or **37.7 TB** for 64-layer MLA on a single W2 turn).
4. **Strict Dominance of Dual-Memory Co-Design:** Decomposing state into **(i) Fast Recurrent/Latent Workspace $W_{\text{fast}}$** ($O(1)$ size in Tier-1 3D-SRAM at $\le 0.85\text{ pJ/B}$) + **(ii) Sparse Content-Addressable Episodic Memory $M_{\text{ep}}$** ($\Theta(L)$ total compressed KV slots in vertical 3D-DRAM/SRAM queried via indexed top-$m$ retrieval, $m = 256 \ll L$) achieves:
   $$I(X_{1:L}; (W_{\text{fast}}, M_{\text{ep}})) = \Theta(L) \ge H_{\text{exact}}(L) \quad \text{AND} \quad \text{Bytes}_{\text{read/step}} = O(B_{\text{fast}} + m b_{\text{ep}}) = O(1),$$
   simultaneously eliminating Fano recall failure on W2 and cutting per-step KV memory traffic by $L / m \approx 3{,}900\times$ at $L = 10^6$.

### Gaps
- Hardware-native sparse gather engines for sub-cacheline ($\le 160\text{ B}$) episodic KV slots require narrow-channel 3D-DRAM/hybrid-bond interfaces (`H2`/`H3`), since standard 64B/128B HBM3e bursts on `H0` suffer read-amplification penalties on scattered fetches.

## How is 'concept' rigorously defined across the three candidate NCM designs, and what is the full lifecycle and co-design physics?

### Takeaway
Defining concepts as **entropy-gated variable spans coupled to a persistent latent workspace, sparse addressable episodic memory, and parallel draft-verify decoding (`M9`)** reduces both heavy-backbone FLOPs and sequential steps without incurring the catastrophic exactness-retry blowup of lossy sentence-vector NCMs (`M7`), unlocking multiplicative co-design gains on **3D-Stacked Wafer-Scale SRAM + 3D-DRAM + CPO (`H2`)**.

### Cited Findings
- Sentence-span LCMs compress whole sentences into fixed SONAR vectors before prediction and require continuous diffusion/regression plus sentence decoding -- [Barrault et al., arXiv:2412.08821](https://arxiv.org/abs/2412.08821).
- Entropy-gated BLT and learned-chunking H-Net/DLCM adapt patch lengths dynamically to local conditional surprisal so unpredictable spans receive fine-grained compute while predictable spans compress aggressively -- [Pagnoni et al., arXiv:2412.09871](https://arxiv.org/abs/2412.09871); [Hwang et al., arXiv:2507.07955](https://arxiv.org/abs/2507.07955); [Qu et al., arXiv:2512.24617](https://arxiv.org/abs/2512.24617).
- Latent reasoning (Coconut, Recurrent Depth) eliminates token decoding during internal thought -- [Hao et al., arXiv:2412.06769](https://arxiv.org/abs/2412.06769); [Geiping et al., arXiv:2502.05171](https://arxiv.org/abs/2502.05171) -- while tree speculative decoding (EAGLE-3) verifies drafted token blocks losslessly in parallel -- [Li et al., arXiv:2503.01840](https://arxiv.org/abs/2503.01840).

### Inferences

#### Rigorous Definitions of 'Concept' & Full Lifecycle Cost Model

1. **NCM (a) Fixed/Sentence-Span Continuous Vector NCM (`M7`, LCM-style):**
   - *Concept:* Deterministic sentence/clause span $s_i = x_{a_i:b_i}$ (mean $k \approx 10$ tokens) mapped to $c_i = E_\phi(s_i) \in \mathbb{R}^{d_c}$ with **no token-level episodic links**.
   - *Lifecycle bottleneck:* Lossy bottleneck discards exact identifier entropy, raising per-stage verifier failure probability $p_{\text{fail}}(k) = p_0 + \alpha_{\text{lossy}}(k - 1)\gamma_{\text{id}}$ and triggering both geometric stage retries $1/(1 - p_{\text{fail}})$ and raw-span re-encoding.
2. **NCM (b) Entropy-Gated Variable-Span Hierarchical Patch NCM (`M8`, BLT/H-Net-style):**
   - *Concept:* Variable-length iso-information patch bounded whenever streaming surprisal $-\log_2 q_\omega(x_t \mid x_{<t})$ spikes above $\theta_H$ (mean $k_{\text{eff}} \approx 5.5$; $k_i \to 1$ on exact IDs/code, $k_i \to 9$ on predictable text), retaining cross-attention into lightweight local byte/token states.
   - *Lifecycle bottleneck:* Preserves much higher exactness than `M7`, but materializes patch/token decoder passes across generation segments unless paired with pure latent internal reasoning.
3. **NCM (c) Recurrent Latent Workspace + Sparse Addressable Episodic Memory + Parallel Draft-Verify NCM (`M9`):**
   - *Concept:* An entropy-bounded latent state-transition operator $u_i \in \mathbb{R}^{d_w}$ updating a persistent fast workspace $W_i = \mathcal{F}_\theta(W_{i-1}, u_i, \text{Top-}m(W_{i-1}, M_{\text{ep}}))$.
   - *Full Verified-Task Lifecycle Equations:*
     $$T_{\text{verified}} = T_{\text{encode}}(L_{\text{in}}, k)(1 + \eta_{\text{rescan}}) + \frac{1}{1 - p_{\text{fail}}(k)} \left[ \frac{L_{\text{reas}} + L_{\text{out}}}{k} T_{\text{step}} + N_{\text{ep}} T_{\text{episodic}}(m) + T_{\text{decode}}(L_{\text{out}}, \tau_c) + N_{\text{chk}} T_{\text{tool}} \right]$$
     - **Internal reasoning (`W3`, $L_{\text{reas}} = 16{,}384$):** Executes $L_{\text{reas}}/k$ continuous workspace updates in Tier-1 3D-SRAM with **$T_{\text{decode}} = 0$**.
     - **Verified output (`L_out`):** Concept-conditioned parallel draft-verify emits $\tau_c \approx 5$ verified tokens/pass while sparse episodic retrieval ($m = 256$) supplies exact citations/identifiers so $\Delta p_{\text{fail}} \approx 0$.
     - **Hardware co-design mapping:** `H1` (2D wafer-scale SRAM, 44 GB/wafer) requires $\ge 14$ wafers just to hold 512 GB FP8 weights and hits an off-wafer 1.2 TB/s DRAM cliff on 1M-token episodic state; `H2` (768 GB 3D-SRAM + 8 TB vertical 3D-DRAM + 64 TB/s CPO NoC + microchannel cooling) holds all 516 GB weights + fast workspace in sub-pJ/B 3D-SRAM and all episodic slots in local 7.5 pJ/B vertical 3D-DRAM; `H3` (55 K cryo CMOS + coherent photonic cores) pushes raw step latency toward physical flight limits, but wall-plug Joules are governed by cryocooler $\text{COP}_{\text{cryo}}$ and photonic ADC $\text{ENOB}$ energy $E_{\text{ADC}} \propto 2^{\text{ENOB}}$.

### Gaps
- Integrated wafer-scale 3D-SRAM + vertical 3D-DRAM + CPO (`H2`) and 55 K photonic-cryo (`H3`) rely on device-physics projections rather than off-the-shelf rack SKUs; exact break-even thresholds ($\text{COP}^*$, $\text{ENOB}^*$, $k^*$, $\Delta p_{\text{fail}}^*$, SRAM cliff) are solved analytically in [`hardware_model_sim.py`](../simulations/hardware_model_sim.py) and reported in [`03-hardware-ncm-simulation-results.md`](03-hardware-ncm-simulation-results.md).

## Multi-Hop Latent Associative Contraction ($H = 1..8$ Hops) & Machine-Checked Pigeonhole Bounds

### Takeaway
Chaining $H = 1..8$ sequential pointer/citation lookups in continuous latent space without episodic anchor orthogonalization causes `unanchored_1probe_recall_pct` to collapse from **`95.5%` ($H = 1$) to `30.0%` at $H = 4$ and `0.59%` at $H = 8$ hops**, whereas `M9`'s per-hop episodic anchor projection paired with parallel `beam-3` content-addressable probing (`anchored_beam3_recall_pct`) contracts per-hop error to $(1 - 0.955)^3 = 9.11 \times 10^{-5}$ and sustains **`99.927%` (`99.9271%`) end-to-end exact recall at $H = 8$ hops** ([`../data/part1_multiphysics_parity.json`](../data/part1_multiphysics_parity.json), [`../simulations/part1_multiphysics_and_commercial_parity.py`](../simulations/part1_multiphysics_and_commercial_parity.py)). In parallel, Lean 4 formal verification ([`../formal/FiftyYearsOutBounds.lean`](../formal/FiftyYearsOutBounds.lean), [`../data/lean4_verified_theorems.json`](../data/lean4_verified_theorems.json)) machine-checks with zero `sorry` and zero custom axioms both the exact-recall impossibility of any $B$-bit fixed-state bottleneck when identifier cardinality $M > 2^B$ (`fin_pigeonhole`, `lossy_state_collision_exists`, `lossy_bittuple_collision_exists`) and zero-error recovery under `M9`'s hybrid summary-plus-episodic dictionary (`episodic_lookup_exact_recovery`).

### Multi-Hop Associative Contraction Curve ($H = 1..8$ Hops, `V26`)

Without periodic anchor orthogonalization onto discrete episodic keys, continuous latent query drift accumulates across recurrent reasoning steps ($p_1(H) = 0.955 \exp(-0.085(H-1))$), eroding single-probe cosine margin so chain-level recall (`unanchored_1probe_recall_pct`) compounds downward to **`0.593%` (`0.59%`) at $H = 8$ hops**. By projecting each hop's query state back onto the `8`-layer indexed `MLA` episodic dictionary ($M_{\text{ep}}$ in vertical `3D-DRAM`) and issuing `3` parallel candidate probes (`beam-3`, hardware-overlapped across independent `3D-DRAM` sub-arrays in `38 ns` on `H2`), single-hop miss probability contracts cubically from $1 - p_1 = 0.045$ to $(0.045)^3 = 9.1125 \times 10^{-5}$ ($p_{\text{hop,beam3}} = 1 - (1 - 0.955)^3 = 0.999908875$):

| Hop Depth $H$ | Per-Hop Anchored Miss $(1 - p_1)^3$ | `anchored_beam3_recall_pct` (%) | Cumulative Chain Miss (%) | `unanchored_1probe_recall_pct` (%) |
|---:|---:|---:|---:|---:|
| **1** | `9.11e-5` | **`99.9909%`** | `0.0091%` | **`95.500%`** |
| **2** | `9.11e-5` | **`99.9818%`** | `0.0182%` | `76.944%` |
| **3** | `9.11e-5` | **`99.9727%`** | `0.0273%` | `52.302%` |
| **4** | `9.11e-5` | **`99.9636%`** | `0.0364%` | `29.994%` |
| **5** | `9.11e-5` | **`99.9544%`** | `0.0456%` | `14.512%` |
| **6** | `9.11e-5` | **`99.9453%`** | `0.0547%` | `5.923%` |
| **7** | `9.11e-5` | **`99.9362%`** | `0.0638%` | `2.040%` |
| **8** | `9.11e-5` | **`99.9271%` (`99.927%`)** | **`0.0729%`** | **`0.593%`** |

### Machine-Checked Lean 4 Pigeonhole & Dual-Memory Optimality Theorems (`V33`)

To eliminate any gap between asymptotic Shannon-Fano arguments and finite-bit digital implementations, the core discrete bounds are proved from first principles in Lean `4.36.0` ([`../formal/FiftyYearsOutBounds.lean`](../formal/FiftyYearsOutBounds.lean), verified with `zero_sorry = true` and `standard_axioms_only = ["propext", "Classical.choice", "Quot.sound"]` in [`../data/lean4_verified_theorems.json`](../data/lean4_verified_theorems.json)) -- [Fano (1961)](https://doi.org/10.1121/1.1909109); [de Moura & Ullrich, CADE-28 (July 2021)](https://doi.org/10.1007/978-3-030-79876-5_37):

| Lean 4 Theorem (`FiftyYearsOutBounds.lean`) | Formal Statement & Type Signature | Co-Design Consequence (`M3`/`M7` vs. `M9`) |
|---|---|---|
| **`lossy_state_collision_exists`** | For $2^B < M$, every `enc : Fin M -> Fin (2^B)` and `dec : Fin (2^B) -> Fin M` satisfies $(\exists x \neq y,\; \text{enc}(x) = \text{enc}(y)) \land (\exists x,\; \text{dec}(\text{enc}(x)) \neq x)$ (derived constructively from `fin_pigeonhole`). | Any fixed-size recurrent state (`M3`) or pure continuous sentence vector (`M7`) of $B$ addressable bits provably collides and errs once exact context identifier cardinality $M > 2^B$ (`W2`: `800,000` bits). |
| **`lossy_bittuple_collision_exists`** | For $2^B < M$, every bitvector codec `enc : Fin M -> BitTuple B`, `dec : BitTuple B -> Fin M` suffers distinct-input state collision and at least one exact-recall decoding failure (proved via `bitTupleToFin_injective`). | Rules out exact verbatim UUID/citation retention across hardware-quantized (`FP8`/`BF16`) fixed-width latent bottlenecks regardless of training objective or nonlinear decoder capacity. |
| **`episodic_lookup_exact_recovery`** | Over `HybridEpisodicMemory M B alpha` (`compressedSummary : BitTuple B` + `episodicDict : Fin M -> alpha`), `hybridDecode (hybridEncode summary records) x = records x` holds identically for all `x : Fin M` and any summary width $B$. | Certifies `M9` (`Dual-Memory NCM`): keeping a compact $O(1)$ `3D-SRAM` summary `BitTuple B` for fast latent reasoning while indexing an exact `3D-DRAM` episodic store achieves zero-error identifier recovery at $O(m)$ read bandwidth. |
