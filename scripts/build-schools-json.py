#!/usr/bin/env python3
"""Join the CDE school directory to the metric CSVs.

    npm run build:schools

Inputs:
  data/raw/pubschls.xlsx
  data/csv/freeReducedLunch2526_FRPM_School-Level_Data.csv
  data/csv/censusEnrollment2526_School-Level.csv
  data/csv/dashboardEla2025_School-Level.csv
  data/csv/dashboardMath2025_School-Level.csv
  data/csv/eddata_caaspp_schools.csv  (Ed-Data Comparisons % met/exceeded)
  src/data/schools_sample.json   (graduation, only where the pilot has it)

Output:
  public/data/schools.json

Only Active schools with a real name and numeric lat/lon are included.
District-only rows and closed schools are left out.
"""

import csv
import json
import re
import unicodedata
import zipfile
from collections import defaultdict
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "data/raw/pubschls.xlsx"
FRPM = ROOT / "data/csv/freeReducedLunch2526_FRPM_School-Level_Data.csv"
ENROLLMENT = ROOT / "data/csv/censusEnrollment2526_School-Level.csv"
ELA = ROOT / "data/csv/dashboardEla2025_School-Level.csv"
MATH = ROOT / "data/csv/dashboardMath2025_School-Level.csv"
EDDATA_CAASPP = ROOT / "data/csv/eddata_caaspp_schools.csv"
PILOT = ROOT / "src/data/schools_sample.json"
OUTPUT = ROOT / "public/data/schools.json"

EDDATA_NAME_DISTRICT = re.compile(r"^(.*)\s+\(([^()]*)\)\s*$")

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def cds_from_parts(county, district, school):
    return f"{int(county):02d}{int(district):05d}{int(school):07d}"


def to_int(value):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def to_float(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def to_share_from_percent(value):
    """Ed-Data exports 0–100 percents; map metrics store shares as 0–1."""
    if value is None or str(value).strip() == "" or str(value).strip().upper() == "N/A":
        return None
    number = to_float(value)
    if number is None:
        return None
    if number > 1.0:
        number = number / 100.0
    return round(number, 4)


def normalize_text(value):
    text = unicodedata.normalize("NFKD", (value or "").lower().strip())
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_eddata_school_name(raw_name, district):
    match = EDDATA_NAME_DISTRICT.match((raw_name or "").strip())
    if match:
        return match.group(1).strip(), match.group(2).strip()
    return (raw_name or "").strip(), (district or "").strip()


def load_eddata_caaspp(path):
    """Index Ed-Data CAASPP rows for name+district(+county) joins."""
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))

    by_key = defaultdict(list)
    by_name_county = defaultdict(list)
    by_name = defaultdict(list)

    for row in rows:
        name, district = parse_eddata_school_name(row.get("school_name"), row.get("district"))
        county = (row.get("county") or "").strip()
        record = {
            "name": name,
            "district": district or (row.get("district") or "").strip(),
            "county": county,
            "enrollment": to_int(row.get("enrollment")),
            "caasppElaMetExceededShare": to_share_from_percent(row.get("caaspp_ela_pct_met_exceeded")),
            "caasppMathMetExceededShare": to_share_from_percent(row.get("caaspp_math_pct_met_exceeded")),
        }
        key = (normalize_text(record["name"]), normalize_text(record["district"]), normalize_text(record["county"]))
        by_key[key].append(record)
        by_name_county[(normalize_text(record["name"]), normalize_text(record["county"]))].append(record)
        by_name[normalize_text(record["name"])].append(record)

    return {"by_key": by_key, "by_name_county": by_name_county, "by_name": by_name}


def pick_eddata_match(candidates, enrollment):
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]
    if enrollment is not None:
        exact = [row for row in candidates if row.get("enrollment") == enrollment]
        if len(exact) == 1:
            return exact[0]
    return None


def match_eddata_caaspp(indexes, name, district, county, enrollment):
    key = (normalize_text(name), normalize_text(district), normalize_text(county))
    match = pick_eddata_match(indexes["by_key"].get(key, []), enrollment)
    if match:
        return match

    county_hits = indexes["by_name_county"].get((normalize_text(name), normalize_text(county)), [])
    if len(county_hits) > 1:
        county_hits = [row for row in county_hits if normalize_text(row["district"]) == normalize_text(district)] or county_hits
    match = pick_eddata_match(county_hits, enrollment)
    if match:
        return match

    name_hits = indexes["by_name"].get(normalize_text(name), [])
    if len(name_hits) > 1:
        filtered = [
            row for row in name_hits
            if normalize_text(row["district"]) == normalize_text(district)
            or normalize_text(row["county"]) == normalize_text(county)
        ]
        name_hits = filtered or name_hits
    return pick_eddata_match(name_hits, enrollment)


def load_csv_by_cds(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return {}
    county_key = next(key for key in rows[0] if "County Code" in key)
    by_cds = {}
    for row in rows:
        code = cds_from_parts(row[county_key], row["District Code"], row["School Code"])
        by_cds[code] = row
    return by_cds


def load_directory(path):
    """Read the CDE workbook with the stdlib. Header is the row that starts with CDSCode."""
    with zipfile.ZipFile(path) as workbook:
        shared_root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
        strings = [
            "".join(node.text or "" for node in item.iter(f"{{{NS['m']}}}t"))
            for item in shared_root.findall("m:si", NS)
        ]
        sheet = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))

    def column_index(cell_ref):
        letters = "".join(char for char in cell_ref if char.isalpha())
        index = 0
        for char in letters:
            index = index * 26 + ord(char) - 64
        return index - 1

    def cell_value(cell):
        value = cell.find("m:v", NS)
        if value is None or value.text is None:
            return ""
        if cell.attrib.get("t") == "s":
            return strings[int(value.text)]
        return value.text

    def row_values(row):
        values = {}
        for cell in row.findall("m:c", NS):
            values[column_index(cell.attrib.get("r", "A"))] = cell_value(cell)
        if not values:
            return []
        return [values.get(index, "") for index in range(max(values) + 1)]

    rows = sheet.findall("m:sheetData/m:row", NS)
    header = None
    records = []
    for row in rows:
        values = row_values(row)
        if header is None:
            if values and values[0] == "CDSCode":
                header = values
            continue
        record = {header[index]: values[index] if index < len(values) else "" for index in range(len(header))}
        records.append(record)
    return records


def main():
    directory = load_directory(DIRECTORY)
    frpm = load_csv_by_cds(FRPM)
    enrollment = load_csv_by_cds(ENROLLMENT)
    ela = load_csv_by_cds(ELA)
    math = load_csv_by_cds(MATH)
    eddata = load_eddata_caaspp(EDDATA_CAASPP)
    pilot = {
        row["cds_code"]: row
        for row in json.loads(PILOT.read_text())
    }

    schools = []
    skipped_no_location = 0
    with_eddata = 0
    for row in directory:
        name = (row.get("School") or "").strip()
        if row.get("StatusType") != "Active" or name in ("", "No Data"):
            continue
        lat = to_float(row.get("Latitude"))
        lng = to_float(row.get("Longitude"))
        if lat is None or lng is None:
            skipped_no_location += 1
            continue

        code = str(row["CDSCode"]).zfill(14)
        meal = frpm.get(code, {})
        enrolled = enrollment.get(code, {})
        ela_row = ela.get(code, {})
        math_row = math.get(code, {})
        grad = pilot.get(code, {})
        district = row.get("District") or ""
        county = row.get("County") or ""
        enrollment_k12 = to_int(meal.get("Enrollment  (K-12)")) or to_int(enrolled.get("Total Enrollment"))
        eddata_row = match_eddata_caaspp(eddata, name, district, county, enrollment_k12) or {}
        if eddata_row:
            with_eddata += 1

        schools.append({
            "id": code,
            "name": name,
            "detail": district,
            "county": county,
            "city": row.get("City") or "",
            "coords": [round(lng, 5), round(lat, 5)],
            "schoolType": row.get("SOCType") or None,
            "charter": row.get("Charter") or None,
            "academicYear": meal.get("Academic Year") or enrolled.get("Academic Year"),
            "enrollmentK12": enrollment_k12,
            "frpmEligibleCount": to_int(meal.get("FRPM Count  (K-12)")),
            "frpmEligibleShare": to_float(meal.get("Percent (%)  Eligible FRPM  (K-12)")),
            "socioeconomicallyDisadvantaged": to_int(enrolled.get("Socioeconomically Disadvantaged")),
            "elaDistanceFromStandard": to_float(ela_row.get("Distance from Standard")),
            "elaStudentsTested": to_int(ela_row.get("Students Tested")),
            "elaDashboardColor": ela_row.get("Dashboard Color") or None,
            "mathDistanceFromStandard": to_float(math_row.get("Distance from Standard")),
            "mathStudentsTested": to_int(math_row.get("Students Tested")),
            "mathDashboardColor": math_row.get("Dashboard Color") or None,
            "caasppElaMetExceededShare": eddata_row.get("caasppElaMetExceededShare"),
            "caasppMathMetExceededShare": eddata_row.get("caasppMathMetExceededShare"),
            "gradCombinedShare": grad.get("grad_combined_share"),
            "gradCombinedCount": grad.get("grad_combined_count"),
            "gradCombinedCohort": grad.get("grad_combined_cohort"),
            "gradReportingYear": grad.get("grad_reporting_year"),
        })

    schools.sort(key=lambda school: (school["county"], school["name"], school["id"]))
    with_frpm = sum(school["frpmEligibleShare"] is not None for school in schools)
    with_caaspp = sum(
        school["caasppElaMetExceededShare"] is not None or school["caasppMathMetExceededShare"] is not None
        for school in schools
    )

    output = {
        "meta": {
            "title": "California Public Schools: Does inequality shape education?",
            "description": "Active California public schools with CDE directory coordinates, joined to FRPM, enrollment, Dashboard ELA/Math Distance from Standard, and Ed-Data CAASPP % meeting/exceeding standards where matched.",
            "count": len(schools),
            "withFrpm": with_frpm,
            "withEdDataCaaspp": with_caaspp,
            "skippedActiveWithoutCoordinates": skipped_no_location,
            "scope": "Active California schools with latitude and longitude. Closed schools and district-only rows are excluded.",
            "directoryFile": "data/raw/pubschls.xlsx",
            "directoryDate": "2026-11-22",
            "edDataCaasppFile": "data/csv/eddata_caaspp_schools.csv",
            "edDataCaasppYear": "2025-26",
            "colorMetric": "frpmEligibleShare",
            "colorMetricLabel": "FRPM eligibility (K–12)",
            "updated": date.today().isoformat(),
        },
        "schools": schools,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(output) + "\n")
    print(f"Wrote {len(schools)} schools ({with_frpm} with FRPM, {with_caaspp} with Ed-Data CAASPP) to {OUTPUT.relative_to(ROOT)}")
    print(f"Matched Ed-Data rows onto {with_eddata} directory schools")
    print(f"Skipped {skipped_no_location} active schools with no coordinates")


if __name__ == "__main__":
    main()
