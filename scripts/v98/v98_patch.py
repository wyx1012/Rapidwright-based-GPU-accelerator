"""v98 on the v96 stack:
- C++ (fides_cpu.cpp): post-goal bounded early-stop for multi-goal LUT pin-swap searches,
  stall-aware tail solver & neighbor rip-up, 500K cap on innocent neighbors, relaxed MICRO_STUCK.
- Java (RWRoute.java): fully parallel shard-bucketed LUT pin-swap collection & execution.
"""
import sys
from pathlib import Path

_V96_DIR = str(Path(__file__).resolve().parent.parent / "v96")
if _V96_DIR not in sys.path:
    sys.path.insert(0, _V96_DIR)

import v96_patch as v96  # noqa: E402

once = v96.once


def cuda(src):
    return v96.cuda(src)


def node(src):
    return v96.node(src)


def broker(src):
    return v96.broker(src)


def diversion(src):
    return v96.diversion(src)


def f2prewarm(src):
    return v96.f2prewarm(src)


def handoff(src):
    return v96.handoff(src)


def worker(src):
    return v96.worker(src)


def partial_router(src):
    return v96.partial_router(src)


def corridor(src):
    return v96.corridor(src)


def rrg_loader(src):
    return v96.rrg_loader(src)


def idmap(src):
    return v96.idmap(src)


def gate(src):
    return v96.gate(src)


PARALLEL_COLLECT_AND_SWAP_METHOD = """    /**
     * Collects LUT pin swaps across indirectConnections in parallel chunks bucketed by SiteInst,
     * then applies LUTTools.swapMultipleLutPins per SiteInst-disjoint shard in parallel.
     * Every SiteInst (and its 5LUT/6LUT pair) is mutated by exactly one thread.
     * Shard count is controlled by FIDES_V98_SWAP_SHARDS (fallback FIDES_V97_SWAP_SHARDS; 1 = serial).
     */
    @SuppressWarnings("unchecked")
    private static void collectAndSwapLutPinsSharded(List<Connection> indirectConnections) {
        long t0 = System.nanoTime();
        String envShards = System.getenv("FIDES_V98_SWAP_SHARDS");
        if (envShards == null || envShards.isEmpty()) {
            envShards = System.getenv().getOrDefault("FIDES_V97_SWAP_SHARDS",
                    String.valueOf(Runtime.getRuntime().availableProcessors()));
        }
        int shards = Math.max(1, Math.min(64, Integer.parseInt(envShards)));
        int totalConns = indirectConnections.size();
        if (shards == 1 || totalConns < 8192) {
            Map<SitePinInst, String> pinSwaps = new HashMap<>();
            for (Connection connection : indirectConnections) {
                SitePinInst oldSinkSpi = connection.getSink();
                if (!oldSinkSpi.isLUTInputPin() || !oldSinkSpi.isRouted()) {
                    continue;
                }
                List<RouteNode> rnodes = connection.getRnodes();
                RouteNode newSinkRnode = rnodes.get(0);
                if (newSinkRnode == connection.getSinkRnode()) {
                    continue;
                }
                connection.setSinkRnode(newSinkRnode);
                SitePin newSitePin = newSinkRnode.getSitePin();
                String existing = pinSwaps.put(oldSinkSpi, newSitePin.getPinName());
                assert (existing == null);
            }
            long tCollect = System.nanoTime();
            int n = LUTTools.swapMultipleLutPins(pinSwaps);
            long tEnd = System.nanoTime();
            System.out.printf("F4_V98_LUT_SWAP shards=1 entries=%d applied=%d collect_s=%.2f swap_s=%.2f total_s=%.2f%n",
                    pinSwaps.size(), n, (tCollect - t0) / 1e9, (tEnd - tCollect) / 1e9, (tEnd - t0) / 1e9);
            return;
        }

        final int chunks = shards;
        final List<SitePinInst>[][] chunkKeys = new List[chunks][shards];
        final List<String>[][] chunkVals = new List[chunks][shards];
        final int step = (totalConns + chunks - 1) / chunks;
        List<java.util.concurrent.CompletableFuture<Void>> collectJobs = new ArrayList<>(chunks);
        for (int c = 0; c < chunks; ++c) {
            final int fc = c;
            final int lo = fc * step;
            final int hi = Math.min(totalConns, lo + step);
            if (lo >= hi) continue;
            collectJobs.add(java.util.concurrent.CompletableFuture.runAsync(() -> {
                int est = Math.max(16, ((hi - lo) / shards) + 16);
                List<SitePinInst>[] localK = new List[shards];
                List<String>[] localV = new List[shards];
                for (int s = 0; s < shards; ++s) {
                    localK[s] = new ArrayList<>(est);
                    localV[s] = new ArrayList<>(est);
                }
                for (int i = lo; i < hi; ++i) {
                    Connection connection = indirectConnections.get(i);
                    SitePinInst oldSinkSpi = connection.getSink();
                    if (!oldSinkSpi.isLUTInputPin() || !oldSinkSpi.isRouted()) {
                        continue;
                    }
                    List<RouteNode> rnodes = connection.getRnodes();
                    RouteNode newSinkRnode = rnodes.get(0);
                    if (newSinkRnode == connection.getSinkRnode()) {
                        continue;
                    }
                    connection.setSinkRnode(newSinkRnode);
                    SitePin newSitePin = newSinkRnode.getSitePin();
                    com.xilinx.rapidwright.design.SiteInst si = oldSinkSpi.getSiteInst();
                    int s = (System.identityHashCode(si != null ? si : oldSinkSpi) & 0x7fffffff) % shards;
                    localK[s].add(oldSinkSpi);
                    localV[s].add(newSitePin.getPinName());
                }
                chunkKeys[fc] = localK;
                chunkVals[fc] = localV;
            }));
        }
        for (java.util.concurrent.CompletableFuture<Void> job : collectJobs) {
            job.join();
        }
        long tCollect = System.nanoTime();

        java.util.concurrent.atomic.AtomicInteger totalEntries = new java.util.concurrent.atomic.AtomicInteger();
        java.util.concurrent.atomic.AtomicInteger applied = new java.util.concurrent.atomic.AtomicInteger();
        List<java.util.concurrent.CompletableFuture<Void>> swapJobs = new ArrayList<>(shards);
        for (int s = 0; s < shards; ++s) {
            final int fs = s;
            swapJobs.add(java.util.concurrent.CompletableFuture.runAsync(() -> {
                int count = 0;
                for (int c = 0; c < chunks; ++c) {
                    if (chunkKeys[c] != null && chunkKeys[c][fs] != null) {
                        count += chunkKeys[c][fs].size();
                    }
                }
                if (count == 0) return;
                Map<SitePinInst, String> part = new HashMap<>((int) (count / 0.75f) + 16);
                for (int c = 0; c < chunks; ++c) {
                    if (chunkKeys[c] == null || chunkKeys[c][fs] == null) continue;
                    List<SitePinInst> ks = chunkKeys[c][fs];
                    List<String> vs = chunkVals[c][fs];
                    for (int j = 0, n = ks.size(); j < n; ++j) {
                        String existing = part.put(ks.get(j), vs.get(j));
                        assert (existing == null);
                    }
                    chunkKeys[c][fs] = null;
                    chunkVals[c][fs] = null;
                }
                totalEntries.addAndGet(part.size());
                applied.addAndGet(LUTTools.swapMultipleLutPins(part));
            }));
        }
        for (java.util.concurrent.CompletableFuture<Void> job : swapJobs) {
            job.join();
        }
        long tEnd = System.nanoTime();
        System.out.printf("F4_V98_LUT_SWAP shards=%d entries=%d applied=%d collect_s=%.2f swap_s=%.2f total_s=%.2f%n",
                shards, totalEntries.get(), applied.get(),
                (tCollect - t0) / 1e9, (tEnd - tCollect) / 1e9, (tEnd - t0) / 1e9);
    }

"""

OLD_PIN_SWAP_BLOCK = """            Map<SitePinInst, String> pinSwaps = new HashMap<>();
            for (Connection connection: indirectConnections) {
                SitePinInst oldSinkSpi = connection.getSink();
                if (!oldSinkSpi.isLUTInputPin() || !oldSinkSpi.isRouted()) {
                    continue;
                }

                List<RouteNode> rnodes = connection.getRnodes();
                RouteNode newSinkRnode = rnodes.get(0);
                if (newSinkRnode == connection.getSinkRnode()) {
                    continue;
                }
                connection.setSinkRnode(newSinkRnode);

                SitePin newSitePin = newSinkRnode.getSitePin();
                String existing = pinSwaps.put(oldSinkSpi, newSitePin.getPinName());
                assert(existing == null);
            }
            LUTTools.swapMultipleLutPins(pinSwaps);"""


def router(src):
    src = v96.router(src)
    src = once(src, OLD_PIN_SWAP_BLOCK, "            collectAndSwapLutPinsSharded(indirectConnections);")
    src = once(
        src,
        """    /**
     * Assigns a list of nodes to each connection and fix net routes if there are cycles and / or multi-driver nodes.
     */
    protected void postRouteProcess() {""",
        PARALLEL_COLLECT_AND_SWAP_METHOD + """    /**
     * Assigns a list of nodes to each connection and fix net routes if there are cycles and / or multi-driver nodes.
     */
    protected void postRouteProcess() {""",
    )
    return src
