/**
 * csvParser.js
 * Parser CSV RFC-4180 & Normalisasi Statistik Pemain FIFA (FIFA 17 - FIFA 23)
 * Tugas Besar Analisis Kompleksitas Algoritma (AKA)
 */
(function (root, factory) {
    if (typeof module === "object" && module.exports) {
        module.exports = factory();
    } else {
        root.FifaCSVParser = factory();
    }
})(typeof self !== "undefined" ? self : this, function () {
    "use strict";

    // Daftar metadata kolom statistik yang dapat diurutkan
    const STAT_COLUMN_META = {
        Overall: { label: "Overall Rating (OVR)", group: "Statistik Utama", format: "int" },
        Potential: { label: "Potential Rating (POT)", group: "Statistik Utama", format: "int" },
        Special: { label: "Total Statistik (Special)", group: "Statistik Utama", format: "int" },
        Value: { label: "Market Value (€)", group: "Finansial & Kontrak", format: "currency" },
        Wage: { label: "Weekly Wage (€)", group: "Finansial & Kontrak", format: "currency" },
        "Release Clause": { label: "Release Clause (€)", group: "Finansial & Kontrak", format: "currency" },
        Age: { label: "Usia Pemain (Age)", group: "Profil Fisik", format: "int" },
        Height: { label: "Tinggi Badan (cm)", group: "Profil Fisik", format: "cm" },
        Weight: { label: "Berat Badan (kg)", group: "Profil Fisik", format: "kg" },
        "Best Overall Rating": { label: "Best Overall Rating", group: "Statistik Utama", format: "int" },
        "International Reputation": { label: "International Reputation (1-5)", group: "Reputasi & Skill", format: "int" },
        "Skill Moves": { label: "Skill Moves (1-5)", group: "Reputasi & Skill", format: "int" },
        "Weak Foot": { label: "Weak Foot (1-5)", group: "Reputasi & Skill", format: "int" },
        // Atribut Teknis Pertandingan (tersedia lengkap di FIFA 17 - FIFA 22)
        Finishing: { label: "Finishing", group: "Atribut Teknis", format: "int" },
        Crossing: { label: "Crossing", group: "Atribut Teknis", format: "int" },
        HeadingAccuracy: { label: "Heading Accuracy", group: "Atribut Teknis", format: "int" },
        ShortPassing: { label: "Short Passing", group: "Atribut Teknis", format: "int" },
        Volleys: { label: "Volleys", group: "Atribut Teknis", format: "int" },
        Dribbling: { label: "Dribbling", group: "Atribut Teknis", format: "int" },
        Curve: { label: "Curve", group: "Atribut Teknis", format: "int" },
        FKAccuracy: { label: "Free Kick Accuracy", group: "Atribut Teknis", format: "int" },
        LongPassing: { label: "Long Passing", group: "Atribut Teknis", format: "int" },
        BallControl: { label: "Ball Control", group: "Atribut Teknis", format: "int" },
        Acceleration: { label: "Acceleration", group: "Atribut Fisik & Gerak", format: "int" },
        SprintSpeed: { label: "Sprint Speed", group: "Atribut Fisik & Gerak", format: "int" },
        Agility: { label: "Agility", group: "Atribut Fisik & Gerak", format: "int" },
        Reactions: { label: "Reactions", group: "Atribut Fisik & Gerak", format: "int" },
        Balance: { label: "Balance", group: "Atribut Fisik & Gerak", format: "int" },
        ShotPower: { label: "Shot Power", group: "Atribut Teknis", format: "int" },
        Jumping: { label: "Jumping", group: "Atribut Fisik & Gerak", format: "int" },
        Stamina: { label: "Stamina", group: "Atribut Fisik & Gerak", format: "int" },
        Strength: { label: "Strength", group: "Atribut Fisik & Gerak", format: "int" },
        LongShots: { label: "Long Shots", group: "Atribut Teknis", format: "int" },
        Aggression: { label: "Aggression", group: "Atribut Bertahan & Mental", format: "int" },
        Interceptions: { label: "Interceptions", group: "Atribut Bertahan & Mental", format: "int" },
        Positioning: { label: "Attacking Positioning", group: "Atribut Bertahan & Mental", format: "int" },
        Vision: { label: "Vision", group: "Atribut Bertahan & Mental", format: "int" },
        Penalties: { label: "Penalties", group: "Atribut Bertahan & Mental", format: "int" },
        Composure: { label: "Composure", group: "Atribut Bertahan & Mental", format: "int" },
        Marking: { label: "Marking", group: "Atribut Bertahan & Mental", format: "int" },
        StandingTackle: { label: "Standing Tackle", group: "Atribut Bertahan & Mental", format: "int" },
        SlidingTackle: { label: "Sliding Tackle", group: "Atribut Bertahan & Mental", format: "int" },
        DefensiveAwareness: { label: "Defensive Awareness", group: "Atribut Bertahan & Mental", format: "int" },
        GKDiving: { label: "GK Diving", group: "Atribut Penjaga Gawang", format: "int" },
        GKHandling: { label: "GK Handling", group: "Atribut Penjaga Gawang", format: "int" },
        GKKicking: { label: "GK Kicking", group: "Atribut Penjaga Gawang", format: "int" },
        GKPositioning: { label: "GK Positioning", group: "Atribut Penjaga Gawang", format: "int" },
        GKReflexes: { label: "GK Reflexes", group: "Atribut Penjaga Gawang", format: "int" }
    };

    /**
     * Konversi nilai mata uang FIFA (contoh: "€107.5M", "€250K", "€500") ke angka Euro murni
     */
    function parseCurrency(raw) {
        if (raw === undefined || raw === null) return 0;
        const str = String(raw).trim();
        if (!str || str.toLowerCase() === "nan") return 0;
        const cleaned = str.replace(/[€$£,\s]/g, "").toUpperCase();
        if (!cleaned) return 0;

        let multiplier = 1;
        let numPart = cleaned;
        if (cleaned.endsWith("M")) {
            multiplier = 1e6;
            numPart = cleaned.slice(0, -1);
        } else if (cleaned.endsWith("K")) {
            multiplier = 1e3;
            numPart = cleaned.slice(0, -1);
        } else if (cleaned.endsWith("B")) {
            multiplier = 1e9;
            numPart = cleaned.slice(0, -1);
        }
        const val = parseFloat(numPart);
        return Number.isFinite(val) ? Math.round(val * multiplier) : 0;
    }

    /**
     * Konversi tinggi badan ("189cm" atau "6'2") menjadi cm numerik
     */
    function parseHeightCm(raw) {
        if (!raw) return 0;
        const str = String(raw).trim();
        if (!str || str.toLowerCase() === "nan") return 0;
        if (str.endsWith("cm")) {
            const v = parseFloat(str);
            return Number.isFinite(v) ? v : 0;
        }
        const ftMatch = str.match(/^(\d+)'(\d+)/);
        if (ftMatch) {
            const feet = parseInt(ftMatch[1], 10);
            const inches = parseInt(ftMatch[2], 10);
            return Math.round((feet * 12 + inches) * 2.54);
        }
        const v = parseFloat(str);
        return Number.isFinite(v) ? v : 0;
    }

    /**
     * Konversi berat badan ("82kg" atau "181lbs") menjadi kg numerik
     */
    function parseWeightKg(raw) {
        if (!raw) return 0;
        const str = String(raw).trim();
        if (!str || str.toLowerCase() === "nan") return 0;
        if (str.toLowerCase().endsWith("kg")) {
            const v = parseFloat(str);
            return Number.isFinite(v) ? v : 0;
        }
        if (str.toLowerCase().endsWith("lbs")) {
            const v = parseFloat(str);
            return Number.isFinite(v) ? Math.round(v * 0.453592) : 0;
        }
        const v = parseFloat(str);
        return Number.isFinite(v) ? v : 0;
    }

    /**
     * Bersihkan HTML tag pada kolom Position (contoh: `<span class="pos pos15">LCM` -> `LCM`)
     */
    function cleanPosition(raw) {
        if (!raw) return "-";
        const cleaned = String(raw).replace(/<[^>]*>/g, "").trim();
        if (!cleaned || cleaned.toLowerCase() === "nan") return "-";
        return cleaned;
    }

    /**
     * Bersihkan non-breaking space dan awalan angka edisi pada nama pemain (contoh: "22\u00a0Paulinho" -> "Paulinho")
     */
    function cleanPlayerName(raw) {
        if (!raw) return "Unknown";
        return String(raw)
            .replace(/\u00a0/g, " ")
            .replace(/^\d{2}\s+/, "")
            .trim();
    }

    /**
     * Ekstrak nilai numerik dari suatu kolom statistik pemain
     */
    function extractStatValue(row, column) {
        const raw = row[column];
        if (raw === undefined || raw === null) return 0;
        const meta = STAT_COLUMN_META[column];
        if (meta) {
            if (meta.format === "currency") return parseCurrency(raw);
            if (meta.format === "cm") return parseHeightCm(raw);
            if (meta.format === "kg") return parseWeightKg(raw);
        }
        const str = String(raw).trim();
        if (!str || str.toLowerCase() === "nan") return 0;
        const num = parseFloat(str);
        return Number.isFinite(num) ? num : 0;
    }

    /**
     * Format angka statistik agar rapi ditampilkan pada tabel & visualisasi UI
     */
    function formatStatDisplay(value, column) {
        const meta = STAT_COLUMN_META[column];
        if (!Number.isFinite(value)) return "-";
        if (meta && meta.format === "currency") {
            if (value >= 1e6) {
                const m = value / 1e6;
                return "€" + (Number.isInteger(m) ? m : m.toFixed(1).replace(/\.0$/, "")) + "M";
            }
            if (value >= 1e3) {
                const k = value / 1e3;
                return "€" + (Number.isInteger(k) ? k : k.toFixed(1).replace(/\.0$/, "")) + "K";
            }
            return "€" + value;
        }
        if (meta && meta.format === "cm") return value > 0 ? `${Math.round(value)} cm` : "-";
        if (meta && meta.format === "kg") return value > 0 ? `${Math.round(value)} kg` : "-";
        return Number.isInteger(value) ? String(value) : value.toFixed(1);
    }

    /**
     * State-machine RFC-4180 CSV Parser (mendukung tanda kutip ganda, koma di dalam kutip, CRLF/LF)
     */
    function parseCSV(csvText, editionLabel = "") {
        const rows = [];
        let currentRow = [];
        let currentField = "";
        let inQuotes = false;
        const len = csvText.length;

        // Lewati UTF-8 BOM jika ada
        let i = csvText.charCodeAt(0) === 0xfeff ? 1 : 0;

        while (i < len) {
            const ch = csvText[i];

            if (inQuotes) {
                if (ch === '"') {
                    if (i + 1 < len && csvText[i + 1] === '"') {
                        currentField += '"';
                        i += 2;
                        continue;
                    } else {
                        inQuotes = false;
                        i++;
                        continue;
                    }
                } else {
                    currentField += ch;
                    i++;
                    continue;
                }
            } else {
                if (ch === '"') {
                    inQuotes = true;
                    i++;
                    continue;
                }
                if (ch === ",") {
                    currentRow.push(currentField);
                    currentField = "";
                    i++;
                    continue;
                }
                if (ch === "\r") {
                    currentRow.push(currentField);
                    currentField = "";
                    rows.push(currentRow);
                    currentRow = [];
                    if (i + 1 < len && csvText[i + 1] === "\n") {
                        i += 2;
                    } else {
                        i++;
                    }
                    continue;
                }
                if (ch === "\n") {
                    currentRow.push(currentField);
                    currentField = "";
                    rows.push(currentRow);
                    currentRow = [];
                    i++;
                    continue;
                }
                currentField += ch;
                i++;
            }
        }

        if (currentField.length > 0 || currentRow.length > 0) {
            currentRow.push(currentField);
            rows.push(currentRow);
        }

        if (rows.length < 2) {
            return { headers: [], sortableColumns: [], records: [] };
        }

        const headers = rows[0].map((h) => h.trim());
        const records = [];

        for (let r = 1; r < rows.length; r++) {
            const cols = rows[r];
            if (cols.length < 5) continue;

            const obj = {};
            for (let c = 0; c < headers.length; c++) {
                obj[headers[c]] = cols[c] !== undefined ? cols[c] : "";
            }

            obj._cleanName = cleanPlayerName(obj.Name);
            obj._cleanPos = cleanPosition(obj.Position || obj["Best Position"]);
            obj._cleanClub = obj.Club && obj.Club.toLowerCase() !== "nan" ? obj.Club : "Free Agent";
            obj._edition = editionLabel || "FIFA";
            records.push(obj);
        }

        // Tentukan kolom statistik yang tersedia pada dataset ini
        const availableSet = new Set(headers);
        const sortableColumns = Object.keys(STAT_COLUMN_META)
            .filter((col) => availableSet.has(col))
            .map((col) => ({
                key: col,
                ...STAT_COLUMN_META[col]
            }));

        return {
            headers,
            sortableColumns,
            records
        };
    }

    return {
        STAT_COLUMN_META,
        parseCSV,
        parseCurrency,
        parseHeightCm,
        parseWeightKg,
        cleanPosition,
        cleanPlayerName,
        extractStatValue,
        formatStatDisplay
    };
});
