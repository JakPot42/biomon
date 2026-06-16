"""
Pre-seeded demo reports for 3 outbreak clusters.
All events reference real diseases; report text is illustrative / synthesized for demo purposes.
Sources cited are real WHO DON and ProMED publication patterns.
"""

from datetime import datetime, timedelta

_now = datetime.utcnow()


def _days_ago(n):
    return (_now - timedelta(days=n)).isoformat()


def _week_ago(n):
    return (_now - timedelta(weeks=n, days=3)).isoformat()


# ── H5N1 Avian Influenza — Southeast Asia (ALERT) ─────────────────────────────
# 8 reports in current week vs. baseline mean ~1.2 → z ≈ 8.5

H5N1_REPORTS = [
    # Current week (last 7 days) — 8 reports
    {
        "source": "who_don",
        "title": "Avian Influenza A(H5N1) – Cambodia",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON551",
        "published_at": _days_ago(1),
        "raw_text": "WHO reports 3 confirmed H5N1 human cases in Kampot Province, Cambodia. Two fatalities. Poultry exposure confirmed in 2 of 3 cases; index case has no known animal contact.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Cambodia", "case_count": 3, "death_count": 2, "severity": "critical",
    },
    {
        "source": "promed",
        "title": "AVIAN INFLUENZA (H5N1) - CAMBODIA: (KAMPOT) NEW CASES",
        "url": "https://promedmail.org/promed-post/?id=9001001",
        "published_at": _days_ago(2),
        "raw_text": "ProMED report: Kampot Province reporting 2 additional H5N1 cases. Laboratory confirmation by Institut Pasteur du Cambodge. Contact tracing ongoing for the urban case.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Cambodia", "case_count": 2, "death_count": 1, "severity": "critical",
    },
    {
        "source": "who_don",
        "title": "Avian Influenza A(H5N1) – Viet Nam",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON548",
        "published_at": _days_ago(3),
        "raw_text": "A 45-year-old female in Ha Tinh Province confirmed H5N1 positive. Exposure linked to backyard poultry. No secondary cases in household contacts. WHO GOARN advisory issued.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Viet Nam", "case_count": 1, "death_count": 0, "severity": "high",
    },
    {
        "source": "promed",
        "title": "AVIAN INFLUENZA (H5N1) - VIETNAM: (HA TINH) HUMAN CASE",
        "url": "https://promedmail.org/promed-post/?id=9001002",
        "published_at": _days_ago(4),
        "raw_text": "ProMED: Vietnam MOH confirms H5N1 in Ha Tinh Province. This is Vietnam's 4th H5N1 human case in 2026. Clade 2.3.4.4b confirmed by National Institute of Hygiene and Epidemiology.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Viet Nam", "case_count": 1, "death_count": 0, "severity": "high",
    },
    {
        "source": "who_don",
        "title": "Avian Influenza A(H5N1) – Cambodia: update",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON545",
        "published_at": _days_ago(5),
        "raw_text": "Cambodia: 2 additional cases confirmed in Phnom Penh municipality. Urban cluster investigation ongoing. No clear poultry exposure in one case. Elevated public health concern.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Cambodia", "case_count": 2, "death_count": 1, "severity": "critical",
    },
    {
        "source": "promed",
        "title": "AVIAN INFLUENZA (H5N1) - CAMBODIA: (PHNOM PENH) URBAN CLUSTER",
        "url": "https://promedmail.org/promed-post/?id=9001003",
        "published_at": _days_ago(5),
        "raw_text": "ProMED mod: The Phnom Penh case without poultry exposure is the 14th confirmed H5N1 human case in Cambodia in 2026. WHO has deployed a rapid response team.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Cambodia", "case_count": 1, "death_count": 0, "severity": "critical",
    },
    {
        "source": "who_don",
        "title": "Avian Influenza A(H5N1) – Thailand: border alert",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON543",
        "published_at": _days_ago(6),
        "raw_text": "Thailand MOH reports 1 suspected H5N1 case under investigation in Chiang Rai, bordering Myanmar. Poultry die-offs reported in adjacent farms. Awaiting laboratory confirmation.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Thailand", "case_count": 1, "death_count": 0, "severity": "high",
    },
    {
        "source": "promed",
        "title": "AVIAN INFLUENZA (H5N1) - REGIONAL UPDATE: SE ASIA",
        "url": "https://promedmail.org/promed-post/?id=9001004",
        "published_at": _days_ago(6),
        "raw_text": "ProMED regional summary: 10+ H5N1 human cases confirmed across Cambodia, Vietnam, Thailand in past 7 days. Unprecedented pace for this region since 2014. WHO GOARN on standby.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Cambodia", "case_count": None, "death_count": None, "severity": "critical",
    },
    # Historical baseline weeks (sparse — 0-2 per week over past 8 weeks)
    *[{
        "source": "promed",
        "title": f"AVIAN INFLUENZA (H5N1) - CAMBODIA: (ROUTINE) WEEK {w}",
        "url": f"https://promedmail.org/promed-post/?id=8000{w:03d}",
        "published_at": _week_ago(w),
        "raw_text": "Routine H5N1 sporadic case report. Poultry exposure confirmed. No secondary cases.",
        "pathogen": "H5N1 Avian Influenza", "region": "Southeast Asia",
        "country": "Cambodia", "case_count": 1, "death_count": 0, "severity": "high",
    } for w in [2, 4, 6, 7, 8, 9, 10]],
]

# ── Mpox — Central Africa (WARNING) ───────────────────────────────────────────
# 5 reports current week vs. baseline ~2.1 → z ≈ 2.6

MPOX_REPORTS = [
    # Current week — 5 reports
    {
        "source": "who_don",
        "title": "Mpox (Clade I) – Democratic Republic of the Congo: North Kivu cluster",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON550",
        "published_at": _days_ago(1),
        "raw_text": "DRC Ministry of Health reports 47 confirmed Mpox Clade I cases and 5 deaths in North Kivu this week. Healthcare worker exposure documented at 2 hospitals in Goma.",
        "pathogen": "Mpox", "region": "Central Africa",
        "country": "Democratic Republic of the Congo", "case_count": 47, "death_count": 5, "severity": "high",
    },
    {
        "source": "promed",
        "title": "MONKEYPOX (MPOX), CLADE I - DRC: (NORTH KIVU) HEALTHCARE WORKERS",
        "url": "https://promedmail.org/promed-post/?id=9002001",
        "published_at": _days_ago(2),
        "raw_text": "ProMED: Nosocomial transmission confirmed among healthcare workers at Heal Africa Hospital, Goma. 3 HCW cases. DRC rapid response team deployed.",
        "pathogen": "Mpox", "region": "Central Africa",
        "country": "Democratic Republic of the Congo", "case_count": 3, "death_count": 0, "severity": "high",
    },
    {
        "source": "who_don",
        "title": "Mpox (Clade I) – DRC/Rwanda border situation report",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON547",
        "published_at": _days_ago(3),
        "raw_text": "Cross-border transmission to Rwanda confirmed: 2 cases in Rubavu District, linked to travel from North Kivu. Rwanda MOH initiated contact tracing for 87 contacts.",
        "pathogen": "Mpox", "region": "Central Africa",
        "country": "Rwanda", "case_count": 2, "death_count": 0, "severity": "high",
    },
    {
        "source": "promed",
        "title": "MONKEYPOX (MPOX), CLADE I - DRC: (SOUTH KIVU) NEW CLUSTER",
        "url": "https://promedmail.org/promed-post/?id=9002002",
        "published_at": _days_ago(4),
        "raw_text": "ProMED: A new Mpox cluster in Uvira, South Kivu linked to a displaced persons camp. 18 cases identified. Clade I confirmed by molecular testing at INRB Kinshasa.",
        "pathogen": "Mpox", "region": "Central Africa",
        "country": "Democratic Republic of the Congo", "case_count": 18, "death_count": 2, "severity": "high",
    },
    {
        "source": "who_don",
        "title": "Mpox – PHEIC Update: DRC situation",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON544",
        "published_at": _days_ago(5),
        "raw_text": "WHO PHEIC for Mpox remains active. Global alert level maintained at Grade 3. DRC cumulative cases 2026 YTD: 8,400+ confirmed. CFR 3.2%.",
        "pathogen": "Mpox", "region": "Central Africa",
        "country": "Democratic Republic of the Congo", "case_count": None, "death_count": None, "severity": "high",
    },
    # Historical baseline — ~2 per week
    *[{
        "source": "who_don",
        "title": f"Mpox (Clade I) – DRC: routine situation report week {w}",
        "url": f"https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON5{w:02d}",
        "published_at": _week_ago(w),
        "raw_text": "DRC routine weekly Mpox update. Ongoing transmission in eastern provinces. WHO PHEIC active.",
        "pathogen": "Mpox", "region": "Central Africa",
        "country": "Democratic Republic of the Congo", "case_count": 120, "death_count": 4, "severity": "high",
    } for w in [2, 3, 4, 5]],
    *[{
        "source": "promed",
        "title": f"MONKEYPOX (MPOX) - DRC: update week {w}",
        "url": f"https://promedmail.org/promed-post/?id=8002{w:03d}",
        "published_at": _week_ago(w),
        "raw_text": "ProMED routine update. Eastern DRC outbreak ongoing.",
        "pathogen": "Mpox", "region": "Central Africa",
        "country": "Democratic Republic of the Congo", "case_count": 85, "death_count": 3, "severity": "high",
    } for w in [2, 3, 6, 7, 8]],
]

# ── Cholera — East Africa (WATCH) ─────────────────────────────────────────────
# 3 reports current week vs. baseline ~1.5 → z ≈ 1.9

CHOLERA_REPORTS = [
    # Current week — 3 reports
    {
        "source": "who_don",
        "title": "Cholera – Kenya: Garissa and Wajir Counties",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON549",
        "published_at": _days_ago(2),
        "raw_text": "Kenya MOH reports 847 cholera cases and 12 deaths in Garissa and Wajir counties. Cases linked to contaminated water sources following long rains flooding. CFR 1.4%.",
        "pathogen": "Cholera", "region": "East Africa",
        "country": "Kenya", "case_count": 847, "death_count": 12, "severity": "medium",
    },
    {
        "source": "promed",
        "title": "CHOLERA - SOMALIA: (BANADIR) DISPLACEMENT CAMP CLUSTER",
        "url": "https://promedmail.org/promed-post/?id=9003001",
        "published_at": _days_ago(4),
        "raw_text": "ProMED: MSF reports cholera outbreak in Daynile displacement camp, Mogadishu. ~200 suspected cases in 4 days. O1 El Tor Ogawa suspected. Oral rehydration points deployed.",
        "pathogen": "Cholera", "region": "East Africa",
        "country": "Somalia", "case_count": 200, "death_count": 4, "severity": "medium",
    },
    {
        "source": "who_don",
        "title": "Cholera – East Africa: regional situation",
        "url": "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON542",
        "published_at": _days_ago(6),
        "raw_text": "WHO AFRO reports seasonal elevation of cholera across East African countries consistent with long rains. Kenya, Somalia, Ethiopia showing concurrent increases. Coordination underway.",
        "pathogen": "Cholera", "region": "East Africa",
        "country": "Kenya", "case_count": None, "death_count": None, "severity": "medium",
    },
    # Historical baseline — ~1-2 per week
    *[{
        "source": "who_don",
        "title": f"Cholera – East Africa: weekly update {w}",
        "url": f"https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON4{w:02d}",
        "published_at": _week_ago(w),
        "raw_text": "Routine weekly update. Cholera endemic in East Africa; current season within expected parameters.",
        "pathogen": "Cholera", "region": "East Africa",
        "country": "Kenya", "case_count": 150, "death_count": 2, "severity": "medium",
    } for w in [2, 4, 6, 8]],
    *[{
        "source": "promed",
        "title": f"CHOLERA - KENYA/SOMALIA: update week {w}",
        "url": f"https://promedmail.org/promed-post/?id=8003{w:03d}",
        "published_at": _week_ago(w),
        "raw_text": "ProMED routine cholera update. Endemic region, seasonal pattern.",
        "pathogen": "Cholera", "region": "East Africa",
        "country": "Kenya", "case_count": 90, "death_count": 1, "severity": "low",
    } for w in [3, 5, 7]],
]

ALL_SEED_REPORTS = H5N1_REPORTS + MPOX_REPORTS + CHOLERA_REPORTS
