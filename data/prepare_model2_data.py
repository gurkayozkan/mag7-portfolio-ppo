"""Build the weekly point-in-time input table used by BASLANGIC.ipynb."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import time
from zipfile import ZipFile

import numpy as np
import pandas as pd
import requests


SYMBOLS = ["AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "TSLA"]
REVENUE_TAGS = (
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
)
FIRST_WEEK = "2015-01-01"
LAST_WEEK = "2025-12-31"
FORWARD_START = "2026-01-02"
FORWARD_END = "2026-11-06"
SEC_CIKS = {
    "AAPL": 320193, "MSFT": 789019, "AMZN": 1018724, "GOOGL": 1652044,
    "GOOG_legacy": 1288776, "META": 1326801, "NVDA": 1045810, "TSLA": 1318605,
}
VINTAGE_FILES = {"INDPRO": "indpro_vintages.csv", "NFCI": "nfci_vintages.csv"}


def fetch(url, data=None, headers=None):
    method = "GET" if data is None else "POST"
    response = requests.request(method, url, data=data, headers=headers, timeout=45)
    response.raise_for_status()
    return response.content


def download_alfred(raw_dir, series, first_observation, first_vintage="2014-11-01", last_week=LAST_WEEK):
    """Submit the public ALFRED vintage download form."""
    url = f"https://alfred.stlouisfed.org/series/downloaddata?seid={series}"
    html = fetch(url).decode("utf-8")
    options = re.search(r'<select id="form_selected_vintage_dates".*?</select>', html, re.S)
    if options is None:
        raise ValueError(f"Could not find the {series} vintage list.")
    vintages = [
        day for day in re.findall(r'<option value="(\d{4}-\d{2}-\d{2})"', options.group())
        if first_vintage <= day <= last_week
    ]
    if not vintages:
        raise ValueError(f"No {series} vintages for the study dates.")
    last_observation = re.search(r'id="form_obs_end_date"[^>]*value="(\d{4}-\d{2}-\d{2})"', html)
    if last_observation is None:
        raise ValueError(f"Could not read the last observation date for {series}.")
    form = {
        "form[units]": "lin", "form[obs_start_date]": first_observation,
        "form[obs_end_date]": min(last_week, last_observation.group(1)),
        "form[selected_vintage_dates][]": vintages, "form[entered_vintage_dates]": "",
        "form[file_type]": "2", "form[file_format]": "csv", "form[download_data]": "",
    }
    with ZipFile(BytesIO(fetch(url, data=form, headers={"Referer": url}))) as archive:
        names = [name for name in archive.namelist() if name.endswith(".csv")]
        assert len(names) == 1
        payload = archive.read(names[0])
    expected_header = ["observation_date", *[f"{series}_{day.replace('-', '')}" for day in vintages]]
    assert payload.splitlines()[0].decode("utf-8-sig").split(",") == expected_header
    (raw_dir / VINTAGE_FILES[series]).write_bytes(payload)


def download_inputs(raw_dir, forward=False):
    raw_dir.mkdir(parents=True, exist_ok=True)
    if forward:
        download_alfred(raw_dir, "INDPRO", "2024-01-01", "2025-11-01", FORWARD_END)
        download_alfred(raw_dir, "NFCI", "2025-10-01", "2025-11-01", FORWARD_END)
        rate_start, rate_end = "2025-10-01", FORWARD_END
    else:
        download_alfred(raw_dir, "INDPRO", "2013-01-01")
        download_alfred(raw_dir, "NFCI", "2014-10-01")
        rate_start, rate_end = "2014-01-01", LAST_WEEK
    dfii10_url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFII10&cosd={rate_start}&coed={rate_end}"
    (raw_dir / "dfii10.csv").write_bytes(fetch(dfii10_url))
    download_company_facts(raw_dir)


def download_company_facts(raw_dir):
    raw_dir.mkdir(parents=True, exist_ok=True)
    for symbol, cik in SEC_CIKS.items():
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010}.json"
        payload = fetch(url, headers={"User-Agent": "Mag7 Financial Engineering Graduation Project"})
        assert json.loads(payload)["cik"] == cik
        (raw_dir / f"sec_{symbol}.json").write_bytes(payload)
        time.sleep(0.3)


def latest_vintage_values(path, series):
    """Keep the latest observation in each historical publication snapshot."""
    snapshots = pd.read_csv(path, index_col="observation_date", parse_dates=True)
    releases = []
    for column in snapshots:
        prefix, vintage = column.split("_")
        assert prefix == series
        available = pd.to_datetime(vintage, format="%Y%m%d")
        known = snapshots[column].dropna()
        observation_date = known.index[-1]
        assert observation_date < available
        row = {"available": available, f"{series}_observation": observation_date, series: known.iloc[-1]}
        if series == "INDPRO":
            row["INDPRO_year_ago"] = known.loc[observation_date - pd.DateOffset(years=1)]
        releases.append(row)
    return pd.DataFrame(releases)


def read_financial_facts(raw_dir, symbol, tags, last_week):
    """Read company-wide US GAAP facts from periodic SEC filings."""
    files = [raw_dir / f"sec_{symbol}.json"]
    if symbol == "GOOGL":
        # Alphabet succeeded Google Inc. in October 2015.
        files.insert(0, raw_dir / "sec_GOOG_legacy.json")
    rows = []
    for file in files:
        facts = json.loads(file.read_bytes())["facts"]["us-gaap"]
        for rank, tag in enumerate(tags):
            for fact in facts.get(tag, {}).get("units", {}).get("USD", []):
                if fact.get("form") in ("10-K", "10-Q") and fact.get("start"):
                    rows.append({**fact, "tag_rank": rank})
    frame = pd.DataFrame(rows)
    for column in ("start", "end", "filed"):
        frame[column] = pd.to_datetime(frame[column])
    frame["days"] = (frame["end"] - frame["start"]).dt.days + 1
    # Keep completed periods with filings available within the study window.
    return frame.loc[(frame["filed"] <= last_week) & (frame["end"] < frame["filed"])]


def amount_for_span(facts, min_days, max_days, required=True):
    eligible = facts.loc[facts["days"].between(min_days, max_days)]
    if eligible.empty and not required:
        return None
    if eligible.empty:
        raise ValueError(f"No financial fact for span {min_days}–{max_days} days.")
    preferred = eligible.loc[eligible["tag_rank"] == eligible["tag_rank"].min()]
    assert preferred["val"].nunique() == 1, preferred
    return int(preferred["val"].iloc[0])


def quarterly_financial_flow(raw_dir, symbol, tags, last_week=LAST_WEEK):
    """Read first-filed quarterly amounts for an income statement item."""
    facts = read_financial_facts(raw_dir, symbol, tags, last_week)
    reports = []
    for accession, report in facts.groupby("accn"):
        period_end = report["end"].max()
        latest = report.loc[report["end"] == period_end]
        filed = latest["filed"].iloc[0]
        if (filed - period_end).days > 150 or period_end < pd.Timestamp("2012-01-01"):
            continue
        annual = latest["form"].iloc[0] == "10-K"
        reports.append({
            "period_end": period_end, "filed": filed, "accession": accession, "annual": annual,
            "quarter": amount_for_span(latest, 75, 105, required=not annual),
            "full_year": amount_for_span(latest, 350, 380) if annual else None,
            "nine_months": amount_for_span(latest, 255, 300, required=False) if not annual else None,
        })
    history = pd.DataFrame(reports).sort_values(["period_end", "filed", "accession"])
    history = history.drop_duplicates("period_end", keep="first").reset_index(drop=True)
    for i in history.index[history["annual"] & history["quarter"].isna()]:
        if i == 0:
            continue
        prior = history.loc[i - 1]
        assert 75 <= (history.loc[i, "period_end"] - prior["period_end"]).days <= 105, (symbol, prior)
        assert prior["filed"] < history.loc[i, "filed"] and pd.notna(prior["nine_months"]), (symbol, prior)
        history.loc[i, "quarter"] = history.loc[i, "full_year"] - prior["nine_months"]

    # Fiscal quarters are continuous, even for 52/53-week fiscal calendars.
    assert history["period_end"].diff().dropna().dt.days.between(75, 105).all(), symbol
    assert history["filed"].is_monotonic_increasing and history["filed"].is_unique, symbol
    history["ttm"] = history["quarter"].rolling(4).sum()
    history["ttm_year_ago"] = history["ttm"].shift(4)
    return history.dropna(subset=["ttm", "ttm_year_ago"])


def quarterly_revenue(raw_dir, symbol, last_week=LAST_WEEK):
    revenue = quarterly_financial_flow(raw_dir, symbol, REVENUE_TAGS, last_week)
    assert (revenue["quarter"] > 0).all(), symbol
    return revenue


def attach_asof(weeks, releases, date_column, rename):
    """Use releases strictly before the decision date when time is unavailable."""
    releases = releases.sort_values("available")
    assert releases["available"].is_unique
    left = pd.DataFrame({"cutoff": weeks.to_numpy()})
    paired = pd.merge_asof(left, releases, left_on="cutoff", right_on="available", allow_exact_matches=False)
    paired = paired.drop(columns="cutoff").rename(columns={"available": date_column, **rename})
    paired.index = weeks
    assert paired[date_column].notna().all(), date_column
    assert (paired[date_column] < weeks).all(), date_column
    return paired


def build_weekly_inputs(data_dir, raw_dir, first_week=FIRST_WEEK, last_week=LAST_WEEK):
    prices = pd.read_csv(data_dir / "weekly_adjusted_AAPL.csv", parse_dates=["timestamp"])
    weeks = pd.DatetimeIndex(prices["timestamp"], name="date").sort_values()
    weeks = weeks[(weeks >= first_week) & (weeks <= last_week)]
    assert weeks.is_unique

    indpro = latest_vintage_values(raw_dir / VINTAGE_FILES["INDPRO"], "INDPRO")
    nfci = latest_vintage_values(raw_dir / VINTAGE_FILES["NFCI"], "NFCI")
    weekly = attach_asof(weeks, indpro, "INDPRO_vintage", {})
    weekly = weekly.join(attach_asof(weeks, nfci, "NFCI_vintage", {}))

    yield_data = pd.read_csv(raw_dir / "dfii10.csv", parse_dates=["observation_date"]).dropna()
    # H.15 is posted after the market closes and its daily table reports prior observations.
    yield_data["available"] = yield_data["observation_date"].shift(-1)
    yield_data = yield_data.dropna(subset=["available"]).rename(columns={"observation_date": "DFII10_observation"})
    weekly = weekly.join(attach_asof(weeks, yield_data, "DFII10_available_proxy", {}))
    four_weeks_earlier = attach_asof(weeks - pd.Timedelta(weeks=4), yield_data, "DFII10_old_available_proxy", {
        "DFII10": "DFII10_four_weeks_ago", "DFII10_observation": "DFII10_old_observation",
    })
    four_weeks_earlier.index = weeks
    weekly = weekly.join(four_weeks_earlier)

    for symbol in SYMBOLS:
        revenue = quarterly_revenue(raw_dir, symbol, last_week)
        columns = ["filed", "period_end", "accession", "ttm", "ttm_year_ago"]
        released = revenue[columns].rename(columns={"filed": "available"})
        company = attach_asof(weeks, released, f"{symbol}_filing_date", {
            column: f"{symbol}_{column}" for column in columns[1:]
        })
        weekly = weekly.join(company)

    assert not weekly.isna().any().any()
    assert np.isfinite(weekly.select_dtypes(include="number").to_numpy()).all()
    return weekly


def build_weekly_margin(data_dir, raw_dir):
    model2 = pd.read_csv(data_dir / "model2_weekly_inputs.csv", index_col="date", parse_dates=True)
    return align_weekly_margin(model2, raw_dir, LAST_WEEK)


def align_weekly_margin(weekly_revenue, raw_dir, last_week):
    model2 = weekly_revenue
    weekly = pd.DataFrame(index=model2.index)
    for symbol in SYMBOLS:
        revenue = quarterly_revenue(raw_dir, symbol, last_week).set_index("period_end")
        operating = quarterly_financial_flow(raw_dir, symbol, ("OperatingIncomeLoss",), last_week).set_index("period_end")
        filings = revenue[["filed", "ttm", "ttm_year_ago"]].join(
            operating[["filed", "accession", "ttm", "ttm_year_ago"]], how="inner", rsuffix="_operating",
        )
        filings["available"] = filings[["filed", "filed_operating"]].max(axis=1)
        columns = ["available", "period_end", "accession", "ttm", "ttm_year_ago", "ttm_operating",
                   "ttm_year_ago_operating"]
        reports = filings.reset_index()[columns]
        aligned = attach_asof(model2.index, reports, f"{symbol}_margin_available", {
            column: f"{symbol}_margin_{column}" for column in columns[1:]
        })
        np.testing.assert_array_equal(aligned[f"{symbol}_margin_ttm"], model2[f"{symbol}_ttm"])
        np.testing.assert_array_equal(aligned[f"{symbol}_margin_ttm_year_ago"], model2[f"{symbol}_ttm_year_ago"])
        weekly = weekly.join(aligned.drop(columns=[f"{symbol}_margin_ttm", f"{symbol}_margin_ttm_year_ago"]))
    return weekly


def build_weekly_eps_revisions(data_dir, snapshots_path):
    """Compare split-consistent annual consensus snapshots for the same fiscal year."""
    snapshots = pd.read_csv(snapshots_path, parse_dates=["as_of_date", "fiscal_period_end"])
    keys = ["ticker", "as_of_date", "fiscal_period_end"]
    assert not snapshots[keys].isna().any().any() and not snapshots.duplicated(keys).any()
    snapshots["consensus_eps"] = pd.to_numeric(snapshots["consensus_eps"], errors="raise")
    assert np.isfinite(snapshots["consensus_eps"]).all()
    weeks = pd.read_csv(data_dir / "model2_weekly_inputs.csv", index_col="date", parse_dates=True).index
    weekly = pd.DataFrame(index=weeks)
    for symbol in SYMBOLS:
        company = snapshots.loc[snapshots["ticker"] == symbol].sort_values("as_of_date")
        rows = []
        for day in weeks:
            old_cutoff = day - pd.Timedelta(weeks=4)
            upcoming = company.loc[company["fiscal_period_end"] >= day]
            current = upcoming.loc[upcoming["as_of_date"] < day].drop_duplicates("fiscal_period_end", keep="last")
            old = upcoming.loc[upcoming["as_of_date"] < old_cutoff].drop_duplicates("fiscal_period_end", keep="last")
            paired = current.merge(old, on="fiscal_period_end", suffixes=("_new", "_old"))
            fresh = paired.loc[
                ((day - paired["as_of_date_new"]).dt.days <= 45)
                & ((old_cutoff - paired["as_of_date_old"]).dt.days <= 45)
            ].sort_values("fiscal_period_end")
            if fresh.empty:
                raise ValueError(f"No comparable annual EPS snapshots for {symbol} on {day.date()}.")
            row = fresh.iloc[0]
            rows.append({
                f"{symbol}_eps_revision_4w": row["consensus_eps_new"] - row["consensus_eps_old"],
                f"{symbol}_eps_new_as_of": row["as_of_date_new"],
                f"{symbol}_eps_old_as_of": row["as_of_date_old"],
                f"{symbol}_eps_fiscal_end": row["fiscal_period_end"],
            })
        weekly = weekly.join(pd.DataFrame(rows, index=weeks))
    return weekly


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_dir", type=Path, help="Directory containing the FRED, ALFRED and SEC downloads.")
    parser.add_argument("--download", action="store_true", help="Refresh the public source downloads first.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--margin", action="store_true", help="Build the Model 3 operating margin inputs.")
    mode.add_argument("--forward", action="store_true", help="Build the fixed 2026 forward-test inputs.")
    mode.add_argument("--eps-snapshots", type=Path, help="Build EPS revisions from a licensed snapshot CSV.")
    args = parser.parse_args()
    data_dir = Path(__file__).resolve().parent
    if args.forward:
        if args.download:
            download_inputs(args.raw_dir, forward=True)
        weekly = build_weekly_inputs(data_dir, args.raw_dir, FORWARD_START, FORWARD_END)
        data = weekly.join(align_weekly_margin(weekly, args.raw_dir, FORWARD_END))
        output = data_dir / "model3_forward_inputs.csv"
    elif args.eps_snapshots:
        data = build_weekly_eps_revisions(data_dir, args.eps_snapshots)
        output = data_dir / "model3_weekly_eps.csv"
    elif args.margin:
        if args.download:
            download_company_facts(args.raw_dir)
        data = build_weekly_margin(data_dir, args.raw_dir)
        output = data_dir / "model3_weekly_margin.csv"
    else:
        if args.download:
            download_inputs(args.raw_dir)
        data = build_weekly_inputs(data_dir, args.raw_dir)
        output = data_dir / "model2_weekly_inputs.csv"
    data.to_csv(output, date_format="%Y-%m-%d", lineterminator="\r\n")
    print(f"Saved {len(data)} decision weeks with source dates to {output.name}.")
