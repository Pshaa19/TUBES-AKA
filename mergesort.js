/**
 * mergesort.js
 * Implementasi Algoritma Merge Sort Iteratif (Bottom-Up) dan Rekursif (Top-Down)
 * Kompleksitas Waktu Asimtotik: Θ(n log n) untuk Best, Average, dan Worst Case
 * Kompleksitas Ruang Tambahan: O(n)
 *
 * Tugas Besar Analisis Kompleksitas Algoritma (AKA)
 */
(function (root, factory) {
    if (typeof module === "object" && module.exports) {
        module.exports = factory();
    } else {
        root.MergeSortEngine = factory();
    }
})(typeof self !== "undefined" ? self : this, function () {
    "use strict";

    // =========================================================================
    // 1. FUNGSI MERGE MURNI (UNTUK PENGUKURAN RUNNING TIME AKURAT TANPA OVERHEAD)
    // =========================================================================

    /**
     * Menggabungkan dua subarray terurut arr[left..mid] dan arr[mid+1..right]
     * menggunakan satu buffer bantu aux[left..right] (Stable Merge).
     */
    function mergePure(arr, aux, left, mid, right, ascending) {
        for (let k = left; k <= right; k++) {
            aux[k] = arr[k];
        }

        let i = left;
        let j = mid + 1;
        let k = left;

        if (ascending) {
            while (i <= mid && j <= right) {
                // Gunakan <= untuk menjaga sifat STABLE sort
                if (aux[i].key <= aux[j].key) {
                    arr[k++] = aux[i++];
                } else {
                    arr[k++] = aux[j++];
                }
            }
        } else {
            while (i <= mid && j <= right) {
                // Gunakan >= untuk menjaga sifat STABLE sort pada urutan menurun
                if (aux[i].key >= aux[j].key) {
                    arr[k++] = aux[i++];
                } else {
                    arr[k++] = aux[j++];
                }
            }
        }

        while (i <= mid) {
            arr[k++] = aux[i++];
        }
        while (j <= right) {
            arr[k++] = aux[j++];
        }
    }

    /**
     * ALGORITMA 1: MERGE SORT ITERATIF (BOTTOM-UP) - Pure Execution
     * Mengurutkan elemen dari bawah ke atas dengan ukuran blok (width) = 1, 2, 4, 8, ... < n
     * Kompleksitas Waktu: Θ(n log n) | Kompleksitas Call Stack: O(1)
     */
    function mergeSortIterativePure(inputArr, ascending = false) {
        const n = inputArr.length;
        if (n <= 1) return inputArr;

        const aux = new Array(n);

        for (let width = 1; width < n; width *= 2) {
            for (let left = 0; left < n - width; left += 2 * width) {
                const mid = left + width - 1;
                const right = Math.min(left + 2 * width - 1, n - 1);
                mergePure(inputArr, aux, left, mid, right, ascending);
            }
        }

        return inputArr;
    }

    /**
     * ALGORITMA 2: MERGE SORT REKURSIF (TOP-DOWN) - Pure Execution
     * Membagi array secara rekursif menjadi dua bagian hingga ukuran 1, lalu digabung (Divide & Conquer)
     * Relasi Rekurensi: T(n) = 2T(n/2) + cn => Θ(n log n) | Kompleksitas Call Stack: O(log n)
     */
    function mergeSortRecursivePure(inputArr, ascending = false) {
        const n = inputArr.length;
        if (n <= 1) return inputArr;

        const aux = new Array(n);

        function sortRecursive(left, right) {
            if (left >= right) return;
            const mid = left + ((right - left) >> 1);
            sortRecursive(left, mid);
            sortRecursive(mid + 1, right);
            mergePure(inputArr, aux, left, mid, right, ascending);
        }

        sortRecursive(0, n - 1);
        return inputArr;
    }

    // =========================================================================
    // 2. VERSI TERINSTRUMENTASI (MENGHITUNG COMPARISONS, MERGES, DEPTH/PASSES)
    // =========================================================================

    function mergeInstrumented(arr, aux, left, mid, right, ascending, stats) {
        stats.merges++;
        for (let k = left; k <= right; k++) {
            aux[k] = arr[k];
        }

        let i = left;
        let j = mid + 1;
        let k = left;

        if (ascending) {
            while (i <= mid && j <= right) {
                stats.comparisons++;
                if (aux[i].key <= aux[j].key) {
                    arr[k++] = aux[i++];
                } else {
                    arr[k++] = aux[j++];
                }
            }
        } else {
            while (i <= mid && j <= right) {
                stats.comparisons++;
                if (aux[i].key >= aux[j].key) {
                    arr[k++] = aux[i++];
                } else {
                    arr[k++] = aux[j++];
                }
            }
        }

        while (i <= mid) {
            arr[k++] = aux[i++];
        }
        while (j <= right) {
            arr[k++] = aux[j++];
        }
    }

    function analyzeIterative(items, ascending = false) {
        const arr = items.slice();
        const n = arr.length;
        const stats = { comparisons: 0, merges: 0, passes: 0 };
        if (n <= 1) return { sorted: arr, stats };

        const aux = new Array(n);
        for (let width = 1; width < n; width *= 2) {
            stats.passes++;
            for (let left = 0; left < n - width; left += 2 * width) {
                const mid = left + width - 1;
                const right = Math.min(left + 2 * width - 1, n - 1);
                mergeInstrumented(arr, aux, left, mid, right, ascending, stats);
            }
        }
        return { sorted: arr, stats };
    }

    function analyzeRecursive(items, ascending = false) {
        const arr = items.slice();
        const n = arr.length;
        const stats = { comparisons: 0, merges: 0, maxDepth: 0, recursiveCalls: 0 };
        if (n <= 1) return { sorted: arr, stats };

        const aux = new Array(n);

        function sort(left, right, depth) {
            stats.recursiveCalls++;
            if (depth > stats.maxDepth) stats.maxDepth = depth;
            if (left >= right) return;

            const mid = left + ((right - left) >> 1);
            sort(left, mid, depth + 1);
            sort(mid + 1, right, depth + 1);
            mergeInstrumented(arr, aux, left, mid, right, ascending, stats);
        }

        sort(0, n - 1, 1);
        return { sorted: arr, stats };
    }

    // =========================================================================
    // 3. GENERATOR SKENARIO INPUT (AVERAGE, BEST, REVERSE, WORST CASE)
    // =========================================================================

    /**
     * PRNG deterministik (Mulberry32) agar pengujian Iteratif & Rekursif selalu adil & konsisten
     */
    function createSeededRandom(seed = 20261217) {
        let a = seed >>> 0;
        return function () {
            let t = (a += 0x6d2b79f5);
            t = Math.imul(t ^ (t >>> 15), t | 1);
            t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
    }

    /**
     * Membangun permutasi Worst-Case Comparisons untuk Merge Sort:
     * Memisahkan indeks genap ke subarray kiri dan ganjil ke subarray kanan secara rekursif,
     * sehingga setiap proses merge harus membandingkan elemen secara berselang-seling hingga akhir.
     */
    function buildWorstCasePermutation(sortedArr) {
        function unmerge(slice) {
            const len = slice.length;
            if (len <= 2) return slice.slice();

            const midCount = Math.ceil(len / 2);
            const leftHalf = new Array(midCount);
            const rightHalf = new Array(len - midCount);

            let li = 0;
            let ri = 0;
            for (let idx = 0; idx < len; idx++) {
                if (idx % 2 === 0) {
                    leftHalf[li++] = slice[idx];
                } else {
                    rightHalf[ri++] = slice[idx];
                }
            }

            return unmerge(leftHalf).concat(unmerge(rightHalf));
        }

        return unmerge(sortedArr);
    }

    /**
     * Menyiapkan array input berukuran n sesuai skenario pengujian:
     * - "average" : Acak (Seeded Fisher-Yates Shuffle)
     * - "best"    : Sudah terurut sesuai arah target (Best Case Comparisons ~ 0.5 n log2 n)
     * - "reverse" : Terurut terbalik dari arah target
     * - "worst"   : Interleaved Alternating (Worst Case Comparisons ~ n log2 n - n + 1)
     * - "raw"     : Urutan asli dari file CSV
     */
    function prepareInputDataset(rawRecords, extractKeyFn, n, scenario = "average", ascending = false) {
        if (!rawRecords || rawRecords.length === 0 || n <= 0) return [];

        const totalAvailable = rawRecords.length;
        const pool = new Array(n);

        // Ambil dari dataset; jika n > totalAvailable (misal uji skala besar), duplikasi secara siklik
        if (scenario === "raw") {
            for (let i = 0; i < n; i++) {
                const rec = rawRecords[i % totalAvailable];
                pool[i] = {
                    record: rec,
                    key: extractKeyFn(rec),
                    origIndex: i
                };
            }
            return pool;
        }

        // Acak indeks sumber terlebih dahulu dengan seed tetap agar sampel ukuran n representatif
        const rand = createSeededRandom(20261217 + n);
        const indices = new Array(totalAvailable);
        for (let i = 0; i < totalAvailable; i++) indices[i] = i;
        for (let i = totalAvailable - 1; i > 0; i--) {
            const j = Math.floor(rand() * (i + 1));
            const tmp = indices[i];
            indices[i] = indices[j];
            indices[j] = tmp;
        }

        for (let i = 0; i < n; i++) {
            const rec = rawRecords[indices[i % totalAvailable]];
            pool[i] = {
                record: rec,
                key: extractKeyFn(rec),
                origIndex: i
            };
        }

        if (scenario === "average") {
            // Re-assign origIndex setelah shuffle agar verifikasi stabilitas akurat
            for (let i = 0; i < n; i++) pool[i].origIndex = i;
            return pool;
        }

        // Urutkan menggunakan mergeSortIterativePure untuk membangun kondisi Best / Reverse / Worst
        if (scenario === "best") {
            mergeSortIterativePure(pool, ascending);
        } else if (scenario === "reverse") {
            mergeSortIterativePure(pool, !ascending);
        } else if (scenario === "worst") {
            mergeSortIterativePure(pool, ascending);
            const worst = buildWorstCasePermutation(pool);
            for (let i = 0; i < n; i++) {
                worst[i] = { ...worst[i], origIndex: i };
            }
            return worst;
        }

        for (let i = 0; i < n; i++) {
            pool[i] = { ...pool[i], origIndex: i };
        }
        return pool;
    }

    // =========================================================================
    // 4. VERIFIKASI KEBENARAN & STABILITAS + PEREKAM VISUALISASI STEP-BY-STEP
    // =========================================================================

    function verifySortedAndEqual(iterArr, recArr, ascending = false) {
        if (iterArr.length !== recArr.length) return { valid: false, reason: "Length mismatch" };
        for (let i = 0; i < iterArr.length; i++) {
            if (i > 0) {
                if (ascending && iterArr[i - 1].key > iterArr[i].key) {
                    return { valid: false, reason: `Iterative unsorted at index ${i}` };
                }
                if (!ascending && iterArr[i - 1].key < iterArr[i].key) {
                    return { valid: false, reason: `Iterative unsorted at index ${i}` };
                }
            }
            if (iterArr[i].key !== recArr[i].key || iterArr[i].origIndex !== recArr[i].origIndex) {
                return { valid: false, reason: `Mismatch between Iterative and Recursive at index ${i}` };
            }
        }
        return { valid: true };
    }

    /**
     * Merekam langkah-langkah Merge Sort untuk animasi visual interaktif (Start Visualization)
     */
    function recordVisualizationSteps(sampleItems, mode = "iterative", ascending = false) {
        const arr = sampleItems.map((it) => ({ ...it }));
        const n = arr.length;
        const steps = [];
        const aux = new Array(n);

        function snapshot(type, left, mid, right, comparePair, note) {
            steps.push({
                type,
                left,
                mid,
                right,
                comparePair: comparePair || null,
                note,
                items: arr.map((x) => ({
                    name: x.name,
                    key: x.key,
                    displayVal: x.displayVal,
                    pos: x.pos
                }))
            });
        }

        snapshot("init", -1, -1, -1, null, `Kondisi awal (${n} sampel pemain FIFA)`);

        function mergeVisual(left, mid, right, labelPrefix) {
            snapshot("subarray", left, mid, right, null, `${labelPrefix}: Menggabungkan indeks [${left}..${mid}] dan [${mid + 1}..${right}]`);
            for (let k = left; k <= right; k++) aux[k] = arr[k];

            let i = left;
            let j = mid + 1;
            let k = left;

            while (i <= mid && j <= right) {
                const takeLeft = ascending ? aux[i].key <= aux[j].key : aux[i].key >= aux[j].key;
                snapshot(
                    "compare",
                    left,
                    mid,
                    right,
                    [i, j],
                    `Bandingkan ${aux[i].name} (${aux[i].displayVal}) vs ${aux[j].name} (${aux[j].displayVal})`
                );
                if (takeLeft) {
                    arr[k++] = aux[i++];
                } else {
                    arr[k++] = aux[j++];
                }
            }
            while (i <= mid) arr[k++] = aux[i++];
            while (j <= right) arr[k++] = aux[j++];

            snapshot("merged", left, mid, right, null, `Subarray [${left}..${right}] selesai digabung & terurut`);
        }

        if (mode === "iterative") {
            let pass = 1;
            for (let width = 1; width < n; width *= 2) {
                for (let left = 0; left < n - width; left += 2 * width) {
                    const mid = left + width - 1;
                    const right = Math.min(left + 2 * width - 1, n - 1);
                    mergeVisual(left, mid, right, `Iteratif Pass #${pass} (width=${width})`);
                }
                pass++;
            }
        } else {
            function sortVisual(left, right, depth) {
                if (left >= right) return;
                const mid = left + ((right - left) >> 1);
                snapshot("divide", left, mid, right, null, `Rekursif Depth ${depth}: Divide [${left}..${right}] → [${left}..${mid}] & [${mid + 1}..${right}]`);
                sortVisual(left, mid, depth + 1);
                sortVisual(mid + 1, right, depth + 1);
                mergeVisual(left, mid, right, `Rekursif Depth ${depth} Merge`);
            }
            sortVisual(0, n - 1, 1);
        }

        snapshot("done", 0, n - 1, n - 1, null, `Selesai! Seluruh ${n} pemain telah terurut sempurna.`);
        return steps;
    }

    return {
        mergeSortIterativePure,
        mergeSortRecursivePure,
        analyzeIterative,
        analyzeRecursive,
        prepareInputDataset,
        verifySortedAndEqual,
        recordVisualizationSteps
    };
});
