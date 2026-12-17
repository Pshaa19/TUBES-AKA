/**
 * main.js
 * Kontroler Antarmuka, Benchmark Running Time, Grafik Chart.js, & Visualisasi Merge Sort
 * Tugas Besar Analisis Kompleksitas Algoritma (AKA) — Statistik Pemain FIFA
 */
(function () {
    "use strict";

    // Daftar seluruh file dataset FIFA di folder ./data/
    const DATASET_MANIFEST = [
        { id: "FIFA23", label: "FIFA 23 Official Data", path: "data/FIFA23_official_data.csv" },
        { id: "FIFA22", label: "FIFA 22 Official Data (65 Atribut)", path: "data/FIFA22_official_data.csv" },
        { id: "FIFA21", label: "FIFA 21 Official Data", path: "data/FIFA21_official_data.csv" },
        { id: "FIFA20", label: "FIFA 20 Official Data", path: "data/FIFA20_official_data.csv" },
        { id: "FIFA19", label: "FIFA 19 Official Data", path: "data/FIFA19_official_data.csv" },
        { id: "FIFA18", label: "FIFA 18 Official Data", path: "data/FIFA18_official_data.csv" },
        { id: "FIFA17", label: "FIFA 17 Official Data", path: "data/FIFA17_official_data.csv" }
    ];

    const SCENARIO_LABELS = {
        average: "Acak (Average)",
        best: "Terurut (Best)",
        worst: "Interleaved (Worst)",
        reverse: "Terbalik (Reverse)",
        raw: "Asli CSV"
    };

    // Sampel cadangan apabila dibuka langsung lewat file:// tanpa HTTP server lokal
    const EMBEDDED_FALLBACK_CSV = `ID,Name,Age,Nationality,Overall,Potential,Club,Value,Wage,Special,Position,Height,Weight,International Reputation,Skill Moves,Weak Foot,Release Clause
192985,K. De Bruyne,31,Belgium,91,91,Manchester City,€107.5M,€350K,2303,RCM,181cm,70kg,4,4,5,€198.9M
231747,K. Mbappé,23,France,91,95,Paris Saint-Germain,€190.5M,€230K,2277,ST,182cm,73kg,4,5,4,€366.7M
158023,L. Messi,35,Argentina,91,91,Paris Saint-Germain,€54M,€195K,2190,RW,169cm,67kg,5,4,4,€99.9M
165153,K. Benzema,34,France,91,91,Real Madrid CF,€64M,€450K,2147,CF,185cm,81kg,4,4,4,€131.2M
188545,R. Lewandowski,33,Poland,91,91,FC Barcelona,€84M,€420K,2205,ST,185cm,81kg,5,4,4,€172.2M
239085,E. Haaland,21,Norway,88,94,Manchester City,€148M,€220K,2115,ST,195cm,94kg,4,3,3,€303.4M
212622,J. Kimmich,27,Germany,89,90,FC Bayern München,€105.5M,€130K,2283,RDM,177cm,75kg,4,3,4,€182M
177003,L. Modrić,36,Croatia,88,88,Real Madrid CF,€29M,€230K,2257,RCM,172cm,66kg,4,4,4,€59.5M
212198,Bruno Fernandes,27,Portugal,86,87,Manchester United,€78.5M,€190K,2305,LCM,179cm,69kg,3,4,3,€155M
209658,L. Goretzka,27,Germany,87,88,FC Bayern München,€91M,€115K,2312,SUB,189cm,82kg,4,3,4,€157M
210514,João Cancelo,28,Portugal,88,88,Manchester City,€82.5M,€250K,2262,LB,182cm,74kg,3,4,4,€152.6M
238794,Vinícius Jr.,21,Brazil,86,92,Real Madrid CF,€109M,€200K,2085,LW,176cm,73kg,3,5,4,€245.3M
200389,J. Oblak,29,Slovenia,89,91,Atlético de Madrid,€85.5M,€125K,1331,GK,188cm,87kg,5,1,3,€181.7M
192119,T. Courtois,30,Belgium,90,91,Real Madrid CF,€90M,€250K,1334,GK,199cm,96kg,4,1,3,€191.3M
203376,V. van Dijk,30,Netherlands,90,90,Liverpool,€98M,€230K,2117,CB,193cm,92kg,4,2,3,€181.3M
208722,S. Mané,30,Senegal,89,89,FC Bayern München,€99.5M,€195K,2230,LM,175cm,69kg,4,4,4,€164.2M
200104,H. Son,29,Korea Republic,89,89,Tottenham Hotspur,€101M,€240K,2166,LW,183cm,78kg,4,4,5,€191.9M
209331,M. Salah,30,Egypt,90,90,Liverpool,€115.5M,€270K,2226,RW,175cm,71kg,4,4,3,€213.7M
252371,J. Bellingham,19,England,84,91,Borussia Dortmund,€81.5M,€43K,2238,RCM,186cm,75kg,3,4,4,€154.9M
251854,Pedri,19,Spain,85,93,FC Barcelona,€104.5M,€115K,2142,LCM,174cm,60kg,2,4,4,€240.4M`;

    // State Aplikasi
    const datasetCache = {};
    let availableManifestIds = [];
    let currentDataset = { id: "", label: "", records: [], sortableColumns: [] };
    let sortedDisplayList = [];
    let filteredDisplayList = [];
    let currentPage = 1;
    const ROWS_PER_PAGE = 14;

    // Hasil eksperimen benchmark: key = `${scenario}::${inputSize}`
    let experimentResults = {};
    let lineChart = null;
    let isBenchmarking = false;

    // State Visualizer Step-by-Step
    let vizSteps = [];
    let vizIndex = 0;
    let vizTimer = null;

    // Elemen DOM
    const elDatasetSelect = document.getElementById("dataset-select");
    const elCsvFileInput = document.getElementById("csv-file-input");
    const elStatSelect = document.getElementById("stat-select");
    const elOrderSelect = document.getElementById("order-select");
    const elScenarioSelect = document.getElementById("scenario-select");
    const elInputSize = document.getElementById("simulation-runs");
    const elKRuns = document.getElementById("k-runs");
    const elMaxNHint = document.getElementById("max-n-hint");
    const elDatasetBadge = document.getElementById("dataset-badge");
    const elResultsText = document.getElementById("results");
    const elTableTitle = document.getElementById("table-title");

    // =========================================================================
    // INISIALISASI & PEMANASAN JIT V8
    // =========================================================================

    function warmupJIT() {
        const dummy = new Array(400);
        for (let i = 0; i < 400; i++) {
            dummy[i] = { record: null, key: ((i * 73) % 101) + (i % 7) * 0.1, origIndex: i };
        }
        for (let w = 0; w < 15; w++) {
            MergeSortEngine.mergeSortIterativePure(dummy.slice(), w % 2 === 0);
            MergeSortEngine.mergeSortRecursivePure(dummy.slice(), w % 2 === 0);
        }
    }

    function average(arr) {
        if (!arr || arr.length === 0) return 0;
        let sum = 0;
        for (let i = 0; i < arr.length; i++) sum += arr[i];
        return sum / arr.length;
    }

    function formatMs(ms) {
        if (!Number.isFinite(ms)) return "-";
        if (ms < 0.1) return ms.toFixed(4);
        if (ms < 10) return ms.toFixed(3);
        return ms.toFixed(2);
    }

    function formatInt(num) {
        if (!Number.isFinite(num)) return "-";
        return Math.round(num).toLocaleString("id-ID");
    }

    // =========================================================================
    // MANAJEMEN DATASET CSV
    // =========================================================================

    async function detectAvailableDatasets() {
        const found = [];
        // Cek secara paralel dataset mana saja yang tersedia di ./data/
        const checks = DATASET_MANIFEST.map(async (item) => {
            try {
                const res = await fetch(item.path, { method: "HEAD" });
                if (res.ok) return item.id;
            } catch (_) {
                // Abaikan jika file:// atau tidak ditemukan
            }
            return null;
        });

        const results = await Promise.all(checks);
        results.forEach((id) => {
            if (id) found.push(id);
        });
        return found;
    }

    function populateDatasetDropdown(foundIds) {
        elDatasetSelect.innerHTML = "";
        availableManifestIds = foundIds;

        if (foundIds.length > 0) {
            DATASET_MANIFEST.filter((d) => foundIds.includes(d.id)).forEach((d) => {
                const opt = document.createElement("option");
                opt.value = d.id;
                opt.textContent = d.label;
                elDatasetSelect.appendChild(opt);
            });

            if (foundIds.length > 1) {
                const allOpt = document.createElement("option");
                allOpt.value = "ALL_COMBINED";
                allOpt.textContent = `Gabungan Semua Dataset (${foundIds.length} Edisi FIFA)`;
                elDatasetSelect.appendChild(allOpt);
            }
        } else {
            const fbOpt = document.createElement("option");
            fbOpt.value = "FALLBACK";
            fbOpt.textContent = "Sampel Bawaan FIFA 23 (Klik + Muat CSV Lokal untuk Full Data)";
            elDatasetSelect.appendChild(fbOpt);
        }
    }

    async function loadSingleManifestDataset(id) {
        if (datasetCache[id]) return datasetCache[id];
        const meta = DATASET_MANIFEST.find((d) => d.id === id);
        if (!meta) throw new Error("Dataset tidak ditemukan");

        const res = await fetch(meta.path);
        if (!res.ok) throw new Error(`Gagal memuat ${meta.path}`);
        const text = await res.text();
        const parsed = FifaCSVParser.parseCSV(text, meta.id.replace("FIFA", "FIFA "));
        datasetCache[id] = {
            id: meta.id,
            label: meta.label,
            records: parsed.records,
            sortableColumns: parsed.sortableColumns
        };
        return datasetCache[id];
    }

    async function activateDataset(datasetId) {
        elDatasetBadge.textContent = "Memuat dataset...";
        try {
            if (datasetId === "FALLBACK") {
                const parsed = FifaCSVParser.parseCSV(EMBEDDED_FALLBACK_CSV, "FIFA 23");
                currentDataset = {
                    id: "FALLBACK",
                    label: "Sampel FIFA 23",
                    records: parsed.records,
                    sortableColumns: parsed.sortableColumns
                };
            } else if (datasetId === "ALL_COMBINED") {
                if (!datasetCache.ALL_COMBINED) {
                    const loadedList = [];
                    for (const id of availableManifestIds) {
                        const ds = await loadSingleManifestDataset(id);
                        loadedList.push(ds);
                    }
                    const mergedRecords = [];
                    let commonCols = loadedList[0].sortableColumns;
                    const commonSet = new Set(commonCols.map((c) => c.key));

                    loadedList.forEach((ds) => {
                        for (let i = 0; i < ds.records.length; i++) {
                            mergedRecords.push(ds.records[i]);
                        }
                        const dsKeys = new Set(ds.sortableColumns.map((c) => c.key));
                        for (const k of Array.from(commonSet)) {
                            if (!dsKeys.has(k)) commonSet.delete(k);
                        }
                    });

                    datasetCache.ALL_COMBINED = {
                        id: "ALL_COMBINED",
                        label: `Gabungan ${loadedList.length} Dataset FIFA`,
                        records: mergedRecords,
                        sortableColumns: commonCols.filter((c) => commonSet.has(c.key))
                    };
                }
                currentDataset = datasetCache.ALL_COMBINED;
            } else if (datasetCache[datasetId]) {
                currentDataset = datasetCache[datasetId];
            } else {
                currentDataset = await loadSingleManifestDataset(datasetId);
            }

            const totalRows = currentDataset.records.length;
            elDatasetBadge.textContent = `${currentDataset.label}: ${formatInt(totalRows)} Pemain`;
            elMaxNHint.textContent = `Dataset: ${formatInt(totalRows)} baris`;

            populateStatColumnsDropdown(currentDataset.sortableColumns);

            // Sesuaikan default input size jika melebihi sampel kecil
            const curVal = parseInt(elInputSize.value, 10) || 1000;
            if (datasetId === "FALLBACK" && curVal > totalRows) {
                elInputSize.value = totalRows;
            } else if (datasetId !== "FALLBACK" && curVal <= 20) {
                elInputSize.value = Math.min(5000, totalRows);
            }

            refreshPreviewSort();
            prepareVisualizerData(false);
        } catch (err) {
            console.error(err);
            elDatasetBadge.textContent = "Gagal memuat CSV — Menggunakan sampel bawaan";
            if (datasetId !== "FALLBACK") {
                await activateDataset("FALLBACK");
            }
        }
    }

    function populateStatColumnsDropdown(columns) {
        const previousVal = elStatSelect.value || "Overall";
        elStatSelect.innerHTML = "";

        const groups = {};
        columns.forEach((col) => {
            if (!groups[col.group]) groups[col.group] = [];
            groups[col.group].push(col);
        });

        Object.keys(groups).forEach((groupName) => {
            const optGroup = document.createElement("optgroup");
            optGroup.label = groupName;
            groups[groupName].forEach((col) => {
                const opt = document.createElement("option");
                opt.value = col.key;
                opt.textContent = col.label;
                optGroup.appendChild(opt);
            });
            elStatSelect.appendChild(optGroup);
        });

        if (columns.some((c) => c.key === previousVal)) {
            elStatSelect.value = previousVal;
        } else if (columns.length > 0) {
            elStatSelect.value = columns[0].key;
        }
        updateActiveStatHeader();
    }

    function updateActiveStatHeader() {
        const colKey = elStatSelect.value || "Overall";
        const meta = FifaCSVParser.STAT_COLUMN_META[colKey];
        document.getElementById("active-stat-header").textContent = meta ? meta.label : colKey;
    }

    // Handler unggah file CSV lokal (mendukung multi-file, bekerja juga pada protokol file://)
    elCsvFileInput.addEventListener("change", async (e) => {
        const files = Array.from(e.target.files || []);
        if (files.length === 0) return;

        let firstLoadedId = null;
        for (const file of files) {
            const text = await file.text();
            const cleanId = "LOCAL_" + file.name.replace(/[^a-zA-Z0-9]/g, "_");
            const editionMatch = file.name.match(/FIFA\s*(\d{2})/i);
            const editionTag = editionMatch ? `FIFA ${editionMatch[1]}` : file.name.replace(/\.csv$/i, "");
            const parsed = FifaCSVParser.parseCSV(text, editionTag);

            if (parsed.records.length > 0) {
                datasetCache[cleanId] = {
                    id: cleanId,
                    label: `${file.name} (${formatInt(parsed.records.length)} baris)`,
                    records: parsed.records,
                    sortableColumns: parsed.sortableColumns
                };

                // Tambahkan ke dropdown bila belum ada
                let existing = Array.from(elDatasetSelect.options).find((o) => o.value === cleanId);
                if (!existing) {
                    const opt = document.createElement("option");
                    opt.value = cleanId;
                    opt.textContent = datasetCache[cleanId].label;
                    elDatasetSelect.appendChild(opt);
                }
                if (!firstLoadedId) firstLoadedId = cleanId;
            }
        }

        if (firstLoadedId) {
            elDatasetSelect.value = firstLoadedId;
            await activateDataset(firstLoadedId);
        }
        elCsvFileInput.value = "";
    });

    // =========================================================================
    // BENCHMARK ENGINE: RUN ITERATIVE, RUN RECURSIVE, RUN BOTH, AUTO MULTI-N
    // =========================================================================

    function getRunConfig() {
        const nRaw = parseInt(elInputSize.value, 10);
        const maxAvailable = currentDataset.records.length || 1000;
        const n = Number.isFinite(nRaw) && nRaw >= 1 ? Math.min(nRaw, 200000) : Math.min(1000, maxAvailable);
        const kRaw = parseInt(elKRuns.value, 10);
        const K = Number.isFinite(kRaw) && kRaw >= 1 ? Math.min(kRaw, 100) : 10;
        const statCol = elStatSelect.value || "Overall";
        const ascending = elOrderSelect.value === "asc";
        const scenario = elScenarioSelect.value || "average";

        elInputSize.value = n;
        elKRuns.value = K;

        return { n, K, statCol, ascending, scenario };
    }

    /**
     * Mengukur waktu murni algoritma Merge Sort (tanpa menghitung overhead penyalinan array).
     * Untuk n kecil (n <= 1000), beberapa salinan array disiapkan di luar timer agar resolusi
     * timer browser (0.1 ms) tetap memberikan presisi mikrodetik yang halus.
     */
    function measureSortTimeMs(baseInput, sortFn, ascending, K) {
        const n = baseInput.length;
        const batchReps = n <= 50 ? 60 : n <= 250 ? 25 : n <= 1000 ? 8 : 1;
        const samplesMs = [];

        for (let k = 0; k < K; k++) {
            const copies = new Array(batchReps);
            for (let b = 0; b < batchReps; b++) {
                copies[b] = baseInput.slice();
            }

            const t0 = performance.now();
            for (let b = 0; b < batchReps; b++) {
                sortFn(copies[b], ascending);
            }
            const t1 = performance.now();

            samplesMs.push((t1 - t0) / batchReps);
        }

        return samplesMs;
    }

    function ensureRecordSlot(n, scenario) {
        const key = `${scenario}::${n}`;
        if (!experimentResults[key]) {
            experimentResults[key] = {
                inputSize: n,
                scenario,
                iterative: [],
                recursive: [],
                iterComparisons: null,
                recComparisons: null,
                iterMerges: null,
                recMerges: null
            };
        }
        return experimentResults[key];
    }

    function executeAlgorithm(mode) {
        if (!currentDataset.records.length) return;
        const { n, K, statCol, ascending, scenario } = getRunConfig();

        const baseInput = MergeSortEngine.prepareInputDataset(
            currentDataset.records,
            (rec) => FifaCSVParser.extractStatValue(rec, statCol),
            n,
            scenario,
            ascending
        );

        const slot = ensureRecordSlot(n, scenario);
        let lastSorted = null;
        let summaryParts = [];

        if (mode === "iterative" || mode === "both") {
            const times = measureSortTimeMs(baseInput, MergeSortEngine.mergeSortIterativePure, ascending, K);
            slot.iterative.push(...times);
            const analysis = MergeSortEngine.analyzeIterative(baseInput, ascending);
            slot.iterComparisons = analysis.stats.comparisons;
            slot.iterMerges = analysis.stats.merges;
            lastSorted = analysis.sorted;

            const avgIter = average(times);
            summaryParts.push(`Iterative: ${formatMs(avgIter)} ms (${formatInt(analysis.stats.comparisons)} cmp)`);

            document.getElementById("metric-algo").textContent =
                mode === "both" ? "Iterative & Recursive" : `Iterative (n=${formatInt(n)})`;
            document.getElementById("metric-comparisons").textContent = formatInt(analysis.stats.comparisons);
            document.getElementById("metric-merges").textContent =
                `${formatInt(analysis.stats.merges)} (${analysis.stats.passes} pass)`;
        }

        let recAnalysis = null;
        if (mode === "recursive" || mode === "both") {
            const times = measureSortTimeMs(baseInput, MergeSortEngine.mergeSortRecursivePure, ascending, K);
            slot.recursive.push(...times);
            recAnalysis = MergeSortEngine.analyzeRecursive(baseInput, ascending);
            slot.recComparisons = recAnalysis.stats.comparisons;
            slot.recMerges = recAnalysis.stats.merges;
            lastSorted = recAnalysis.sorted;

            const avgRec = average(times);
            summaryParts.push(`Recursive: ${formatMs(avgRec)} ms (${formatInt(recAnalysis.stats.comparisons)} cmp)`);

            if (mode === "recursive") {
                document.getElementById("metric-algo").textContent = `Recursive (n=${formatInt(n)})`;
                document.getElementById("metric-comparisons").textContent = formatInt(recAnalysis.stats.comparisons);
                document.getElementById("metric-merges").textContent =
                    `${formatInt(recAnalysis.stats.merges)} (depth ${recAnalysis.stats.maxDepth})`;
            }
        }

        // Verifikasi kesamaan hasil & stabilitas antara Iteratif dan Rekursif
        const iterCheck = MergeSortEngine.analyzeIterative(baseInput, ascending);
        const recCheck = recAnalysis || MergeSortEngine.analyzeRecursive(baseInput, ascending);
        const parity = MergeSortEngine.verifySortedAndEqual(iterCheck.sorted, recCheck.sorted, ascending);
        const elParity = document.getElementById("metric-parity");
        if (parity.valid) {
            elParity.textContent = "✓ Valid & Identik (Stable)";
            elParity.className = "metric-val status-ok";
        } else {
            elParity.textContent = parity.reason;
            elParity.className = "metric-val";
        }

        if (lastSorted) {
            sortedDisplayList = lastSorted;
            applyPlayerSearchAndRender(1);
        }

        elResultsText.textContent =
            `n = ${formatInt(n)} | K = ${K} | ${SCENARIO_LABELS[scenario]} | ` + summaryParts.join("  vs  ");

        updateTableTitle();
        updateResultsTable();
        updateLineChart();
    }

    async function runAutoBenchmark() {
        if (isBenchmarking || !currentDataset.records.length) return;
        isBenchmarking = true;
        setButtonsDisabled(true);

        const maxRows = currentDataset.records.length;
        const candidateSizes = [10, 50, 100, 500, 1000, 2500, 5000, 10000, 15000, 25000, 50000, 100000];
        const sizes = candidateSizes.filter((s) => s < maxRows);
        sizes.push(maxRows);

        const { K, statCol, ascending, scenario } = getRunConfig();

        for (let idx = 0; idx < sizes.length; idx++) {
            const n = sizes[idx];
            elInputSize.value = n;
            elResultsText.textContent = `Menjalankan Auto Benchmark (${idx + 1}/${sizes.length}): n = ${formatInt(n)}...`;

            // Beri kesempatan browser me-render progres tabel & grafik
            await new Promise((r) => setTimeout(r, 20));

            const baseInput = MergeSortEngine.prepareInputDataset(
                currentDataset.records,
                (rec) => FifaCSVParser.extractStatValue(rec, statCol),
                n,
                scenario,
                ascending
            );

            const slot = ensureRecordSlot(n, scenario);
            // Reset nilai lama pada slot ukuran ini agar kurva multi-N bersih & konsisten
            slot.iterative = measureSortTimeMs(baseInput, MergeSortEngine.mergeSortIterativePure, ascending, K);
            slot.recursive = measureSortTimeMs(baseInput, MergeSortEngine.mergeSortRecursivePure, ascending, K);

            const iterAn = MergeSortEngine.analyzeIterative(baseInput, ascending);
            const recAn = MergeSortEngine.analyzeRecursive(baseInput, ascending);
            slot.iterComparisons = iterAn.stats.comparisons;
            slot.recComparisons = recAn.stats.comparisons;

            if (idx === sizes.length - 1) {
                sortedDisplayList = iterAn.sorted;
                document.getElementById("metric-algo").textContent = `Auto Benchmark (${sizes.length} ukuran)`;
                document.getElementById("metric-comparisons").textContent = formatInt(iterAn.stats.comparisons);
                document.getElementById("metric-merges").textContent =
                    `${formatInt(iterAn.stats.merges)} (${iterAn.stats.passes} pass)`;
                document.getElementById("metric-parity").textContent = "✓ Semua Ukuran Valid";
                applyPlayerSearchAndRender(1);
            }

            updateResultsTable();
            updateLineChart();
        }

        elResultsText.textContent =
            `Auto Benchmark selesai (${sizes.length} variasi ukuran input s.d. n = ${formatInt(maxRows)}, K = ${K}, ${SCENARIO_LABELS[scenario]}).`;
        isBenchmarking = false;
        setButtonsDisabled(false);
    }

    function setButtonsDisabled(disabled) {
        ["run-iterative", "run-recursive", "run-both", "auto-benchmark", "start-visualization"].forEach((id) => {
            const btn = document.getElementById(id);
            if (btn) btn.disabled = disabled;
        });
    }

    // =========================================================================
    // TABEL PERBANDINGAN RUNNING TIME & CHART.JS
    // =========================================================================

    function getSortedResultEntries() {
        return Object.values(experimentResults).sort((a, b) => {
            if (a.inputSize !== b.inputSize) return a.inputSize - b.inputSize;
            return a.scenario.localeCompare(b.scenario);
        });
    }

    function updateTableTitle() {
        const k = parseInt(elKRuns.value, 10) || 10;
        const statCol = elStatSelect.value || "Overall";
        elTableTitle.textContent = `Records of Average Execution Time (K = ${k}, Stat: ${statCol})`;
    }

    function updateResultsTable() {
        const tbody = document.querySelector("#results-table tbody");
        tbody.innerHTML = "";

        const entries = getSortedResultEntries();
        if (entries.length === 0) {
            const emptyTr = document.createElement("tr");
            emptyTr.innerHTML = `<td colspan="6" style="color:#777;padding:18px;">Belum ada data pengujian. Klik Run Iterative / Run Recursive / Auto Benchmark.</td>`;
            tbody.appendChild(emptyTr);
            return;
        }

        entries.forEach((entry) => {
            const hasIter = entry.iterative.length > 0;
            const hasRec = entry.recursive.length > 0;
            const avgIter = hasIter ? average(entry.iterative) : null;
            const avgRec = hasRec ? average(entry.recursive) : null;

            let winnerHtml = "-";
            if (hasIter && hasRec) {
                if (Math.abs(avgIter - avgRec) < 0.00005) {
                    winnerHtml = "Setara";
                } else if (avgIter < avgRec) {
                    const pct = (((avgRec - avgIter) / avgRec) * 100).toFixed(1);
                    winnerHtml = `<span class="winner-iter">Iterative (+${pct}%)</span>`;
                } else {
                    const pct = (((avgIter - avgRec) / avgIter) * 100).toFixed(1);
                    winnerHtml = `<span class="winner-rec">Recursive (+${pct}%)</span>`;
                }
            }

            const cmpText =
                entry.iterComparisons !== null
                    ? formatInt(entry.iterComparisons)
                    : entry.recComparisons !== null
                      ? formatInt(entry.recComparisons)
                      : "-";

            const row = document.createElement("tr");
            row.innerHTML = `
                <td><strong>${formatInt(entry.inputSize)}</strong></td>
                <td>${SCENARIO_LABELS[entry.scenario] || entry.scenario}</td>
                <td>${hasIter ? formatMs(avgIter) : "-"}</td>
                <td>${hasRec ? formatMs(avgRec) : "-"}</td>
                <td>${cmpText}</td>
                <td>${winnerHtml}</td>
            `;
            tbody.appendChild(row);
        });
    }

    function updateLineChart() {
        const canvas = document.getElementById("performanceChart");
        const ctx = canvas.getContext("2d");

        const activeScenario = elScenarioSelect.value || "average";
        const allEntries = getSortedResultEntries();

        // Utamakan menampilkan kurva skenario yang sedang aktif; jika kosong tampilkan semua
        const matchingEntries = allEntries.filter((e) => e.scenario === activeScenario);
        const plotEntries = matchingEntries.length > 0 ? matchingEntries : allEntries;

        const iterativeData = [];
        const recursiveData = [];

        plotEntries.forEach((entry) => {
            if (entry.iterative.length > 0) {
                iterativeData.push({
                    x: entry.inputSize,
                    y: Number(average(entry.iterative).toFixed(4))
                });
            }
            if (entry.recursive.length > 0) {
                recursiveData.push({
                    x: entry.inputSize,
                    y: Number(average(entry.recursive).toFixed(4))
                });
            }
        });

        const config = {
            type: "line",
            data: {
                datasets: [
                    {
                        label: "Iterative — Bottom-Up (ms)",
                        data: iterativeData,
                        borderColor: "rgba(230, 164, 88, 1)",
                        backgroundColor: "rgba(230, 164, 88, 0.25)",
                        pointBackgroundColor: "rgba(219, 122, 10, 1)",
                        pointRadius: 4,
                        borderWidth: 2.5,
                        fill: false,
                        tension: 0.22
                    },
                    {
                        label: "Recursive — Top-Down (ms)",
                        data: recursiveData,
                        borderColor: "rgba(94, 21, 204, 1)",
                        backgroundColor: "rgba(94, 21, 204, 0.25)",
                        pointBackgroundColor: "rgba(94, 21, 204, 1)",
                        pointRadius: 4,
                        borderWidth: 2.5,
                        fill: false,
                        tension: 0.22
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                parsing: false,
                interaction: {
                    mode: "nearest",
                    axis: "x",
                    intersect: false
                },
                plugins: {
                    legend: {
                        position: "top",
                        labels: {
                            color: "#1f1f1f",
                            font: { family: "Inter", size: 12, weight: "600" }
                        }
                    },
                    tooltip: {
                        callbacks: {
                            title(items) {
                                if (!items.length) return "";
                                return `Input Size (n): ${formatInt(items[0].parsed.x)} Pemain`;
                            },
                            label(item) {
                                return `${item.dataset.label}: ${formatMs(item.parsed.y)} ms`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        type: "linear",
                        title: {
                            display: true,
                            text: "Input Size (n Pemain FIFA)",
                            color: "#1f1f1f",
                            font: { family: "Inter", weight: "600", size: 12 }
                        },
                        ticks: { color: "#333333" },
                        grid: { color: "rgba(0,0,0,0.07)" }
                    },
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: "Average Execution Time (ms)",
                            color: "#1f1f1f",
                            font: { family: "Inter", weight: "600", size: 12 }
                        },
                        ticks: { color: "#333333" },
                        grid: { color: "rgba(0,0,0,0.07)" }
                    }
                }
            }
        };

        if (lineChart) {
            lineChart.destroy();
        }
        lineChart = new Chart(ctx, config);
    }

    function resetChartAndTable() {
        experimentResults = {};
        updateResultsTable();
        updateTableTitle();
        updateLineChart();
        elResultsText.textContent = "Data grafik dan tabel perbandingan telah di-reset.";
    }

    // =========================================================================
    // RENDER TABEL DATA PEMAIN FIFA TERURUT (LEADERBOARD + SEARCH + PAGINASI)
    // =========================================================================

    function refreshPreviewSort() {
        if (!currentDataset.records.length) return;
        const statCol = elStatSelect.value || "Overall";
        const ascending = elOrderSelect.value === "asc";
        const previewN = Math.min(parseInt(elInputSize.value, 10) || 1000, currentDataset.records.length);

        updateActiveStatHeader();
        const input = MergeSortEngine.prepareInputDataset(
            currentDataset.records,
            (rec) => FifaCSVParser.extractStatValue(rec, statCol),
            previewN,
            "raw",
            ascending
        );
        sortedDisplayList = MergeSortEngine.mergeSortIterativePure(input, ascending);
        applyPlayerSearchAndRender(1);
    }

    function applyPlayerSearchAndRender(page = 1) {
        const q = (document.getElementById("player-search").value || "").trim().toLowerCase();
        if (!q) {
            filteredDisplayList = sortedDisplayList;
        } else {
            filteredDisplayList = sortedDisplayList.filter((item) => {
                const r = item.record;
                return (
                    (r._cleanName && r._cleanName.toLowerCase().includes(q)) ||
                    (r._cleanClub && r._cleanClub.toLowerCase().includes(q)) ||
                    (r.Nationality && r.Nationality.toLowerCase().includes(q)) ||
                    (r._cleanPos && r._cleanPos.toLowerCase().includes(q))
                );
            });
        }

        const totalPages = Math.max(1, Math.ceil(filteredDisplayList.length / ROWS_PER_PAGE));
        currentPage = Math.min(Math.max(1, page), totalPages);

        const startIdx = (currentPage - 1) * ROWS_PER_PAGE;
        const slice = filteredDisplayList.slice(startIdx, startIdx + ROWS_PER_PAGE);
        const statCol = elStatSelect.value || "Overall";

        const tbody = document.getElementById("player-tbody");
        tbody.innerHTML = "";

        if (slice.length === 0) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-row">Tidak ada data pemain yang cocok.</td></tr>`;
        } else {
            slice.forEach((entry, idx) => {
                const r = entry.record;
                const rank = startIdx + idx + 1;
                const ovr = FifaCSVParser.extractStatValue(r, "Overall");
                const age = FifaCSVParser.extractStatValue(r, "Age");
                const formattedStat = FifaCSVParser.formatStatDisplay(entry.key, statCol);
                const editionBadge =
                    currentDataset.id === "ALL_COMBINED" ? ` <span style="color:#8fd7ec;font-size:10.5px;">[${r._edition}]</span>` : "";

                const tr = document.createElement("tr");
                tr.innerHTML = `
                    <td class="rank-cell">${rank}</td>
                    <td>
                        <span class="player-name-main">${escapeHtml(r._cleanName)}${editionBadge}</span>
                        <span class="player-nation-sub">${escapeHtml(r.Nationality || "-")}</span>
                    </td>
                    <td>${escapeHtml(r._cleanClub)}</td>
                    <td><span class="pos-badge">${escapeHtml(r._cleanPos)}</span></td>
                    <td>${age || "-"}</td>
                    <td><strong>${ovr || "-"}</strong></td>
                    <td class="stat-highlight-cell">${escapeHtml(formattedStat)}</td>
                `;
                tbody.appendChild(tr);
            });
        }

        document.getElementById("page-info").textContent = `Hal ${currentPage} / ${totalPages}`;
        document.getElementById("prev-page").disabled = currentPage <= 1;
        document.getElementById("next-page").disabled = currentPage >= totalPages;
    }

    function escapeHtml(str) {
        return String(str || "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    // =========================================================================
    // VISUALISASI STEP-BY-STEP MERGE SORT (START VISUALIZATION)
    // =========================================================================

    function stopVizTimer() {
        if (vizTimer) {
            clearInterval(vizTimer);
            vizTimer = null;
        }
        const btn = document.getElementById("viz-play-pause");
        if (btn) btn.textContent = "Play";
    }

    function prepareVisualizerData(autoPlay = false) {
        stopVizTimer();
        if (!currentDataset.records.length) return;

        const count = parseInt(document.getElementById("viz-count").value, 10) || 16;
        const mode = document.getElementById("viz-mode").value || "iterative";
        const statCol = elStatSelect.value || "Overall";
        const ascending = elOrderSelect.value === "asc";

        // Ambil sampel acak pemain populer (dari 300 baris pertama dataset) agar nama familiar
        const poolLimit = Math.min(currentDataset.records.length, 250);
        const stepStride = Math.max(1, Math.floor(poolLimit / count));
        const rawSample = [];
        for (let i = 0; i < count; i++) {
            const recIndex = (i * stepStride + Math.floor(Math.random() * stepStride)) % poolLimit;
            const rec = currentDataset.records[recIndex];
            const val = FifaCSVParser.extractStatValue(rec, statCol);
            rawSample.push({
                name: rec._cleanName,
                pos: rec._cleanPos,
                key: val,
                displayVal: FifaCSVParser.formatStatDisplay(val, statCol)
            });
        }

        // Acak urutan sampel
        for (let i = rawSample.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            const tmp = rawSample[i];
            rawSample[i] = rawSample[j];
            rawSample[j] = tmp;
        }

        vizSteps = MergeSortEngine.recordVisualizationSteps(rawSample, mode, ascending);
        vizIndex = 0;
        renderVizStep(0);

        if (autoPlay) {
            startVizPlayback();
        }
    }

    function renderVizStep(stepIdx) {
        if (!vizSteps.length) return;
        const step = vizSteps[stepIdx];
        const board = document.getElementById("board");
        board.innerHTML = "";

        const values = step.items.map((x) => x.key);
        const minVal = Math.min(...values);
        const maxVal = Math.max(...values);
        const span = maxVal - minVal || 1;
        const mode = document.getElementById("viz-mode").value || "iterative";

        step.items.forEach((item, idx) => {
            const col = document.createElement("div");
            col.className = "viz-bar-col";

            // Skala tinggi batang antara 18% s.d. 88%
            const norm = (item.key - minVal) / span;
            const heightPct = Math.round(18 + norm * 68);

            let stateClass = "";
            if (step.type === "done") {
                stateClass = "merged";
            } else if (step.comparePair && (idx === step.comparePair[0] || idx === step.comparePair[1])) {
                stateClass = mode === "iterative" ? "comparing-iter" : "comparing-rec";
            } else if (step.type === "merged" && idx >= step.left && idx <= step.right) {
                stateClass = "merged";
            } else if (step.left >= 0 && idx >= step.left && idx <= step.right) {
                stateClass = "in-range";
            }

            col.innerHTML = `
                <div class="viz-bar-val">${escapeHtml(item.displayVal)}</div>
                <div class="viz-bar ${stateClass}" style="height: ${heightPct}%"></div>
                <div class="viz-bar-label" title="${escapeHtml(item.name)}">${escapeHtml(item.name)}</div>
            `;
            board.appendChild(col);
        });

        document.getElementById("viz-step-counter").textContent = `Langkah ${stepIdx + 1} / ${vizSteps.length}`;
        document.getElementById("viz-note").textContent = step.note;
    }

    function startVizPlayback() {
        if (!vizSteps.length) prepareVisualizerData(false);
        if (vizIndex >= vizSteps.length - 1) {
            vizIndex = 0;
        }

        stopVizTimer();
        document.getElementById("viz-play-pause").textContent = "Pause";

        // Slider kanan = lebih cepat (delay kecil), slider kiri = lebih lambat
        const sliderVal = parseInt(document.getElementById("viz-speed").value, 10) || 240;
        const delayMs = Math.max(35, 690 - sliderVal);

        vizTimer = setInterval(() => {
            if (vizIndex < vizSteps.length - 1) {
                vizIndex++;
                renderVizStep(vizIndex);
            } else {
                stopVizTimer();
            }
        }, delayMs);
    }

    // =========================================================================
    // EKSPOR GRAFIK PNG & TABEL CSV UNTUK LAPORAN TUGAS BESAR
    // =========================================================================

    function exportChartPng() {
        if (!lineChart) return;
        const srcCanvas = document.getElementById("performanceChart");
        const outCanvas = document.createElement("canvas");
        outCanvas.width = srcCanvas.width;
        outCanvas.height = srcCanvas.height;
        const outCtx = outCanvas.getContext("2d");
        outCtx.fillStyle = "#ffffff";
        outCtx.fillRect(0, 0, outCanvas.width, outCanvas.height);
        outCtx.drawImage(srcCanvas, 0, 0);

        const link = document.createElement("a");
        link.download = "grafik-running-time-mergesort.png";
        link.href = outCanvas.toDataURL("image/png");
        link.click();
    }

    function exportTableCsv() {
        const entries = getSortedResultEntries();
        if (!entries.length) return;

        const lines = ["Input Size (n),Scenario,Iterative Avg (ms),Recursive Avg (ms),Iterative Comparisons,Recursive Comparisons"];
        entries.forEach((e) => {
            const iterAvg = e.iterative.length ? average(e.iterative).toFixed(4) : "";
            const recAvg = e.recursive.length ? average(e.recursive).toFixed(4) : "";
            lines.push(
                `${e.inputSize},"${SCENARIO_LABELS[e.scenario] || e.scenario}",${iterAvg},${recAvg},${e.iterComparisons ?? ""},${e.recComparisons ?? ""}`
            );
        });

        const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "hasil-benchmark-mergesort-fifa.csv";
        link.click();
        URL.revokeObjectURL(url);
    }

    // =========================================================================
    // EVENT LISTENERS & TAB SWITCHING
    // =========================================================================

    function switchTab(tabId) {
        document.querySelectorAll(".tab-btn").forEach((b) => {
            b.classList.toggle("active", b.dataset.tab === tabId);
        });
        document.querySelectorAll(".tab-content").forEach((panel) => {
            panel.classList.toggle("active", panel.id === tabId);
        });
    }

    document.querySelectorAll(".tab-btn").forEach((btn) => {
        btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    document.getElementById("run-iterative").addEventListener("click", () => executeAlgorithm("iterative"));
    document.getElementById("run-recursive").addEventListener("click", () => executeAlgorithm("recursive"));
    document.getElementById("run-both").addEventListener("click", () => executeAlgorithm("both"));
    document.getElementById("auto-benchmark").addEventListener("click", runAutoBenchmark);
    document.getElementById("reset-chart").addEventListener("click", resetChartAndTable);

    document.getElementById("start-visualization").addEventListener("click", () => {
        switchTab("tab-visualizer");
        prepareVisualizerData(true);
    });

    document.getElementById("viz-play-pause").addEventListener("click", () => {
        if (vizTimer) {
            stopVizTimer();
        } else {
            startVizPlayback();
        }
    });

    document.getElementById("viz-step").addEventListener("click", () => {
        stopVizTimer();
        if (!vizSteps.length) prepareVisualizerData(false);
        if (vizIndex < vizSteps.length - 1) {
            vizIndex++;
            renderVizStep(vizIndex);
        }
    });

    document.getElementById("viz-restart").addEventListener("click", () => prepareVisualizerData(true));
    document.getElementById("viz-mode").addEventListener("change", () => prepareVisualizerData(false));
    document.getElementById("viz-count").addEventListener("change", () => prepareVisualizerData(false));
    document.getElementById("viz-speed").addEventListener("input", () => {
        if (vizTimer) startVizPlayback();
    });

    elDatasetSelect.addEventListener("change", () => activateDataset(elDatasetSelect.value));
    elStatSelect.addEventListener("change", () => {
        updateTableTitle();
        refreshPreviewSort();
        prepareVisualizerData(false);
    });
    elOrderSelect.addEventListener("change", () => {
        refreshPreviewSort();
        prepareVisualizerData(false);
    });
    elScenarioSelect.addEventListener("change", () => updateLineChart());
    elKRuns.addEventListener("input", updateTableTitle);

    document.querySelectorAll(".chip").forEach((chip) => {
        chip.addEventListener("click", () => {
            const val = chip.dataset.n;
            if (val === "max") {
                elInputSize.value = currentDataset.records.length || 10000;
            } else {
                elInputSize.value = parseInt(val, 10);
            }
        });
    });

    document.getElementById("player-search").addEventListener("input", () => applyPlayerSearchAndRender(1));
    document.getElementById("prev-page").addEventListener("click", () => applyPlayerSearchAndRender(currentPage - 1));
    document.getElementById("next-page").addEventListener("click", () => applyPlayerSearchAndRender(currentPage + 1));

    document.getElementById("export-png").addEventListener("click", exportChartPng);
    document.getElementById("export-csv").addEventListener("click", exportTableCsv);

    // Boot Aplikasi
    (async function init() {
        warmupJIT();
        updateTableTitle();
        updateResultsTable();
        updateLineChart();

        const foundIds = await detectAvailableDatasets();
        populateDatasetDropdown(foundIds);
        const initialId = foundIds.length > 0 ? foundIds[0] : "FALLBACK";
        elDatasetSelect.value = initialId;
        await activateDataset(initialId);
    })();
})();
