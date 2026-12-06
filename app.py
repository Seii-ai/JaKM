#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JaKM - Jadwal Kuliah Mingguan Interaktif (Versi Web / Streamlit)
Semester I Kelas A
Kompatibel penuh dengan format JSON JaKM Desktop (sem1_kelas_a_v2)
"""

from __future__ import annotations

import csv
import datetime
import html
import io
import json
import re
import uuid

import streamlit as st

SCHEMA_VERSION = "sem1_kelas_a_v2"
WIB_TZ = datetime.timezone(datetime.timedelta(hours=7))

MIN_SKS = 1
MAX_SKS = 6

HARI_LIST = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
HARI_MAP_PYTHON = {
    0: "Senin",
    1: "Selasa",
    2: "Rabu",
    3: "Kamis",
    4: "Jumat",
    5: "Sabtu",
    6: "Minggu",
}

AGAMA_CHOICES = ["Umum", "Islam", "Kristen", "Katolik", "Hindu", "Buddha"]
AGAMA_PARALLEL_GROUPS = {"Islam", "Kristen", "Katolik", "Hindu", "Buddha", "Konghucu"}

PALET_WARNA_MATKUL = [
    "#10B981",  # Emerald
    "#14B8A6",  # Teal
    "#3B82F6",  # Biru
    "#F59E0B",  # Amber
    "#8B5CF6",  # Ungu
    "#EC4899",  # Pink
    "#06B6D4",  # Cyan
    "#EF4444",  # Merah
    "#6366F1",  # Indigo
]

HEX_COLOR_RE = re.compile(r"^#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})$")
TIME_STR_RE = re.compile(r"^([01]?\d|2[0-3])[:.]([0-5]\d)$")

DEFAULT_JADWAL = [
    {
        "id": "mk-01a",
        "no": "1",
        "kode": "UJ-1012",
        "matkul": "Pendidikan Agama (Islam)",
        "sks": 2,
        "hari": "Senin",
        "mulai": "08:30",
        "selesai": "10:10",
        "ruang": "B-44",
        "dosen": "Drs. Syarif Abdillah, MM (Islam)",
        "agama": "Islam",
        "warna": "#10B981",
        "catatan": "Kelas Pendidikan Agama Islam",
    },
    {
        "id": "mk-01b",
        "no": "1",
        "kode": "UJ-1012",
        "matkul": "Pendidikan Agama (Kristen)",
        "sks": 2,
        "hari": "Senin",
        "mulai": "08:30",
        "selesai": "10:10",
        "ruang": "B-44",
        "dosen": "Jhon R. Sihombing, SH (Kristen)",
        "agama": "Kristen",
        "warna": "#14B8A6",
        "catatan": "Kelas Pendidikan Agama Kristen",
    },
    {
        "id": "mk-02",
        "no": "2",
        "kode": "FK-1022",
        "matkul": "Logika Matematika",
        "sks": 2,
        "hari": "Senin",
        "mulai": "10:10",
        "selesai": "11:50",
        "ruang": "B-44",
        "dosen": "Susi Riyanti, S.Kom, MMSI",
        "agama": "Umum",
        "warna": "#3B82F6",
        "catatan": "",
    },
    {
        "id": "mk-03",
        "no": "3",
        "kode": "UJ-1022",
        "matkul": "Pendidikan Pancasila",
        "sks": 2,
        "hari": "Selasa",
        "mulai": "09:00",
        "selesai": "10:40",
        "ruang": "B-44",
        "dosen": "DR. Ngudi Hastuti, M.Si",
        "agama": "Umum",
        "warna": "#F59E0B",
        "catatan": "",
    },
    {
        "id": "mk-04",
        "no": "4",
        "kode": "FK-1012",
        "matkul": "Kalkulus",
        "sks": 2,
        "hari": "Selasa",
        "mulai": "10:40",
        "selesai": "12:20",
        "ruang": "B-44",
        "dosen": "Era Sari Munthe, S.Kom, MMSI",
        "agama": "Umum",
        "warna": "#8B5CF6",
        "catatan": "",
    },
    {
        "id": "mk-06",
        "no": "6",
        "kode": "FK-1032",
        "matkul": "Dasar Akuntansi",
        "sks": 2,
        "hari": "Rabu",
        "mulai": "10:00",
        "selesai": "11:40",
        "ruang": "B-44",
        "dosen": "Ratna Kusuma Dewi, SE, MM",
        "agama": "Umum",
        "warna": "#EC4899",
        "catatan": "",
    },
    {
        "id": "mk-05",
        "no": "5",
        "kode": "SI-1022",
        "matkul": "Pengantar Teknologi Informasi",
        "sks": 2,
        "hari": "Rabu",
        "mulai": "12:30",
        "selesai": "14:10",
        "ruang": "B-44",
        "dosen": "Irwan Abdullah, S.Kom, MM",
        "agama": "Umum",
        "warna": "#06B6D4",
        "catatan": "",
    },
    {
        "id": "mk-07",
        "no": "7",
        "kode": "SI-1013",
        "matkul": "Algoritma dan Pemrograman*",
        "sks": 3,
        "hari": "Jumat",
        "mulai": "09:00",
        "selesai": "11:30",
        "ruang": "Lab 1",
        "dosen": "Purwo Agus Sucipto, M.Kom",
        "agama": "Umum",
        "warna": "#EF4444",
        "catatan": "Praktikum di Lab 1",
    },
    {
        "id": "mk-08",
        "no": "8",
        "kode": "SI-1033",
        "matkul": "Konsep Sistem Informasi",
        "sks": 3,
        "hari": "Jumat",
        "mulai": "13:00",
        "selesai": "15:30",
        "ruang": "B-44",
        "dosen": "Endro Basuki, S.Kom, MM, MBA",
        "agama": "Umum",
        "warna": "#6366F1",
        "catatan": "",
    },
]


# =====================================================================
# FUNGSI VALIDASI & LOGIKA BISNIS (IDENTIK DENGAN JaKM DESKTOP)
# =====================================================================


def is_valid_hex_color(color_str: object) -> bool:
    if not isinstance(color_str, str):
        return False
    return bool(HEX_COLOR_RE.match(color_str.strip()))


def normalize_hex_color(color_str: object, fallback: str = "#3B82F6") -> str:
    if not is_valid_hex_color(color_str):
        return fallback
    raw = str(color_str).strip()
    if len(raw) == 4:
        r, g, b = raw[1], raw[2], raw[3]
        return f"#{r}{r}{g}{g}{b}{b}".upper()
    return raw.upper()


def parse_waktu_menit(waktu_str: object) -> int:
    if not isinstance(waktu_str, str):
        raise ValueError("Waktu harus berupa teks berformat HH:MM (contoh: 08:30).")
    match = TIME_STR_RE.match(waktu_str.strip())
    if not match:
        raise ValueError("Format waktu harus HH:MM dengan jam 00-23 dan menit 00-59 (contoh: 08:30).")
    return int(match.group(1)) * 60 + int(match.group(2))


def format_waktu_str(waktu_str: object) -> str:
    total = parse_waktu_menit(waktu_str)
    return f"{total // 60:02d}:{total % 60:02d}"


def format_durasi(menit: int) -> str:
    if menit <= 0:
        return "0 menit"
    jam = menit // 60
    sisa = menit % 60
    if jam > 0 and sisa > 0:
        return f"{jam} jam {sisa} menit"
    if jam > 0:
        return f"{jam} jam"
    return f"{sisa} menit"


def normalize_single_line(text: object) -> str:
    if not isinstance(text, str):
        return ""
    return " ".join(text.strip().split())


def normalize_matkul_base(matkul: str) -> str:
    cleaned = re.sub(
        r"\s*\((islam|kristen|katolik|hindu|buddha|konghucu)\)\s*$",
        "",
        normalize_single_line(matkul),
        flags=re.IGNORECASE,
    )
    return cleaned.lower()


def get_parallel_group_key(item: dict) -> tuple[str, str, str, str, str]:
    return (
        normalize_single_line(item.get("kode", "")).upper(),
        normalize_matkul_base(item.get("matkul", "")),
        normalize_single_line(item.get("hari", "")),
        normalize_single_line(item.get("mulai", "")),
        normalize_single_line(item.get("selesai", "")),
    )


def hitung_total_sks(items: list[dict]) -> int:
    seen_parallel_agamas: dict[tuple[str, str, str, str, str], set[str]] = {}
    total = 0

    for it in items:
        if not isinstance(it, dict):
            continue
        raw_sks = it.get("sks", 0)
        if isinstance(raw_sks, bool):
            continue
        try:
            sks_val = int(raw_sks)
        except (TypeError, ValueError):
            continue
        if sks_val <= 0:
            continue

        agama = normalize_single_line(it.get("agama", "Umum")) or "Umum"
        if agama != "Umum" and agama in AGAMA_PARALLEL_GROUPS:
            group_key = get_parallel_group_key(it)
            seen_for_group = seen_parallel_agamas.setdefault(group_key, set())
            if agama not in seen_for_group:
                seen_for_group.add(agama)
                if len(seen_for_group) == 1:
                    total += sks_val
            else:
                total += sks_val
        else:
            total += sks_val

    return total


def generate_next_course_number(
    existing_items: list[dict],
    kode: str = "",
    matkul: str = "",
    hari: str = "",
    mulai: str = "",
    selesai: str = "",
    agama: str = "Umum",
    exclude_id: str | None = None,
) -> str:
    cand_group = (
        normalize_single_line(kode).upper(),
        normalize_matkul_base(matkul),
        normalize_single_line(hari),
        normalize_single_line(mulai),
        normalize_single_line(selesai),
    )

    max_no = 0
    for it in existing_items:
        if not isinstance(it, dict):
            continue
        if exclude_id and it.get("id") == exclude_id:
            continue
        raw_no = str(it.get("no", "")).strip()
        if raw_no.isdigit():
            max_no = max(max_no, int(raw_no))

        other_agama = normalize_single_line(it.get("agama", "Umum")) or "Umum"
        if (
            agama != "Umum"
            and other_agama != "Umum"
            and agama != other_agama
            and get_parallel_group_key(it) == cand_group
            and raw_no.isdigit()
            and int(raw_no) > 0
        ):
            return raw_no

    return str(max_no + 1)


def validate_and_sanitize_record(
    raw: object,
    seen_ids: set[str],
    used_nos: set[str],
    parallel_no_map: dict[tuple[str, str, str, str, str], tuple[str, set[str]]],
    fallback_idx: int = 0,
) -> tuple[dict | None, str | None]:
    if not isinstance(raw, dict):
        return None, "Record bukan objek dictionary JSON."

    for k in ("kode", "matkul", "sks", "hari", "mulai", "selesai"):
        if k not in raw:
            return None, f"Field wajib '{k}' tidak ditemukan."

    kode = normalize_single_line(raw.get("kode")).upper()
    matkul = normalize_single_line(raw.get("matkul"))
    if not kode or not matkul:
        return None, "Kode MK dan Nama Mata Kuliah tidak boleh kosong."

    raw_sks = raw.get("sks")
    if isinstance(raw_sks, bool):
        return None, "Nilai SKS tidak boleh bertipe boolean."
    try:
        sks = int(raw_sks)
    except (TypeError, ValueError):
        return None, f"Nilai SKS tidak valid: {raw_sks!r}."
    if not (MIN_SKS <= sks <= MAX_SKS):
        return None, f"Nilai SKS ({sks}) di luar rentang {MIN_SKS}..{MAX_SKS}."

    hari = normalize_single_line(raw.get("hari")).capitalize()
    if hari not in HARI_LIST:
        return None, f"Hari tidak valid: {raw.get('hari')!r}."

    try:
        mulai = format_waktu_str(raw.get("mulai"))
        selesai = format_waktu_str(raw.get("selesai"))
        m_start = parse_waktu_menit(mulai)
        m_end = parse_waktu_menit(selesai)
    except ValueError as err:
        return None, f"Waktu tidak valid: {err}"

    if m_end <= m_start:
        return None, f"Jam selesai ({selesai}) harus setelah jam mulai ({mulai})."

    ruang = normalize_single_line(raw.get("ruang")) or "-"
    dosen = normalize_single_line(raw.get("dosen")) or "-"
    catatan = normalize_single_line(raw.get("catatan"))

    raw_agama = normalize_single_line(raw.get("agama")).capitalize() or "Umum"
    agama = raw_agama if raw_agama in AGAMA_CHOICES else "Umum"

    default_palette_color = PALET_WARNA_MATKUL[fallback_idx % len(PALET_WARNA_MATKUL)]
    warna = normalize_hex_color(raw.get("warna"), fallback=default_palette_color)

    raw_id = normalize_single_line(raw.get("id"))
    if not raw_id or raw_id in seen_ids:
        rec_id = f"mk-{uuid.uuid4().hex[:8]}"
        while rec_id in seen_ids:
            rec_id = f"mk-{uuid.uuid4().hex[:8]}"
    else:
        rec_id = raw_id
    seen_ids.add(rec_id)

    raw_no = normalize_single_line(str(raw.get("no", "")))
    group_key = (kode, normalize_matkul_base(matkul), hari, mulai, selesai)
    assigned_no: str | None = None

    if agama != "Umum" and group_key in parallel_no_map:
        shared_no, seen_agamas = parallel_no_map[group_key]
        if agama not in seen_agamas:
            seen_agamas.add(agama)
            assigned_no = shared_no

    if assigned_no is None:
        if raw_no.isdigit() and int(raw_no) > 0 and raw_no not in used_nos:
            assigned_no = str(int(raw_no))
        else:
            next_num = 1
            while str(next_num) in used_nos:
                next_num += 1
            assigned_no = str(next_num)
        used_nos.add(assigned_no)
        if agama != "Umum" and group_key not in parallel_no_map:
            parallel_no_map[group_key] = (assigned_no, {agama})

    return {
        "id": rec_id,
        "no": assigned_no,
        "kode": kode,
        "matkul": matkul,
        "sks": sks,
        "hari": hari,
        "mulai": mulai,
        "selesai": selesai,
        "ruang": ruang,
        "dosen": dosen,
        "agama": agama,
        "warna": warna,
        "catatan": catatan,
    }, None


def validate_record_list(raw_list: list) -> tuple[list[dict], list[str]]:
    valid_items: list[dict] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()
    used_nos: set[str] = set()
    parallel_no_map: dict[tuple[str, str, str, str, str], tuple[str, set[str]]] = {}

    for idx, entry in enumerate(raw_list):
        clean_rec, err = validate_and_sanitize_record(
            entry,
            seen_ids=seen_ids,
            used_nos=used_nos,
            parallel_no_map=parallel_no_map,
            fallback_idx=idx,
        )
        if clean_rec is not None:
            valid_items.append(clean_rec)
        else:
            warnings.append(f"Baris #{idx + 1}: {err}")

    return valid_items, warnings


def parse_uploaded_json(raw_bytes: bytes) -> tuple[list[dict] | None, str | None, list[str]]:
    """Memvalidasi dan memigrasi file JSON unggahan pengguna."""
    try:
        payload = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        return None, f"File JSON rusak atau tidak dapat dibaca: {err}", []

    if isinstance(payload, dict) and isinstance(payload.get("jadwal"), list):
        valid_items, warnings = validate_record_list(payload["jadwal"])
        if len(payload["jadwal"]) > 0 and len(valid_items) == 0:
            return None, "Tidak ada satu pun record jadwal yang valid di dalam file JSON.", warnings
        return valid_items, None, warnings

    if isinstance(payload, list):
        valid_items, warnings = validate_record_list(payload)
        if len(payload) > 0 and len(valid_items) == 0:
            return None, "Format list JSON tidak memiliki record jadwal yang valid.", warnings
        return valid_items, None, warnings

    return None, "Struktur JSON tidak dikenali (harus berisi objek dengan key 'jadwal' atau list).", []


# =====================================================================
# EKSPOR DATA (JSON, CSV, HTML SIAP CETAK)
# =====================================================================


def build_export_json(items: list[dict], filter_agama: str) -> str:
    now_wib = datetime.datetime.now(WIB_TZ)
    payload = {
        "versi": SCHEMA_VERSION,
        "diperbarui": now_wib.isoformat(timespec="seconds"),
        "konfigurasi": {
            "tema": "dark",
            "filter_agama": filter_agama,
            "view_mode": "grid",
        },
        "jadwal": items,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def build_export_csv(items: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["No", "Kode MK", "Mata Kuliah", "SKS", "Hari", "Jam Mulai", "Jam Selesai", "Ruang", "Dosen", "Catatan"]
    )
    for mk in items:
        writer.writerow([
            mk.get("no", ""),
            mk["kode"],
            mk["matkul"],
            mk["sks"],
            mk["hari"],
            mk["mulai"],
            mk["selesai"],
            mk["ruang"],
            mk["dosen"],
            mk.get("catatan", ""),
        ])
    return buf.getvalue().encode("utf-8-sig")


def build_export_html(items: list[dict], agama_label: str) -> str:
    total_sks = hitung_total_sks(items)
    now_wib = datetime.datetime.now(WIB_TZ)

    rows_html = []
    for idx, mk in enumerate(items, start=1):
        safe_color = normalize_hex_color(mk.get("warna"), fallback="#3B82F6")
        catatan_html = (
            f"<br><small style='color:#64748b;'>Catatan: {html.escape(mk['catatan'])}</small>"
            if mk.get("catatan")
            else ""
        )
        rows_html.append(f"""
        <tr>
            <td style="text-align:center;">{html.escape(str(mk.get('no', idx)))}</td>
            <td style="font-weight:600;">{html.escape(mk['kode'])}</td>
            <td>
                <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{safe_color};margin-right:6px;"></span>
                <strong>{html.escape(mk['matkul'])}</strong>
                {catatan_html}
            </td>
            <td style="text-align:center;">{int(mk['sks'])}</td>
            <td style="text-align:center;font-weight:600;">{html.escape(mk['hari'])}</td>
            <td style="text-align:center;">{html.escape(mk['mulai'])} - {html.escape(mk['selesai'])}</td>
            <td style="text-align:center;"><strong>{html.escape(mk['ruang'])}</strong></td>
            <td>{html.escape(mk['dosen'])}</td>
        </tr>
        """)

    empty_row_html = (
        '<tr><td colspan="8" style="text-align:center;color:#64748b;padding:24px;">'
        "Tidak ada jadwal kuliah pada filter aktif.</td></tr>"
        if not rows_html
        else "".join(rows_html)
    )

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>JaKM — Jadwal Kuliah Mingguan Semester I Kelas A</title>
<style>
    body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: #f8fafc; color: #0f172a; margin: 32px; }}
    .container {{ max-width: 1050px; margin: auto; background: #ffffff; padding: 28px 32px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.06); }}
    .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #e2e8f0; padding-bottom: 16px; margin-bottom: 20px; }}
    h1 {{ margin: 0; font-size: 22px; color: #1e293b; }}
    .sub {{ color: #64748b; font-size: 13px; margin-top: 4px; }}
    .badge {{ background: #2563eb; color: #fff; padding: 6px 14px; border-radius: 8px; font-weight: 700; font-size: 14px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; }}
    th {{ background: #1e293b; color: #ffffff; padding: 11px 10px; text-align: left; }}
    td {{ padding: 10px; border-bottom: 1px solid #e2e8f0; vertical-align: middle; }}
    tr:nth-child(even) {{ background: #f8fafc; }}
    .footer {{ margin-top: 18px; display: flex; justify-content: space-between; font-size: 12.5px; color: #64748b; }}
    @media print {{ body {{ margin: 0; background: #fff; }} .container {{ box-shadow: none; padding: 0; }} .no-print {{ display: none; }} }}
</style>
</head>
<body>
<div class="container">
    <div class="header">
        <div>
            <h1>JaKM — Jadwal Kuliah Mingguan</h1>
            <div class="sub">Semester I Kelas A • Filter Kelas Agama: <strong>{html.escape(agama_label)}</strong></div>
        </div>
        <div>
            <span class="badge">Total: {total_sks} SKS</span>
            <button class="no-print" onclick="window.print()" style="margin-left:10px;padding:7px 14px;border:none;border-radius:8px;background:#0f172a;color:#fff;cursor:pointer;font-weight:600;">🖨️ Cetak / Simpan PDF</button>
        </div>
    </div>
    <table>
        <thead>
            <tr>
                <th style="text-align:center;width:45px;">No</th>
                <th style="width:85px;">Kode</th>
                <th>Mata Kuliah</th>
                <th style="text-align:center;width:50px;">SKS</th>
                <th style="text-align:center;width:80px;">Hari</th>
                <th style="text-align:center;width:115px;">Waktu</th>
                <th style="text-align:center;width:75px;">Ruang</th>
                <th>Dosen Pengampu</th>
            </tr>
        </thead>
        <tbody>
            {empty_row_html}
        </tbody>
    </table>
    <div class="footer">
        <span>Dibuat otomatis oleh aplikasi <strong>JaKM</strong></span>
        <span>Dicetak pada: {now_wib.strftime('%d-%m-%Y %H:%M WIB')}</span>
    </div>
</div>
</body>
</html>"""


# =====================================================================
# STATE MANAGEMENT & ANTARMUKA STREAMLIT
# =====================================================================


def init_session_state() -> None:
    if "jadwal_list" not in st.session_state:
        valid_default, _ = validate_record_list([dict(x) for x in DEFAULT_JADWAL])
        st.session_state.jadwal_list = valid_default
    if "editing_id" not in st.session_state:
        st.session_state.editing_id = None
    if "show_add_form" not in st.session_state:
        st.session_state.show_add_form = False
    if "pending_conflict" not in st.session_state:
        st.session_state.pending_conflict = None
    if "confirm_delete_id" not in st.session_state:
        st.session_state.confirm_delete_id = None
    if "confirm_reset" not in st.session_state:
        st.session_state.confirm_reset = False
    if "last_uploaded_sig" not in st.session_state:
        st.session_state.last_uploaded_sig = None
    if "flash_msg" not in st.session_state:
        st.session_state.flash_msg = None


def get_available_agama_filters(items: list[dict]) -> list[str]:
    base = ["Islam", "Kristen"]
    for item in items:
        ag = normalize_single_line(item.get("agama", "Umum"))
        if ag and ag != "Umum" and ag not in base:
            base.append(ag)
    base.append("Semua")
    return base


def filter_and_sort_jadwal(items: list[dict], agama: str, hari: str, keyword: str) -> list[dict]:
    kw = keyword.strip().lower()
    hasil = []
    for item in items:
        item_agama = item.get("agama", "Umum")
        if agama != "Semua" and item_agama != "Umum" and item_agama != agama:
            continue
        if hari != "Semua Hari" and item["hari"] != hari:
            continue
        if kw:
            gabungan = (
                f"{item.get('no', '')} {item['kode']} {item['matkul']} {item['dosen']} "
                f"{item['ruang']} {item['hari']} {item.get('catatan', '')}"
            ).lower()
            if kw not in gabungan:
                continue
        hasil.append(item)

    hasil.sort(
        key=lambda x: (
            HARI_LIST.index(x["hari"]) if x["hari"] in HARI_LIST else 99,
            parse_waktu_menit(x["mulai"]),
            str(x.get("no", "")),
        )
    )
    return hasil


def render_live_banner(filtered_items: list[dict]) -> None:
    now_wib = datetime.datetime.now(WIB_TZ)
    hari_ini = HARI_MAP_PYTHON.get(now_wib.weekday(), "")
    menit_sekarang = now_wib.hour * 60 + now_wib.minute
    jadwal_hari_ini = [x for x in filtered_items if x["hari"] == hari_ini]

    sedang_berlangsung = None
    berikutnya_hari_ini = None

    for mk in jadwal_hari_ini:
        m_start = parse_waktu_menit(mk["mulai"])
        m_end = parse_waktu_menit(mk["selesai"])
        if m_start <= menit_sekarang < m_end:
            sedang_berlangsung = (mk, m_end - menit_sekarang)
            break
        if m_start > menit_sekarang and berikutnya_hari_ini is None:
            berikutnya_hari_ini = (mk, m_start - menit_sekarang)

    if sedang_berlangsung:
        mk, sisa = sedang_berlangsung
        st.success(
            f"🟢 **SEDANG BERLANGSUNG:** {mk['matkul']} (`{mk['kode']}`) • Ruang **{mk['ruang']}** • Sisa **{format_durasi(sisa)}**"
        )
    elif berikutnya_hari_ini:
        mk, menuju = berikutnya_hari_ini
        st.info(
            f"⏳ **KULIAH BERIKUTNYA HARI INI ({hari_ini}):** {mk['matkul']} pukul **{mk['mulai']} - {mk['selesai']}** "
            f"di **{mk['ruang']}** (dalam {format_durasi(menuju)})"
        )
    else:
        if jadwal_hari_ini:
            st.caption(
                f"✅ Seluruh perkuliahan hari **{hari_ini}** telah selesai ({now_wib.strftime('%H:%M WIB')}). "
                "Cek jadwal hari berikutnya untuk persiapan materi."
            )
        else:
            st.caption(f"☕ Hari **{hari_ini}** ({now_wib.strftime('%d-%m-%Y • %H:%M WIB')}): Tidak ada jadwal perkuliahan tatap muka.")


def save_record_to_state(new_rec: dict, is_edit: bool) -> None:
    if is_edit:
        for idx, existing in enumerate(st.session_state.jadwal_list):
            if existing["id"] == new_rec["id"]:
                st.session_state.jadwal_list[idx] = new_rec
                break
        st.session_state.flash_msg = ("success", f"Jadwal **{new_rec['matkul']}** berhasil diperbarui.")
    else:
        st.session_state.jadwal_list.append(new_rec)
        st.session_state.flash_msg = ("success", f"Jadwal **{new_rec['matkul']}** berhasil ditambahkan.")

    st.session_state.editing_id = None
    st.session_state.show_add_form = False
    st.session_state.pending_conflict = None


def render_course_editor(edit_item: dict | None) -> None:
    is_edit = edit_item is not None
    form_title = f"✏️ Edit Mata Kuliah: {edit_item['matkul']}" if is_edit else "➕ Tambah Mata Kuliah Baru"
    default_col = PALET_WARNA_MATKUL[len(st.session_state.jadwal_list) % len(PALET_WARNA_MATKUL)]

    with st.container(border=True):
        st.subheader(form_title)
        with st.form(key=f"course_form_{edit_item['id'] if is_edit else 'new'}", clear_on_submit=False):
            c1, c2, c3 = st.columns([1.2, 2.4, 0.8])
            kode_in = c1.text_input("Kode MK *", value=edit_item["kode"] if is_edit else "", placeholder="Contoh: IF-1012")
            matkul_in = c2.text_input("Nama Mata Kuliah *", value=edit_item["matkul"] if is_edit else "", placeholder="Contoh: Struktur Data")
            initial_sks = (
                int(edit_item["sks"])
                if (is_edit and MIN_SKS <= int(edit_item.get("sks", 2)) <= MAX_SKS)
                else 2
            )
            sks_in = c3.number_input("SKS *", min_value=MIN_SKS, max_value=MAX_SKS, value=initial_sks, step=1)

            c4, c5, c6, c7 = st.columns([1.2, 1.2, 1.0, 1.0])
            default_hari_idx = HARI_LIST.index(edit_item["hari"]) if (is_edit and edit_item["hari"] in HARI_LIST) else 0
            hari_in = c4.selectbox("Hari *", options=HARI_LIST, index=default_hari_idx)

            default_agama = edit_item.get("agama", "Umum") if is_edit else "Umum"
            if default_agama not in AGAMA_CHOICES:
                default_agama = "Umum"
            agama_in = c5.selectbox("Kelompok Kelas", options=AGAMA_CHOICES, index=AGAMA_CHOICES.index(default_agama))

            mulai_in = c6.text_input("Jam Mulai (HH:MM) *", value=edit_item["mulai"] if is_edit else "08:30")
            selesai_in = c7.text_input("Jam Selesai (HH:MM) *", value=edit_item["selesai"] if is_edit else "10:10")

            c8, c9, c10 = st.columns([1.0, 2.2, 0.7])
            ruang_in = c8.text_input("Ruang / Lab", value=edit_item["ruang"] if is_edit else "B-44")
            dosen_in = c9.text_input("Dosen Pengampu", value=edit_item["dosen"] if is_edit else "")
            warna_in = c10.color_picker(
                "Warna Kartu",
                value=normalize_hex_color(edit_item.get("warna") if is_edit else None, fallback=default_col),
            )

            catatan_in = st.text_input(
                "Catatan / Tugas (Opsional)",
                value=edit_item.get("catatan", "") if is_edit else "",
                placeholder="Contoh: Praktikum di Lab 1 / Bawa laptop",
            )

            b_save, b_cancel, _ = st.columns([1.2, 1.0, 3.8])
            submitted = b_save.form_submit_button("💾 Simpan Jadwal", type="primary", use_container_width=True)
            cancelled = b_cancel.form_submit_button("Batal", use_container_width=True)

        if cancelled:
            st.session_state.editing_id = None
            st.session_state.show_add_form = False
            st.session_state.pending_conflict = None
            st.rerun()

        if submitted:
            kode = normalize_single_line(kode_in).upper()
            matkul = normalize_single_line(matkul_in)
            hari = normalize_single_line(hari_in)
            agama = normalize_single_line(agama_in) or "Umum"
            ruang = normalize_single_line(ruang_in) or "-"
            dosen = normalize_single_line(dosen_in) or "-"
            catatan = normalize_single_line(catatan_in)

            if not kode or not matkul:
                st.error("Kode MK dan Nama Mata Kuliah wajib diisi.")
                return

            if hari not in HARI_LIST or agama not in AGAMA_CHOICES:
                st.error("Pilihan hari atau kelompok kelas tidak valid.")
                return

            try:
                sks = int(sks_in)
                if not (MIN_SKS <= sks <= MAX_SKS):
                    raise ValueError
            except (TypeError, ValueError):
                st.error(f"Nilai SKS harus berada di antara {MIN_SKS} sampai {MAX_SKS}.")
                return

            try:
                mulai = format_waktu_str(mulai_in)
                selesai = format_waktu_str(selesai_in)
                m_start = parse_waktu_menit(mulai)
                m_end = parse_waktu_menit(selesai)
            except ValueError as err:
                st.error(f"Format waktu salah: {err}")
                return

            if m_end <= m_start:
                st.error("Jam selesai harus lebih akhir daripada jam mulai.")
                return

            if not is_valid_hex_color(warna_in):
                st.error("Warna kartu harus berupa hexadecimal valid (contoh: #3B82F6).")
                return
            warna_bersih = normalize_hex_color(warna_in)

            current_id = edit_item["id"] if is_edit else None
            existing_items = st.session_state.jadwal_list

            # Cek bentrok waktu pada hari yang sama
            bentrok_list = []
            for other in existing_items:
                if other.get("id") == current_id:
                    continue
                if other.get("hari") != hari:
                    continue
                other_agama = other.get("agama", "Umum")
                if agama != "Umum" and other_agama != "Umum" and agama != other_agama:
                    continue
                o_start = parse_waktu_menit(other["mulai"])
                o_end = parse_waktu_menit(other["selesai"])
                if m_start < o_end and m_end > o_start:
                    bentrok_list.append(
                        f"• **{other['matkul']}** ({other['mulai']} - {other['selesai']}, Ruang {other['ruang']})"
                    )

            existing_ids = {x.get("id") for x in existing_items if x.get("id") != current_id}
            if current_id and current_id not in existing_ids:
                final_id = current_id
            else:
                final_id = f"mk-{uuid.uuid4().hex[:8]}"
                while final_id in existing_ids:
                    final_id = f"mk-{uuid.uuid4().hex[:8]}"

            existing_nos = {str(x.get("no", "")).strip() for x in existing_items if x.get("id") != current_id}
            if is_edit and str(edit_item.get("no", "")).strip().isdigit():
                old_no = str(int(str(edit_item["no"]).strip()))
                is_parallel_shared = agama != "Umum" and any(
                    x.get("id") != current_id
                    and str(x.get("no", "")).strip() == old_no
                    and x.get("agama", "Umum") not in ("Umum", agama)
                    and get_parallel_group_key(x) == (kode, normalize_matkul_base(matkul), hari, mulai, selesai)
                    for x in existing_items
                )
                if old_no not in existing_nos or is_parallel_shared:
                    final_no = old_no
                else:
                    final_no = generate_next_course_number(
                        existing_items,
                        kode=kode,
                        matkul=matkul,
                        hari=hari,
                        mulai=mulai,
                        selesai=selesai,
                        agama=agama,
                        exclude_id=current_id,
                    )
            else:
                final_no = generate_next_course_number(
                    existing_items,
                    kode=kode,
                    matkul=matkul,
                    hari=hari,
                    mulai=mulai,
                    selesai=selesai,
                    agama=agama,
                    exclude_id=current_id,
                )

            candidate_rec = {
                "id": final_id,
                "no": final_no,
                "kode": kode,
                "matkul": matkul,
                "sks": sks,
                "hari": hari,
                "mulai": mulai,
                "selesai": selesai,
                "ruang": ruang,
                "dosen": dosen,
                "agama": agama,
                "warna": warna_bersih,
                "catatan": catatan,
            }

            if bentrok_list:
                st.session_state.pending_conflict = {
                    "record": candidate_rec,
                    "conflicts": bentrok_list,
                    "is_edit": is_edit,
                }
                st.rerun()
            else:
                save_record_to_state(candidate_rec, is_edit=is_edit)
                st.rerun()

        # Konfirmasi jika terdeteksi jadwal bentrok
        if st.session_state.pending_conflict:
            pc = st.session_state.pending_conflict
            st.warning(
                f"⚠️ **Peringatan Jadwal Bentrok!** Hari **{pc['record']['hari']}** "
                f"({pc['record']['mulai']} - {pc['record']['selesai']}) bertabrakan dengan:\n\n"
                + "\n".join(pc["conflicts"])
            )
            col_force, col_abort, _ = st.columns([1.6, 1.0, 3.4])
            if col_force.button("⚠️ Tetap Simpan Meski Bentrok", type="primary", use_container_width=True):
                save_record_to_state(pc["record"], is_edit=pc["is_edit"])
                st.rerun()
            if col_abort.button("Batalkan Penyimpanan", use_container_width=True):
                st.session_state.pending_conflict = None
                st.rerun()


def render_weekly_board(filtered_items: list[dict], filter_hari: str) -> None:
    now_wib = datetime.datetime.now(WIB_TZ)
    hari_sekarang = HARI_MAP_PYTHON.get(now_wib.weekday(), "")
    days_to_show = HARI_LIST if filter_hari == "Semua Hari" else [filter_hari]

    cols = st.columns(len(days_to_show))
    for col_idx, hari in enumerate(days_to_show):
        with cols[col_idx]:
            is_today = hari == hari_sekarang
            day_items = [x for x in filtered_items if x["hari"] == hari]
            sks_hari = hitung_total_sks(day_items)

            header_badge = f"🔵 **{hari.upper()} • HARI INI**" if is_today else f"**{hari.upper()}**"
            sks_badge = f"`{sks_hari} SKS`" if sks_hari > 0 else "`Libur`"
            st.markdown(f"{header_badge} — {sks_badge}")

            if not day_items:
                with st.container(border=True):
                    st.caption("Tidak ada jadwal kuliah (Hari Kosong / Mandiri)")
                continue

            for idx_item, mk in enumerate(day_items):
                if idx_item > 0:
                    prev_end = parse_waktu_menit(day_items[idx_item - 1]["selesai"])
                    curr_start = parse_waktu_menit(mk["mulai"])
                    gap = curr_start - prev_end
                    if gap > 0:
                        st.caption(f"☕ Jeda Istirahat ({format_durasi(gap)})")

                safe_color = normalize_hex_color(mk.get("warna"), fallback="#3B82F6")
                note_block = (
                    f"<div style='margin-top:6px;padding:4px 8px;border-radius:6px;"
                    f"background:rgba(245,158,11,0.14);color:#d97706;font-size:12px;'>"
                    f"📝 {html.escape(mk['catatan'])}</div>"
                    if mk.get("catatan")
                    else ""
                )
                room_color = "#10B981" if "Lab" in mk["ruang"] else "inherit"

                st.markdown(
                    f"""
                    <div style="border:1px solid rgba(148,163,184,0.28);border-left:5px solid {safe_color};
                                border-radius:10px;padding:10px 12px;margin-bottom:6px;
                                background:rgba(30,41,59,0.35);">
                        <div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;">
                            <span style="font-weight:700;color:{safe_color};">🕒 {html.escape(mk['mulai'])} - {html.escape(mk['selesai'])}</span>
                            <span style="opacity:0.75;font-weight:600;">#{html.escape(str(mk.get('no', '-')))} • {html.escape(mk['kode'])} • {int(mk['sks'])} SKS</span>
                        </div>
                        <div style="font-weight:700;font-size:14.5px;margin:5px 0 3px 0;">{html.escape(mk['matkul'])}</div>
                        <div style="font-size:12.5px;font-weight:600;color:{room_color};">📍 Ruang: {html.escape(mk['ruang'])}</div>
                        <div style="font-size:12px;opacity:0.8;margin-top:2px;">👤 {html.escape(mk['dosen'])}</div>
                        {note_block}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                btn_e, btn_d = st.columns(2)
                if btn_e.button("✏️ Edit", key=f"card_edit_{mk['id']}", use_container_width=True):
                    st.session_state.editing_id = mk["id"]
                    st.session_state.show_add_form = False
                    st.session_state.pending_conflict = None
                    st.rerun()
                if btn_d.button("🗑️ Hapus", key=f"card_del_{mk['id']}", use_container_width=True):
                    st.session_state.confirm_delete_id = mk["id"]
                    st.rerun()


def render_table_view(filtered_items: list[dict]) -> None:
    if not filtered_items:
        st.info("Tidak ada mata kuliah yang sesuai dengan filter saat ini.")
        return

    table_rows = [
        {
            "No": mk.get("no", "-"),
            "Kode MK": mk["kode"],
            "Mata Kuliah": mk["matkul"],
            "SKS": int(mk["sks"]),
            "Hari": mk["hari"],
            "Waktu": f"{mk['mulai']} - {mk['selesai']}",
            "Ruang": mk["ruang"],
            "Dosen Pengampu": mk["dosen"],
            "Catatan": mk.get("catatan", ""),
        }
        for mk in filtered_items
    ]
    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    st.markdown("**Aksi Cepat pada Baris Jadwal:**")
    option_map = {
        f"#{mk.get('no', '-')} | {mk['hari']} ({mk['mulai']}-{mk['selesai']}) — {mk['matkul']} [{mk['kode']}]": mk["id"]
        for mk in filtered_items
    }
    selected_label = st.selectbox("Pilih Mata Kuliah", options=list(option_map.keys()), label_visibility="collapsed")
    selected_id = option_map[selected_label]

    col_e, col_d, _ = st.columns([1.1, 1.1, 4.8])
    if col_e.button("✏️ Edit Terpilih", key="tbl_edit_btn", use_container_width=True):
        st.session_state.editing_id = selected_id
        st.session_state.show_add_form = False
        st.session_state.pending_conflict = None
        st.rerun()
    if col_d.button("🗑️ Hapus Terpilih", key="tbl_del_btn", use_container_width=True):
        st.session_state.confirm_delete_id = selected_id
        st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="JaKM — Jadwal Kuliah Mingguan Interaktif",
        page_icon="📅",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    init_session_state()

    # -------------------- SIDEBAR: PENYIMPANAN JSON & EKSPOR --------------------
    with st.sidebar:
        st.markdown("## 📅 JaKM")
        st.caption("Jadwal Kuliah Mingguan • Semester I Kelas A")
        st.divider()

        st.markdown("### 💾 Simpan & Pulihkan (JSON)")
        st.caption(
            "Di Streamlit Cloud, perubahan tersimpan di sesi browser. "
            "Unduh file JSON untuk menyimpan permanen atau sinkron dengan JaKM Desktop."
        )

        agama_current = st.session_state.get("filter_agama_widget", "Islam")
        json_str = build_export_json(st.session_state.jadwal_list, filter_agama=agama_current)
        st.download_button(
            label="⬇️ Unduh Backup JSON",
            data=json_str.encode("utf-8"),
            file_name="jakm_jadwal.json",
            mime="application/json",
            use_container_width=True,
        )

        uploaded = st.file_uploader(
            "⬆️ Muat File JSON (JaKM)",
            type=["json"],
            help="Mendukung file jakm_jadwal.json dari versi Web maupun Desktop.",
        )
        if uploaded is not None:
            sig = (uploaded.name, uploaded.size, getattr(uploaded, "file_id", uploaded.name))
            if sig != st.session_state.last_uploaded_sig:
                st.session_state.last_uploaded_sig = sig
                parsed_items, err_msg, warn_list = parse_uploaded_json(uploaded.getvalue())
                if err_msg:
                    st.error(err_msg)
                elif parsed_items is not None:
                    st.session_state.jadwal_list = parsed_items
                    st.session_state.editing_id = None
                    st.session_state.show_add_form = False
                    st.session_state.pending_conflict = None
                    msg = f"Berhasil memuat **{len(parsed_items)}** mata kuliah dari `{uploaded.name}`."
                    if warn_list:
                        msg += f" ({len(warn_list)} baris tidak valid dilewati.)"
                    st.session_state.flash_msg = ("success", msg)
                    st.rerun()

        st.divider()
        st.markdown("### 📤 Ekspor Jadwal")

        filtered_preview = filter_and_sort_jadwal(
            st.session_state.jadwal_list,
            agama=agama_current,
            hari=st.session_state.get("filter_hari_widget", "Semua Hari"),
            keyword=st.session_state.get("search_widget", ""),
        )

        st.download_button(
            label="🖨️ Unduh HTML Siap Cetak / PDF",
            data=build_export_html(filtered_preview, agama_label=agama_current).encode("utf-8"),
            file_name="JaKM_Jadwal_Kuliah_Mingguan.html",
            mime="text/html",
            use_container_width=True,
        )
        st.download_button(
            label="📊 Unduh Spreadsheet CSV",
            data=build_export_csv(filtered_preview),
            file_name="JaKM_Jadwal_Semester_1_Kelas_A.csv",
            mime="text/csv",
            use_container_width=True,
        )

        st.divider()
        if st.button("↺ Reset ke Jadwal Asli", use_container_width=True):
            st.session_state.confirm_reset = True

        if st.session_state.confirm_reset:
            st.warning("Kembalikan seluruh jadwal ke data asli Semester I Kelas A?")
            r_yes, r_no = st.columns(2)
            if r_yes.button("Ya, Reset", type="primary", use_container_width=True):
                valid_default, _ = validate_record_list([dict(x) for x in DEFAULT_JADWAL])
                st.session_state.jadwal_list = valid_default
                st.session_state.editing_id = None
                st.session_state.show_add_form = False
                st.session_state.pending_conflict = None
                st.session_state.confirm_reset = False
                st.session_state.flash_msg = ("info", "Jadwal dikembalikan ke pengaturan asli Semester I Kelas A.")
                st.rerun()
            if r_no.button("Batal", use_container_width=True):
                st.session_state.confirm_reset = False
                st.rerun()

    # -------------------- HEADER & METRIK --------------------
    now_wib = datetime.datetime.now(WIB_TZ)
    hari_now_str = HARI_MAP_PYTHON.get(now_wib.weekday(), "")

    h_left, h_right = st.columns([3.2, 1.8])
    with h_left:
        st.title("📅 JaKM — Jadwal Kuliah Mingguan")
        st.caption(f"Semester I Kelas A • Waktu WIB: {hari_now_str}, {now_wib.strftime('%d-%m-%Y • %H:%M WIB')}")

    # -------------------- FILTER TOOLBAR --------------------
    t1, t2, t3, t4 = st.columns([1.1, 1.2, 1.8, 1.2])
    agama_options = get_available_agama_filters(st.session_state.jadwal_list)
    filter_agama = t1.selectbox("Kelas Agama", options=agama_options, index=0, key="filter_agama_widget")
    filter_hari = t2.selectbox("Filter Hari", options=["Semua Hari"] + HARI_LIST, index=0, key="filter_hari_widget")
    search_kw = t3.text_input("Cari Mata Kuliah / Dosen / Ruang", placeholder="Ketik kata kunci...", key="search_widget")
    with t4:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        if st.button("➕ Tambah Jadwal", type="primary", use_container_width=True):
            st.session_state.show_add_form = not st.session_state.show_add_form
            st.session_state.editing_id = None
            st.session_state.pending_conflict = None
            st.rerun()

    filtered_items = filter_and_sort_jadwal(
        st.session_state.jadwal_list,
        agama=filter_agama,
        hari=filter_hari,
        keyword=search_kw,
    )
    total_sks = hitung_total_sks(filtered_items)
    unique_mk = len({(x["kode"], normalize_matkul_base(x["matkul"])) for x in filtered_items})

    with h_right:
        m1, m2 = st.columns(2)
        m1.metric("Total Beban Studi", f"{total_sks} SKS")
        m2.metric("Mata Kuliah Aktif", f"{unique_mk} MK")

    # -------------------- NOTIFIKASI & KONFIRMASI HAPUS --------------------
    if st.session_state.flash_msg:
        level, msg_text = st.session_state.flash_msg
        if level == "success":
            st.success(msg_text)
        else:
            st.info(msg_text)
        st.session_state.flash_msg = None

    if st.session_state.confirm_delete_id:
        target = next((x for x in st.session_state.jadwal_list if x["id"] == st.session_state.confirm_delete_id), None)
        if target:
            with st.container(border=True):
                st.warning(
                    f"🗑️ Yakin ingin menghapus **{target['matkul']}** "
                    f"({target['hari']}, {target['mulai']} - {target['selesai']})?"
                )
                d_yes, d_no, _ = st.columns([1.2, 1.0, 4.8])
                if d_yes.button("Ya, Hapus Permanen", type="primary", use_container_width=True):
                    st.session_state.jadwal_list = [
                        x for x in st.session_state.jadwal_list if x["id"] != target["id"]
                    ]
                    if st.session_state.editing_id == target["id"]:
                        st.session_state.editing_id = None
                    st.session_state.confirm_delete_id = None
                    st.session_state.flash_msg = ("info", f"Jadwal **{target['matkul']}** telah dihapus.")
                    st.rerun()
                if d_no.button("Batal", use_container_width=True):
                    st.session_state.confirm_delete_id = None
                    st.rerun()
        else:
            st.session_state.confirm_delete_id = None

    # -------------------- LIVE STATUS BANNER --------------------
    render_live_banner(filtered_items)

    # -------------------- FORM TAMBAH / EDIT --------------------
    if st.session_state.editing_id:
        edit_obj = next((x for x in st.session_state.jadwal_list if x["id"] == st.session_state.editing_id), None)
        if edit_obj:
            render_course_editor(edit_obj)
        else:
            st.session_state.editing_id = None
    elif st.session_state.show_add_form:
        render_course_editor(None)

    # -------------------- TAMPILAN UTAMA: PAPAN & TABEL --------------------
    tab_board, tab_table = st.tabs(["📅 Papan Mingguan", "📋 Tabel Lengkap"])
    with tab_board:
        render_weekly_board(filtered_items, filter_hari=filter_hari)
    with tab_table:
        render_table_view(filtered_items)


if __name__ == "__main__":
    main()