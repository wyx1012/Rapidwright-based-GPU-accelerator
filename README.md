# Rapidwright-based-GPU-accelerator

Multi-GPU (`Tesla V100-PCIE-32GB`) + 36-core NUMA C++/CUDA/Java hybrid detailed router accelerator built on RapidWright for runtime-first large-scale FPGA routing across all 13 competition benchmarks (`xcvu13p-fhgb2104-2-e`; largest design `THEIA_50per`: `4,909,155` indirect connections, `43,564` direct connections, `92,497,168` RRG nodes, `391,524,527` edges).

## Latest Milestone (`v98r4` — All 13/13 Double-Verified PASS on `2 × V100`)

Building on the `v94` core, `v95-t6` Round-1 spatial partitioning, and `v96` GPU/CPU multi-target LUT pin swapping, **`v98r4`** (`theia50per-ppt-hybrid-v98`, with automatic per-case pin-swap dispatch in `run_all13.py`: `true` on the 9 non-`k_*` designs, `false` on the 4 `k_*` designs) resolves the multi-goal convergence tail (`THEIA_50per` `R45+` tail `306.4 s → 2.92 s`) and parallelizes post-route LUT pin swapping (`18.62 s → 4.27 s`).

Isolated on **`2 × Tesla V100-PCIE-32GB` (`--gpus 2,3`)** and a **36-physical/36-logical-core** node (`gpu02`, half the CPU thread count of the 72-thread official evaluation server and 67% of the 54-thread PPT reference), `v98r4` breaks both runtime and wirelength records simultaneously:

- **Full 13-Case Total `E2E`**: **`1,712.11 s`** (`28.54 min`, `1,210.59 s` `Route design`), achieving **`31.73×` E2E speedup** over the official Java baseline (`54,320.62 s`), **`5.94×`** over commercial Vivado 2024.1 T8 (`10,171.11 s`), beating the same-thread `36`-core PPT reference (`1,769.47 s` by `-57.36 s`), and beating non-pin-swap `v94` (`1,814.86 s`) by **`-102.75 s`** while reducing 13-case total wirelength by **`-26.26%`** (`46,586,873 → 34,353,823`) and total PIPs by **`-15.30%`** (`85,105,153 → 72,085,845`).
- **`9` Pin-Swapped (`non-k_*`) Cases**: **`1,383.57 s` E2E** (down **`-526.39 s` / `-27.56%`** from `v96`'s `1,909.96 s`, and **`-88.79 s`** faster than non-swap `v94`'s `1,472.36 s`) with **`-30.98%` wirelength** (`27,372,076` vs `v94` `39,659,286`).
- **Largest Design (`THEIA_50per`)**: **`703.28 s` E2E** / `605.82 s` `Route design` in `47` rounds (`WL = 13,319,545`, **`-30.14%`** vs `v94`; `PIPs = 25,198,997`), outperforming `v96` (`1,066.03 s`), `v94` (`723.85 s`), `4×V100 v76` (`719.80 s`), and the `54`-thread PPT reference (`807.24 s`, **`-103.96 s`**), achieving **`49.71×`** E2E speedup over the official Java baseline (`34,957.27 s`) and **`5.20×`** over Vivado T8 (`3,655.76 s`).
- **Strict Double-Blind Legality**: All `13 / 13` cases pass both in-process 64-shard verification and cold standalone JVM `F4BaselineDcpCheck` with `unroutedPins = 0`, `sharedPipNodes = 0`, and identical exact PIP counts.

- **Comprehensive `v98r4` Technical & Evaluation Report (PDF)**: [docs/v98_r4_report_v2.pdf](docs/v98_r4_report_v2.pdf)
- **`v98r4` Raw 13-Case Summary & Receipts**: [results/v98_all13/summary.jsonl](results/v98_all13/summary.jsonl)
- **Prior `v96` Pin-Swap 9-Case Analysis**: [docs/v96_pin_swap_report.md](docs/v96_pin_swap_report.md) & [results/v96_pin_swap_9/summary.jsonl](results/v96_pin_swap_9/summary.jsonl)
- **Prior `v94` / `v95-t6` Reports**: [docs/v94_ppt_report.md](docs/v94_ppt_report.md), [docs/v94_ppt_report.pdf](docs/v94_ppt_report.pdf), [docs/v95_spatial_benchmark.md](docs/v95_spatial_benchmark.md)

### Cross-Version Milestone Summary (`2 × V100` unless noted)

| Version / Baseline | LUT Pin Swap | Spatial Split | Hardware Setup | 13-Case `E2E` (`s`) | 13-Case `Route` (`s`) | 9 Non-`k_*` `E2E` (`s`) | `THEIA_50per` `E2E` (`s`) | 13-Case Total `WL` (9 Non-`k_*`) | Legality |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v98r4` (Latest)** | **Auto (`9` On / `4` Off)** | **R1 (`2×V100` guard)** | **`2×V100`, 36T** | **`1,712.11`** | **`1,210.59`** | **`1,383.57`** | **`703.28` (`47` rds)** | **`34.35M` (`27.37M`)** | **13/13 PASS** |
| `v96` | `9/9` non-`k_*` On | Inherited (`v95`) | `2×V100`, 36T | — | — | `1,909.96` | `1,066.03` (`94` rds) | `—` (`27.35M`) | 9/9 PASS |
| `v95-t6` | Off (`0/13`) | R1 (`reg0 \|\| reg1`) | `2×V100`, 36T | `1,951.57` | `1,461.68` | `1,618.63` | `836.64` (`63` rds) | `46.72M` (`39.74M`) | 13/13 PASS |
| `v94` | Off (`0/13`) | Off | `2×V100`, 36T | `1,814.86` | `1,298.34` | `1,472.36` | `723.85` (`56` rds) | `46.59M` (`39.66M`) | 13/13 PASS |
| `v76` | Off (`0/13`) | Off | `50per` `4×`, 12 `2×` | `2,092.91` | `1,353.98` | — | `719.80` (`58` rds) | — | 13/13 PASS |
| `v70` | Off (`0/13`) | Off | `4×V100`, 36T | `2,798.95` | `2,248.16` | — | `798.97` (`64` rds) | — | 13/13 PASS |
| **Vivado 2024.1 T8**\* | — | — | Evaluation Ref | `10,171.11` (`5.94×` slower) | — | — | `3,655.76` (`5.20×`) | — | Ref PASS |
| **Official Java E2E**\* | Auto (`9` On / `4` Off) | — | `72T` `4×Xeon 6140` | `54,320.62` (`31.73×` slower) | — | — | `34,957.27` (`49.71×`) | — | Ref PASS |

*\*Notes on Reference Baselines (per [docs/v98_r4_report_v2.pdf](docs/v98_r4_report_v2.pdf)): Official Java E2E (`54,320.62 s` total; `THEIA_50per = 34,957.27 s`) and Vivado 2024.1 T8 (`10,171.11 s` total) are full end-to-end times on the 72-thread evaluation machine (`4× Xeon Gold 6140`). Original PPT references on `4×V100` recorded `1,769.47 s` (`36T`) and `1,657.64 s` (`54T`, `THEIA_50per = 807.24 s`). Local Xeon Gold 5220 `CPU布线日志.txt` recorded `45,240.79 s` `Route design` (`THEIA_50per = 29,665.52 s` `Route`, ~`54,300 s` full E2E).*

### Full 13-Case `v98r4` Benchmark Results (`2 × V100`, Double-Verified PASS)

| Case | Pin Swap | `v98r4 E2E (s)` | `v98r4 Route (s)` | `v98r4` Rounds | `v94 E2E (s)` | Official Java `E2E (s)` | Vivado `T8 (s)` | `v98r4` vs Java / Vivado | `v98r4 WL` (vs `v94`) | `v98r4 PIPs` | Legality (In-Proc & Cold) |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | :---: |
| `RLE_BlobMerging` | On | **18.12** | 9.50 | 15 | 28.22 | 17.32 | 83.41 | `0.96×` / `4.60×` | 57,269 (`-18.46%`) | 110,587 | `0 / 0` PASS |
| `aquarius_b15_1` | On | **19.42** | 9.88 | 13 | 25.94 | 18.27 | 87.88 | `0.94×` / `4.53×` | 68,588 (`-35.09%`) | 163,581 | `0 / 0` PASS |
| `mcml_RLE` | On | **21.06** | 11.99 | 45 | 21.92 | 16.79 | 85.84 | `0.80×` / `4.08×` | 125,965 (`-10.32%`) | 125,231 | `0 / 0` PASS |
| `RS8FreqDecode` | On | **19.39** | 10.20 | 9 | 25.47 | 17.08 | 85.55 | `0.88×` / `4.41×` | 77,224 (`-25.22%`) | 137,663 | `0 / 0` PASS |
| `oc_des_des3perf` | On | **19.11** | 10.08 | 9 | 20.88 | 17.17 | 142.15 | `0.90×` / `7.44×` | 110,445 (`-26.41%`) | 138,799 | `0 / 0` PASS |
| `k_100_dsp` | Off | **60.58** | 26.28 | 10 | 56.32 | 245.69 | 257.27 | **`4.06×`** / `4.25×` | 1,427,244 (`+1.18%`) | 3,658,147 | `0 / 0` PASS |
| `k_300dsp_300ram` | Off | **78.94** | 25.77 | 7 | 62.40 | 210.51 | 256.40 | **`2.67×`** / `3.25×` | 1,004,159 (`+0.66%`) | 3,605,965 | `0 / 0` PASS |
| `k_140000fd_500000lut` | Off | **69.20** | 24.86 | 9 | 60.64 | 214.62 | 260.42 | **`3.10×`** / `3.76×` | 1,442,385 (`+0.98%`) | 3,694,376 | `0 / 0` PASS |
| `k_800_ram` | Off | **119.82** | 44.61 | 15 | 163.13 | 887.57 | 523.64 | **`7.41×`** / `4.37×` | 3,107,959 (`+0.55%`) | 10,505,547 | `0 / 0` PASS |
| `THEIA_jpeg` | On | **127.64** | 74.28 | 41 | 135.68 | 1,903.97 | 535.23 | **`14.92×`** / `4.19×` | 2,275,566 (`-26.83%`) | 4,028,811 | `0 / 0` PASS |
| `THEIA` | On | **155.99** | 123.72 | 50 | 142.46 | 4,320.22 | 800.31 | **`27.70×`** / `5.13×` | 3,615,623 (`-29.63%`) | 6,096,988 | `0 / 0` PASS |
| `THEIA_20per` | On | **299.55** | 233.60 | 56 | 347.95 | 11,494.14 | 3,397.25 | **`38.37×`** / `11.34×` | 7,721,851 (`-34.42%`) | 14,621,153 | `0 / 0` PASS |
| `THEIA_50per` | On | **703.28** | 605.82 | 47 | 723.85 | 34,957.27 | 3,655.76 | **`49.71×`** / `5.20×` | 13,319,545 (`-30.14%`) | 25,198,997 | `0 / 0` PASS |
| **13-Case Total** | **9 On / 4 Off** | **`1,712.11`** | **`1,210.59`** | — | `1,814.86` | `54,320.62` | `10,171.11` | **`31.73×` / `5.94×`** | **`34,353,823` (`-26.26%`)** | **`72,085,845`** | **13 / 13 PASS** |

## Version Evolution & Key Engineering Highlights (`v22 -> v94 -> v95-t6 -> v96 -> v98r4`)

1. **In-Process Dual-Engine C++/CUDA Core (`v22 -> v94`)**:
   - Zero-IPC JNI bridge + multi-GPU `Tier-A` warp wavefront (`2,048` warps on `2×V100`, `4,096` on `4×V100`) and `Tier-B1` CTA wavefront (`160` CTAs / `40,960` threads on `2×V100`, `8M`-slot closed hash table) with LPT net-sharded dispatch and 36-core lock-free CPU `DynamicExecutor`.
   - **`v94` `hasPrePicked` Wave-Cap Fix & `2.8M` Pass 3 Overlap**: Enforces mid-wave `R3/R4` spill limits, drains tiny Pass 3 tails, and overlaps heavy Pass 3 nets (`> 2.8M` pops) on 36 CPU cores concurrently with GPU `Tier-B1`.
   - **SoA & Fast Cache Loading (`v67 -> v94`)**: `16B NodeGeomHot` + `8B NodeGeomCold`, `PF_UTURN_DELAY` bit-packing, thread-local `S.slotForRead(child)` pre-skip, division elimination, `FidesRrgLoader.loadHeaderAndPcc` (skipping `740 MiB` of `tileId + intentCode` when `rrg.idmap.bin` is cached), and block-hinted `tileAddress(id)` (`HINT_SHIFT = 11`).
   - **Fixed-Stage Pipelining**: Overlaps static RRG pre-allocation (`nativePreinitStatic`), `rrg.idmap.bin` preload, and Java static init inside `Design.readCheckpoint`; runs `writeCheckpoint`, 64-shard `F4BaselineDcpCheck`, and deferred `STATS_WL` concurrently at writeback.
2. **R1 Isolated Spatial Partitioning (`v95-t6` + `v98r4` Guard)**:
   - Splits Round-1 `Pass 1` connections (`>= 32k`) into mutually isolated `reg0` and `reg1` spatial halves executed concurrently on separate CUDA streams, `WaveThreadPool` workers, and 512-slot per-region mega-caches before syncing dirty occupancies and routing cross-cut `bound` nets (automatic `F4_V95_SPLIT_SKIP` fallback on 4-SLR `THEIA_50per`, plus `G.gpuCount == 2` guard in `v98r4`).
3. **Multi-Target GPU/CPU LUT Pin Swapping (`v96` + `run_all13.py` Auto-Split)**:
   - Implements [docs/pin_swap_gpu_plan.md](docs/pin_swap_gpu_plan.md) across GPU and CPU: goal-set A\* over `sink` + up to `5` equivalent `LOCAL_*` `altSinks` per connection (`~85.0%` of connections on non-`k_*` designs), `SINK_CLAIM_BIT` same-wave exclusivity on GPU, two-phase `categorizeNets()` preservation race fix, and automatic per-case toggling in [scripts/all13/run_all13.py](scripts/all13/run_all13.py) (`9` non-`k_*` On, `4` `k_*` Off).
4. **Adaptive Post-Goal Early-Stop & Parallel LUT Swap (`v98r4`)**:
   - **Exact Multi-Goal & Staged `postGoalBudget` (`src/cpp/fides_cpu.cpp`)**: Tracks discovered targets via `allGoalsMask`/`seenGoalsMask`/`goalBitOf` to terminate immediately once all reachable goals are seen, and enforces a staged post-first-goal exploration budget (`FIDES_V98_POST_GOAL_POPS`, default `2.0M`: off in `R1–18`, `2.0M`/`3.5M` mid-game, `1.5M/3.0M/4.5M` in tail solver with `microStuckRounds >= 10` fallback), eliminating pathological `14.5M`-pop whole-chip scans when congested alternative pins are pushed to the back of the min-heap.
   - **Stall-Aware Tail Closure**: Early tail solver activation (`routeIter >= 35 && over <= 8 && active <= 24 && tailStallRounds >= 2`), relaxed `microStuck` escalation (`2.5× / 4.0×`), `500K` pop cap on innocent neighbor rip-ups, and `snapDirtyList` synchronization for re-routed neighbors.
   - **36-Thread Sharded LUT Pin-Swap Post-Processing (`scripts/v98/v98_patch.py`)**: `collectAndSwapLutPinsSharded` collects pin swaps in parallel chunks and partitions them into `SiteInst`-disjoint buckets (preserving paired `5LUT/6LUT` ownership per thread) before running `LUTTools.swapMultipleLutPins` concurrently (`THEIA_50per` post-swap reduced `18.62 s → 4.27 s`).

## Repository Layout

- `src/cpp/` — Native C++ router & multi-GPU CUDA kernels (`fides_cpu.cpp`, `fides_gpu.cu`, `fides_gpu.h`, `hybrid.cu`, `feature_kernel.cu`).
- `src/java/` — Modified RapidWright Java classes (`RWRoute.java`, `PartialRouter.java`), JNI bindings (`FidesNativeCpu.java`), fast loader/idmap (`FidesRrgLoader.java`, `FidesRrgIdMap.java`), and parallel DCP verifier (`F4BaselineDcpCheck.java`).
- `scripts/v98/` (plus `v70/`, `v73/`, `v76/`, `v92/`, `v93/`, `v94/`, `v95/`, `v96/`) — Build, deployment, and patch scripts (`deploy_v98.py`, `prepare_v98.py`, `v98_patch.py`).
- `scripts/all13/` — Case-generic multi-design preparation & benchmark runner with per-case `--pin-swap` routing ([run_all13.py](scripts/all13/run_all13.py), [deploy_all13.py](scripts/all13/deploy_all13.py)).
- `scripts/runtime/` — Runtime GPU orchestration (`worker.py`, `worker_v94.py`) and brokers.
- `results/` — Verified all-13 & milestone receipts across `v98_all13/`, `v96_pin_swap_9/`, `v95_all13/`, `v94_all13/`, `v94/`, `v76*`, `v73*`, `v70*`.
- `docs/` — Final `v98r4` report ([v98_r4_report_v2.pdf](docs/v98_r4_report_v2.pdf)), `v96` pin-swap report ([v96_pin_swap_report.md](docs/v96_pin_swap_report.md)), `v95` spatial study ([v95_spatial_benchmark.md](docs/v95_spatial_benchmark.md)), `v94` PPT reports ([v94_ppt_report.md](docs/v94_ppt_report.md), [v94_ppt_report.pdf](docs/v94_ppt_report.pdf)), pin-swap GPU architecture spec ([pin_swap_gpu_plan.md](docs/pin_swap_gpu_plan.md)), and prior milestone benchmarks.
