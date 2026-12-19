"""Worked spreadsheet examples. The free exercises and paid file excerpts are distinct."""

import csv
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Offer:
    slug: str
    name: str
    price: int
    rows: int
    manual: bool
    excerpt: list[str]
    url: str

    @property
    def csv_name(self):
        return f"{self.slug}_sample_{self.rows}.csv"

    @property
    def preview(self):
        return "\n".join(["id,entity_name,metric_value,currency,captured_at", *self.excerpt]) + "\n"

    @property
    def setup(self):
        if self.manual:
            return (
                "Run example → Sample observations → Flag material changes. Run the manual example first. "
                "The values 100, 110 and 82 trigger +10% and −25.45% at the 10% threshold. "
                "For your own series, replace the sample node and keep one stable ID and currency per series. "
                "The comparison requires positive values and distinct timestamps."
            )
        return (
            "Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. "
            "Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. "
            "Test a repeat import in a scratch sheet before enabling the schedule."
        )


# Public listing prices and three synthetic rows from each matching factory ZIP, 16 Dec 2026.
VERIFIED = "2026-12-16"
OFFERS = {
    code: Offer(**fields, url=f"https://benthepythondev.gumroad.com/l/{code}")
    for code, fields in json.loads(Path(__file__).with_name("pack_excerpts.json").read_text()).items()
}


@dataclass(frozen=True)
class Guide:
    slug: str
    title: str
    description: str
    intro: str
    result: str
    exercise: str
    formula: str
    explanation: str
    question: str
    answer: str
    uses: dict[str, str]


DOMAIN_EXERCISE = """domain,days_remaining,previous_tools,current_tools,expected_review
catalog.example,7,5,5,Renewal
studio.example,90,8,6,Inventory
journal.example,40,4,4,Compare names
shop.example,0,3,2,Renewal"""


def domain_summary(exercise: str) -> str:
    outcomes = Counter()
    for row in csv.DictReader(exercise.splitlines()):
        if int(row["days_remaining"]) <= 14:
            outcome = "Renewal"
        elif int(row["previous_tools"]) != int(row["current_tools"]):
            outcome = "Inventory"
        else:
            outcome = "Compare names"
        if row["expected_review"] != outcome:
            raise ValueError(f"Incorrect review queue for {row['domain']}")
        outcomes[outcome] += 1

    def count(queue: str, label: str) -> str:
        n = outcomes[queue]
        return f"{n} {label}" + ("" if n == 1 else "s")

    return (f"{count('Renewal', 'renewal check')}, {count('Inventory', 'inventory review')} "
            f"and {count('Compare names', 'name comparison')}.")


GUIDES = [
    # Onboarding inspector (app.js) and churnops sample-report.md, as of Dec 15.
    Guide(
        "saas-onboarding-billing-ops-pack",
        "Reconcile onboarding invoices before renewal review",
        "Sort open invoices by currency and check SaaS renewals in a practice worksheet.",
        "A provisioned account can still have an open invoice. Separate the billing queue by currency, then check upcoming renewals against a different list.",
        "USD 4,200 and EUR 1,180 need invoice checks.",
        """id,account,amount,currency,stage,expected_review
OB-1041,Northstar Cloud Analytics,1490,USD,Reconciled,0
OB-1042,Kestrel Logistics Software,2850,USD,Provisioning,0
OB-1043,Rheinwerk Data GmbH,1180,EUR,Invoice Check,1180
OB-1044,Bramwell FinOps Ltd,940,GBP,Reconciled,0
OB-1047,Cinder Robotics Corp,4200,USD,Invoice Check,4200""",
        '=IF(E2="Invoice Check",C2,0)',
        "Filter the calculated amounts above zero. OB-1042 stays with provisioning even though it has a dollar amount. Group the two open invoices by currency. Change OB-1047 to Reconciled and the USD queue should clear while the EUR item stays open.",
        "How much recurring revenue is up for review?",
        "In the separate churnops example dated December 15, seven accounts renew within 30 days for $6,600 in monthly recurring revenue. Filter the high-risk rows first. Lumen Grid ($1,500) and Cobalt Health ($900) account for $2,400. Review these accounts before recording any loss. Keep the renewal date and risk score outside the invoice total.",
        {
            "iaftw": "For onboarding, map the invoice ID to id and the invoice amount to metric_value. Keep stage in a separate column and use the original billing timestamp on retries.",
            "pclgsc": "For renewal reviews, take a monthly revenue snapshot per account. Join the contract end date and payment history from your own records before ranking accounts. The free churnops scores above require those extra fields. A customer with two open invoices still contributes just one monthly revenue snapshot. Group invoice lines before joining to the account or the renewal total will double.",
        },
    ),
    # Adapted from the intake starter worklist, 2026-12-15. All references are fictional.
    Guide(
        "healthcare-clinic-intake-ops-pack",
        "Build a clinic intake paperwork queue",
        "Use five paperwork checks to flag missing clinic intake forms in a practice CSV.",
        "Use five administrative checks to find which documents need follow-up. Practice with fictional reference codes only. No patient information is needed.",
        "HC-1002 scores 75, with insurance still open.",
        """intake,form,insurance,consent,referral,records,expected_score
HC-1001,1,1,1,1,1,100
HC-1002,1,0,1,1,1,75
HC-1003,1,1,0,1,1,80
HC-1012,0,0,0,0,0,0""",
        "=30*B2+25*C2+20*D2+15*E2+10*F2",
        "Use 1 for a completed check and 0 for an open one. Insurance counts when marked verified or self-pay. In the December 15 worklist HC-1002 is due the next day. Assign the verification check before reviewing the missing consent on HC-1003, due December 19. Changing C3 to 1 should raise HC-1002 to 100.",
        "Does a complete checklist clear an appointment?",
        "The starter only totals recorded paperwork. It cannot verify coverage, assess care or decide whether to see someone. Keep billing balances separate from the checklist. A zero score means every check still needs review, even if a reminder was sent.",
        {"tmwpgw": "Use a fictional intake ID for the sheet key and keep the five flags in your own test worksheet. The generic CSV has no patient fields or EHR connector. This exercise requires no live records, clinical notes or uploads. Try two reminders for HC-1002. If each creates a fresh intake, the follow-up count is inflated. Store reminder times in a separate log and refresh the same paperwork row."},
    ),
    # The first row uses the defaults from the Zumper starter calculator.
    Guide(
        "zumper-rental-ops-pack",
        "Compare rental concessions and advertised price cuts",
        "Compare rent cuts and one-time credits over the same lease term in a worksheet.",
        "A lower asking rent can still cost more over the lease. Compare the same unit and term across snapshots before labeling a listing as a price cut.",
        "$1,725 asking rent becomes $1,625 per month.",
        """snapshot,previous_usd,asking_usd,credit_usd,months,sqft,expected_monthly_usd
Z-01,1725,1725,1200,12,820,1625
CL-01,1725,1650,0,12,820,1650
Z-02,1725,1725,1200,15,820,1645""",
        '=IF(E2>0,ROUND(C2-D2/E2,2),"check term")',
        "Z-01 spreads a $1,200 credit across 12 months. The advertised rent stays flat. CL-01 shows a $75 cut but costs $25 more per month than Z-01 after the credit. Extend the first lease to 15 months and the monthly credit falls to $80. Check the term before comparing offers.",
        "What if the same unit appears under two listing IDs?",
        "Preserve the source IDs and observation dates. Match the address, unit number, floor area and availability date before combining records. A repost alone is weak evidence of a change. Keep unknown concessions blank until confirmed and compare mandatory fees separately.",
        {
            "qulzg": "For the Zumper worksheet, store asking rent as the raw observation. Keep lease length and total credit beside it so you can reproduce the effective figure without overwriting the asking price.",
            "vsdwj": "For Craigslist snapshots, retain the post ID and a separate unit key. Review reposts before counting new inventory. You supply permitted exports for both sources. A useful cross-check is the full term cost. Z-01 totals $19,500 after the credit against $19,800 for CL-01. The longer offer Z-02 costs $24,675 over its term, so compare monthly costs when lease lengths differ.",
        },
    ),
    # LS IDs, grades and checks come from the local_audit.py example report.
    Guide(
        "local-seo-aeo-agency-audit-pack",
        "Turn a local search audit into a branch worklist",
        "Match each branch before grading local search and answer engine signals.",
        "Start with a location match, then decide which profile needs attention. The starter scores local signals out of 60 and answer engine readiness out of 40.",
        "LS-1004 has 19 flags. Start with the business profile.",
        """audit_id,branch,total,expected_grade
LS-1001,Sample Dental Studio,100,A
LS-1005,Sample Law Office,100,A
LS-1011,Sample Landscaping,91,A
LS-1004,Sample Pet Grooming,0,F""",
        '=IF(C2>=90,"A",IF(C2>=75,"B",IF(C2>=60,"C",IF(C2>=40,"D","F"))))',
        "These four rows are an excerpt. Across all 12 fictional businesses the average is 67.0, including 41.7 local and 25.3 answer engine points. For Sample Pet Grooming, verify the correct branch and claim and complete its Google Business Profile. The starter awards 10 points for a managed profile. Change the total from 0 to 10 and the grade remains F.",
        "How do I keep two nearby branches separate?",
        "Use the place ID from a permitted Maps export as the join key and cross-check address and phone. Two shops can share a name and a booking number. Hold mismatches for review before assigning a profile fix. A grade is a checklist result and cannot predict rankings or citations.",
        {
            "pmtpup": "For repeat audits, store an audit ID and observation date with the total. Keep the detailed checklist alongside it so changes in score can be traced to individual checks.",
            "boyksz": "For the Maps inventory, reconcile branch identities and duplicate locations first. Record the place ID and capture time before adding the audit score. The workflow supplies no Maps credentials or business directory. Keep a second table for old and replacement place IDs. If a location moves, verify its new address before carrying any previous profile flags into the next branch report.",
        },
    ),
    # sentimentops examples/sample-report.md. The token example below is a separate exercise.
    Guide(
        "stock-sentiment-intelligence-ops-pack",
        "Separate mention spikes from sentiment changes",
        "Compare weekly stock mentions and sentiment scores in a spreadsheet.",
        "Compare two weeks of news coverage in September 2026. A ticker can appear in more stories even as its average sentiment score falls.",
        "BRVQ gained 200% in mentions while its index fell 200 points.",
        """ticker,prior_mentions,latest_mentions,prior_index,current_index,expected_delta
BRVQ,80,240,100,-100,-200
AURG,120,180,100,100,0
CDRA,50,90,0,50,50""",
        "=E2-D2",
        "Compute the index difference in points. Then divide the latest mention count by the previous count and subtract one. BRVQ tripled from 80 to 240. AURG rose from 120 to 180 with no shift in its score. The full six-ticker starter report moved from +40.45 to +41.64, which hides the individual reversal.",
        "Can the same alert handle a token discussion feed?",
        "Use an asset identifier and a fixed time window. For example, 40 mentions rising to 46 is a 15% increase. Flag it for source review, then check that the token symbol was not reused. A missing prior window has no growth rate. These exercises describe discussion activity only.",
        {
            "wacqv": "Use positive mention counts for the change detector. Keep the signed index in a separate column because the n8n example rejects zero and negative inputs. The sentimentops report uses richer observations than the five-field CSV.",
            "gkjhpr": "For a separate crypto watchlist, use a network and asset ID as the key. Keep counts apart from price data and label the unit explicitly in your sheet. This template needs a user-supplied source. When a token changes networks, close the earlier series and wait for a complete baseline on the new network. Otherwise a move between feeds can resemble a sudden burst of attention.",
        },
    ),
    Guide(
        "seller-fees-and-return-costs",
        "Reconcile seller fees after a return",
        "Trace a refund and fee credit to see what a returned order line still costs.",
        "Trace one order through settlement, refund and fee credit. Work at the order-line level so a returned item cannot erase the proceeds from a second item.",
        "A full refund still leaves $7 in costs on line A.",
        """line,sale,fee,refund,fee_credit,return_label,expected_net
A,80,12,80,10,5,-7
B,40,6,0,0,0,34
C,60,9,20,3,0,34""",
        "=B2-C2-D2+E2-F2",
        "All amounts are illustrative USD. The original $12 fee on line A falls to $2 after the $10 credit. Add the $5 label to get a $7 loss on the settlement. Line C is a partial refund. The three net amounts sum to $61. Remove the credit on A and the total falls to $51.",
        "What if the fee credit arrives next month?",
        "Keep the original payout date. Add a separate dated credit with the same order-line key and match it when it posts. A pending credit stays outside the settled total. Deduct inventory cost and other expenses separately if you need profit.",
        {
            "zsrqge": "Use the seller fee sheet to compare expected fees against posted debits. On line B the illustrative fee is $6 on $40. Preserve the marketplace transaction reference when investigating differences.",
            "cphqkz": "Use the returns sheet to pair refund references with credits and label costs. Track the physical return separately from the payout adjustment to avoid counting the same credit twice. On line C, match the $20 refund to its $3 credit. Line B also settles at $34, so matching on net dollars would give two candidates for the same refund.",
        },
    ),
    Guide(
        "legal-intake-compliance-ops-pack",
        "Route incomplete matter intake records",
        "Check for duplicates and missing forms before assigning a legal intake inquiry.",
        "Give each fictional inquiry one next administrative step. Check for an existing record before asking a coordinator to repeat an intake request.",
        "Four submissions leave one handoff for staff review.",
        """submission,matter_ref,duplicate,form_complete,owner_assigned,expected_queue
S01,M01,0,1,1,Review
S02,M01,1,1,0,Duplicate
S03,M02,0,0,1,Form
S04,M03,0,1,0,Assign""",
        '=IF(C2=1,"Duplicate",IF(D2=0,"Form",IF(E2=0,"Assign","Review")))',
        "Start with the duplicate flag, where 1 means a coordinator already matched the submission. S02 points to M01 and should stay out of the assignment queue. For S03 the missing form takes priority over the existing owner. Changing E5 to 1 moves S04 from Assign to Review.",
        "Should matching matter references trigger an automatic merge?",
        "Keep both submissions until a reviewer confirms the match. A second form may contain a correction. Record the decision, reviewer and timestamp separately. This sheet only routes paperwork. It cannot perform a conflicts check or establish compliance.",
        {"umnkgs": "Use submission ID as the unique key and retain the matter reference for grouping. Test with invented IDs only. The sample contains no case files, and the Notion outline needs your own review stages and access controls. Try an export grouped by matter. It will show three references for four submissions. If importing S02 changes the owner on S01, the destination is matching on matter instead of submission. Keep corrections in a dated queue until staff decide which version to retain."},
    ),
    Guide(
        "relocate-me-jobs-ops-pack",
        "Separate relocation support from remote eligibility",
        "Track relocation help and visa sponsorship separately from remote work.",
        "Build a shortlist from job descriptions you have permission to use. Track relocation, sponsorship and remote work as independent statements with a source date.",
        "Only J-14 explicitly mentions both forms of support.",
        """job,relocation,sponsorship,remote,expected_review
J-14,yes,yes,no,Shortlist
J-15,yes,unknown,yes,Verify
J-16,no,yes,yes,Outside scope
J-17,unknown,unknown,no,Verify""",
        '=IF(OR(B2="no",C2="no"),"Outside scope",IF(AND(B2="yes",C2="yes"),"Shortlist","Verify"))',
        "This search requires both relocation help and sponsorship. J-15 is remote but leaves sponsorship unanswered. Mark it Verify. J-16 lists sponsorship and explicitly excludes relocation. Changing the remote flag alone should never alter either result.",
        "How do I handle a repost with different wording?",
        "Keep the posting ID and a dated excerpt for each version. If a new description drops a promise, change that field to unknown and request a manual check. Store country restrictions separately. The shortlist records wording only and cannot establish anyone’s eligibility.",
        {"pnjpnt": "Use the pack to rehearse monitoring a positive count such as open roles per employer. Keep the text checks in your own worksheet. The numeric example cannot read vacancy descriptions or supply a live job feed. Count distinct posting IDs after grouping reposts. If J-15 is reissued with explicit sponsorship, record the wording change and move it to the shortlist. The employer still has one opening for that role. A count alert alone would miss this change."},
    ),
    Guide(
        "cold-outbound-deliverability-icp-pack",
        "Check list quality before reviewing account fit",
        "Check suppression and address validity before reviewing a company’s fit.",
        "Audit suppression, address checks and target segment separately. A company can match the customer profile while the associated contact must stay excluded.",
        "One of four fictional records reaches account review.",
        """account,suppressed,address_checked,segment_match,expected_action
AC-01,1,1,1,Exclude
AC-02,0,0,1,Hold
AC-03,0,1,0,Outside segment
AC-04,0,1,1,Review""",
        '=IF(B2<>0,"Exclude",IF(C2<>1,"Hold",IF(D2=1,"Review","Outside segment")))',
        "Use 1 for yes and 0 for no on these complete rows. Check the suppression flag first. AC-01 remains excluded regardless of fit. AC-02 needs an address check. For a regression test, change AC-04 to suppressed and confirm that the review queue empties.",
        "What happens when two exports disagree?",
        "Hold incomplete records and preserve any suppression until it is resolved against the source of record. Group by account only after reviewing contact-level exclusions. A segment match does not grant permission to contact anyone. This exercise sends nothing.",
        {"pnyxfw": "Track counts by segment and capture date in the sample structure. Retain the suppression record in your own controlled system. The three-node outline does not validate addresses, measure inbox placement or send mail. To test a fresh export, give AC-01 a second address under the same account. Verify which suppression applies to the contact and which applies to the entire company. Keep the new address on hold until both checks are resolved. Never let a newer fit score overwrite an exclusion."},
    ),
    Guide(
        "social-profile-and-post-metrics",
        "Compare engagement without mixing denominators",
        "Calculate engagement per post and by channel using reach or impressions.",
        "Use an authorized account export to compare two posts on the same channel. Keep follower counts, reach, views and impressions in separate columns.",
        "Two posts with 60 interactions can have rates of 3% and 6%.",
        """post,interactions,exposures,basis,expected_percent
FB-1,60,2000,reach,3
FB-2,60,1000,reach,6
TT-1,80,4000,views,2
TH-1,25,500,impressions,5
TH-2,8,0,impressions,Check""",
        '=IF(C2>0,ROUND(100*B2/C2,2),"Check")',
        "The first two Facebook posts share the same reach definition. The second reached half as many people with equal interactions. Keep the TikTok view rate and Threads impression rate in separate groups. A zero denominator on TH-2 should trigger a check even though the export contains eight interactions.",
        "How do I combine posts into a channel summary?",
        "Sum interactions and exposures within the same basis and time window before dividing. For FB-1 and FB-2, 120 divided by 3,000 gives 4%. Averaging 3% and 6% would give 4.5% and overstate the smaller post’s weight. Overlapping reach can count the same person twice.",
        {
            "kltowm": "Use the Facebook profile ID and capture date to group posts. Preserve reach separately from the page follower count when reviewing a change.",
            "zookrm": "For TikTok, attach the profile ID to each video export. Compare views after the same number of hours and keep repeat views distinct from unique viewers.",
            "fcdxen": "For Threads, follow one post ID over time. Apply the numeric detector to positive impression counts only and review missing observations before calculating a rate. A cumulative export needs one more step. Subtract the opening count from the closing count for each metric before dividing, or yesterday’s impressions will enter today’s denominator.",
        },
    ),
    Guide(
        "short-video-rights-and-archive-checks",
        "Check short video inventory before reuse",
        "Match short videos to master files and permission records before reuse.",
        "Reconcile a creator-owned media library against a publishing log. Keep the platform post ID, original file reference and permission record together.",
        "Two posts share one master file. Only IG-01 has a permission record for it.",
        """post,master,permission_recorded,file_present,expected_queue
IG-01,M-17,1,1,Check scope
DY-02,M-17,0,1,Hold
SC-03,M-24,1,0,Locate original
IG-04,M-29,0,0,Hold""",
        '=IF(C2<>1,"Hold",IF(D2<>1,"Locate original","Check scope"))',
        "IG-01 and DY-02 refer to the same footage. The second post lacks its own permission record, so it remains on hold. SC-03 has documentation but no archived original. Once the creator supplies the file, D4 becomes 1 and the row moves to a scope check.",
        "Is one copy enough for two platforms?",
        "Use one master reference for matching footage but retain separate versions for edits, captions and licensed audio. Review the intended channel, usage period and documented scope for each post. An available file alone does not clear reuse.",
        {
            "hngpcu": "For Instagram, match each Reel to a creator-provided original and keep the edit ID with the post. The workflow outline does not download media.",
            "uandnc": "For Douyin, use a separate platform key even when the master matches another upload. The manual detector compares positive archive counts. Obtain clips and verify permissions separately.",
            "plwkgl": "For Snapchat, keep the story ID and capture time for each authorized export. A missing snapshot requires review. It does not establish that the creator removed a story. If SC-03 reappears in a backup, compare the file with the version in the publishing log before marking it present. A still frame or caption file cannot stand in for the original.",
        },
    ),
    Guide(
        "domain-and-site-inventory",
        "Check domain changes against a site inventory",
        "Check domain renewal dates and compare the tools recorded on each site.",
        "Review an owned domain register alongside dated site inventories. Separate a renewal deadline from a change in the tools recorded on a site.",
        domain_summary(DOMAIN_EXERCISE),
        DOMAIN_EXERCISE,
        '=IF(B2<=14,"Renewal",IF(C2<>D2,"Inventory","Compare names"))',
        "Use 14 days as a worksheet reminder. Start with shop.example at zero days, then check the registrar record for catalog.example at seven days. The count on studio.example fell from eight tools to six, a 25% decline. Compare versioned exports before attributing that difference to a removal. On shop.example handle the deadline first and retain the inventory change for follow-up.",
        "Can an unchanged count hide a migration?",
        "Yes. Replace one analytics package with another and the count stays four. Compare the sets of names and versions on journal.example. Keep the source and observation date so an incomplete export can be distinguished from a confirmed change.",
        {
            "yvjml": "For the domain register, keep expiration dates and renewal status in the source sheet. Zero days remaining requires a date check outside the positive-value detector. The example cannot establish registration availability.",
            "ntqopa": "For technology inventory, feed the detector positive counts from your own software register. Keep the list of components for the name-by-name check. No live site scan is included. For studio.example, export both lists and look for names present only in the older inventory. A net drop of two can hide three departures and one addition. Check that both exports covered the same sites before assigning a migration task.",
        },
    ),
]


# Only a separately reviewed Listingrail release may add approved slugs here.
# The GitHub Pages build never uses this set.
RELEASED: frozenset[str] = frozenset()
PROFILES = json.loads(Path(__file__).with_name("pack_profiles.json").read_text())
