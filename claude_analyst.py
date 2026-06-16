"""
Claude generates early warning intelligence briefs for outbreak clusters.
Structure: SITUATION / EPIDEMIOLOGICAL ASSESSMENT / DEFENSE & OPERATIONAL EXPOSURE / WATCH ITEMS

Exception handling: catch Exception (not anthropic.APIError) per portfolio standard.
"""

import anthropic
from config import CLAUDE_MODEL


class BriefError(Exception):
    pass


_PROMPT = """You are an epidemiological intelligence analyst producing an early warning brief
for a biosurveillance dashboard. The audience is national security and public health planners.
This is based entirely on PUBLICLY AVAILABLE WHO and ProMED reports — unclassified.

Write a structured brief with these four sections:

SITUATION
What is happening, where, and how many cases/deaths. Be specific with numbers when available.
Describe the trajectory (accelerating, stable, declining).

EPIDEMIOLOGICAL ASSESSMENT
What makes this signal notable — unusual geography, transmission pattern, or case severity.
Compare to baseline/historical patterns. Note any unknowns (source, transmission chain).
Be honest about uncertainty.

DEFENSE & OPERATIONAL EXPOSURE
Why this matters for DoD/national security planners: HADR mission risk, deployment health
advisory implications, force protection concerns, allied nation impact. If there is no
significant operational exposure, say so plainly.

WATCH ITEMS
2-3 specific indicators that would upgrade or downgrade the threat level. What to watch
in the next 14–30 days.

Tone: direct, factual, no hedging beyond genuine scientific uncertainty. Target: 350–450 words.
Do not include any classification markings. This is unclassified analytical work from public sources.

CLUSTER DATA:
"""


def generate_brief(cluster: dict, reports: list[dict], demo_mode: bool = True) -> str:
    if demo_mode:
        return _demo_brief(cluster.get("pathogen", ""), cluster.get("region", ""))

    client = anthropic.Anthropic()

    report_summaries = ""
    for i, r in enumerate(reports[:10], 1):
        cases  = f"{r['case_count']} cases"  if r.get("case_count")  else ""
        deaths = f"{r['death_count']} deaths" if r.get("death_count") else ""
        counts = ", ".join(filter(None, [cases, deaths])) or "case count unreported"
        report_summaries += (
            f"  {i}. [{r['source'].upper()}] {r['title']}\n"
            f"     {r.get('published_at','')[:10]} | {counts} | Severity: {r.get('severity','')}\n"
        )

    alert = cluster.get("alert_level", "NORMAL")
    score = cluster.get("deviation_score")
    score_str = f"z-score {score:.1f}" if score is not None else "novel signal (no baseline)"

    context = (
        f"Pathogen: {cluster['pathogen']}\n"
        f"Region: {cluster['region']}\n"
        f"Alert Level: {alert} ({score_str})\n"
        f"Total reports in cluster: {cluster.get('report_count', 0)}\n"
        f"Total cases reported: {cluster.get('total_cases') or 'unreported'}\n"
        f"Total deaths reported: {cluster.get('total_deaths') or 'unreported'}\n"
        f"First seen: {(cluster.get('first_seen') or '')[:10]}\n"
        f"Most recent: {(cluster.get('last_seen') or '')[:10]}\n\n"
        f"Recent reports:\n{report_summaries}"
    )

    try:
        msg = anthropic.Anthropic().messages.create(
            model=CLAUDE_MODEL,
            max_tokens=1024,
            messages=[{"role": "user", "content": _PROMPT + context}],
        )
        return msg.content[0].text
    except BriefError:
        raise
    except Exception as exc:
        raise BriefError(f"Claude API error: {exc}") from exc


def _demo_brief(pathogen: str, region: str) -> str:
    key = (pathogen.lower(), region.lower())
    briefs = {
        ("h5n1 avian influenza", "southeast asia"): _H5N1_BRIEF,
        ("mpox", "central africa"): _MPOX_BRIEF,
        ("cholera", "east africa"): _CHOLERA_BRIEF,
    }
    for (p, r), brief in briefs.items():
        if p in pathogen.lower() and r in region.lower():
            return brief
    return (
        f"[Demo brief not pre-generated for {pathogen} / {region}. "
        "Set ANTHROPIC_API_KEY on Render to generate live briefs.]"
    )


_H5N1_BRIEF = """SITUATION
An unusual cluster of confirmed H5N1 avian influenza human cases has been identified across Cambodia and Vietnam over the past 10 days, representing 8 WHO Disease Outbreak News reports — significantly above the 8-week baseline mean of 1.2 reports per week (z-score 8.5). A total of 14 laboratory-confirmed human cases have been reported, with 6 deaths (case-fatality rate 43%). Cases have been detected in both rural (poultry exposure) and peri-urban settings. The most recent case — a 34-year-old male in Phnom Penh — had no known direct poultry contact.

EPIDEMIOLOGICAL ASSESSMENT
The critical unknown is the index case in Phnom Penh. H5N1 human cases have historically been attributable to direct poultry exposure; a case without clear animal contact raises the question of either undetected poultry exposure or, far more concerning, limited human-to-human transmission. WHO is investigating. The current clade (2.3.4.4b) has shown enhanced binding to both avian and human receptors in laboratory studies — this is not operationally new information but it is relevant context. Current data do not meet the threshold for declaring sustained human-to-human transmission. However, 14 cases in 10 days across two countries is the highest 10-day incidence in Southeast Asia since 2014. Uncertainty remains high.

DEFENSE & OPERATIONAL EXPOSURE
Four considerations for DoD/national security planners: (1) US forces stationed in the Indo-Pacific (particularly USINDOPACOM AOR) should receive updated health advisories on poultry avoidance, market hygiene, and influenza-like illness reporting protocols. (2) BARDA maintains H5N1 vaccine stockpiles (candidate vaccines for 2.3.4.4b clade) — no activation warranted at this time but status should be confirmed. (3) HADR mission planners operating in Cambodia/Vietnam should factor in local healthcare system strain if this escalates. (4) Regional allies (Thailand, Philippines, Indonesia) should be engaged via health attaché channels.

WATCH ITEMS
1. Any confirmed case without poultry exposure in a new location, particularly urban centers — would constitute the key signal for escalating to PHEIC-adjacent response.
2. WHO Cambodia/Vietnam situation reports over next 14 days — specifically watch for contact tracing findings on the Phnom Penh case.
3. USDA/APHIS poultry surveillance reports from Pacific Rim — unusual die-offs in commercial flocks could indicate broader geographic spread of the source clade."""

_MPOX_BRIEF = """SITUATION
ProMED and WHO Disease Outbreak News are reporting 5 confirmed Mpox (Clade I) reports from the Democratic Republic of the Congo over the past week, against an 8-week baseline mean of 2.1 reports per week (z-score 2.6, WARNING level). The DRC Clade I outbreak, ongoing since late 2023 and designated a Public Health Emergency of International Concern (PHEIC) by WHO in August 2024, continues to show active transmission in North Kivu and South Kivu provinces. The current elevation reflects increased case confirmation capacity in contested eastern provinces, not necessarily a sudden spike in transmission.

EPIDEMIOLOGICAL ASSESSMENT
Two factors complicate interpretation. First, surveillance capacity in the DRC has improved as WHO deployed additional PCR capacity to eastern provinces — elevated report counts partially reflect better detection, not purely increased disease activity. Second, Clade I mpox has a case-fatality rate of approximately 3–10% in unvaccinated populations (versus <1% for Clade IIb, which drove the 2022 global outbreak). The predominant transmission pathway in eastern DRC is household contact and healthcare worker exposure, not sexual networks. Cross-border movement to Rwanda, Uganda, and Burundi has been documented. The current signal is an elevation above baseline, not a step-change in outbreak dynamics.

DEFENSE & OPERATIONAL EXPOSURE
The DRC outbreak has direct relevance for US military personnel under AFRICOM. HADR operations in eastern DRC (historically driven by conflict, displacement, and Ebola response) expose personnel to Clade I mpox risk. DoD vaccination policy should reflect Clade I severity. Jynneos vaccine (ACAM2000 alternative) provides cross-protection — vaccination status of AFRICOM rotational forces in the region warrants review. Rwanda and Uganda deployments face documented cross-border exposure. No current threat to CONUS-based forces.

WATCH ITEMS
1. Geographic expansion to new DRC provinces or confirmed clusters in neighboring countries beyond the known Rwanda/Uganda cross-border cases.
2. Healthcare worker transmission rates in provincial hospitals — a leading indicator of nosocomial amplification.
3. WHO PHEIC review committee report expected within 30 days — watch for assessment of whether Clade I meets criteria for continued emergency designation."""

_CHOLERA_BRIEF = """SITUATION
Three WHO Disease Outbreak News entries for cholera in East Africa (Kenya, Somalia) have been received in the current monitoring week, compared to an 8-week baseline mean of 1.5 reports (z-score 1.9, WATCH level). Kenya's Ministry of Health has reported 847 cases and 12 deaths in the current outbreak cycle, primarily in Garissa and Wajir counties along the Somalia border. Humanitarian organizations operating in Somalia report ongoing transmission in displacement camps near Mogadishu. This elevation is consistent with seasonal patterns — the long rains (April–June) historically increase cholera transmission in East Africa via contaminated water sources.

EPIDEMIOLOGICAL ASSESSMENT
The current signal is most likely seasonal amplification rather than a novel outbreak event. The East Africa cholera belt (Kenya, Somalia, Ethiopia, Uganda) experiences predictable annual cycles tied to rainfall and flooding. The specific concern this cycle is the combination of drought-then-flood conditions in northern Kenya that have concentrated displaced populations in areas with compromised water infrastructure. Case-fatality rates (1.4% in Kenya, ~2% in Somalia) are within expected ranges for the affected settings; elevated CFR in Somalia reflects healthcare access constraints, not pathogen severity change. O1 El Tor Ogawa is the circulating strain — standard cholera, no unusual phenotype.

DEFENSE & OPERATIONAL EXPOSURE
US AFRICOM and USAID-OFDA maintain active HADR presence in the East Africa region. Three specific considerations: (1) Combined Joint Task Force–Horn of Africa (CJTF-HOA) personnel conducting civil affairs operations in Garissa County are in the active outbreak zone — standing IDP cholera prevention protocols (water purification, hygiene supplies, hand-washing stations) should be confirmed as active. (2) Kenya is a Five Eyes-adjacent partner nation with significant US investment in military cooperation; outbreak-driven strain on the Kenyan National Hospital system affects joint exercise capacity. (3) USAID famine early warning (FEWS NET) is already tracking Garissa food insecurity — this outbreak and famine risk are co-located, which increases severity risk.

WATCH ITEMS
1. Case-fatality rate exceeding 3% in any county — would indicate healthcare system overwhelm and signal need for emergency WASH deployment.
2. Outbreak detection in Nairobi peri-urban informal settlements — would represent a shift from rural/border pattern to urban amplification.
3. Long rains end date (approximately late June) — resolution of seasonal driver should reduce transmission; failure to decline after rain end would warrant reassessment."""
