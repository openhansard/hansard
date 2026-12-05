from enums import ReportLinkType

# TODO: inbox round 113, item cl-links-to-empty-reports, holds these links until Royce rules on it. Deleting an entry releases its link
_LINKS_TO_EMPTY_REPORTS = (
    (
        "00075515-WA.00070101-ZZ_1##",
        "00004662-WA.00000930-WA_1##",
        ReportLinkType.CONTINUATION,
    ),
    ("tribute-1955#", "written-statement-1963#", ReportLinkType.CORRECTION),
    ("oral-answer-3311#", "written-statement-2243#", ReportLinkType.CORRECTION),
    ("oral-answer-3320#", "written-statement-2244#", ReportLinkType.CORRECTION),
    ("bill-711#", "written-statement-2498#", ReportLinkType.CORRECTION),
    ("budget-2610#", "written-statement-2644#", ReportLinkType.CORRECTION),
)
# TODO: inbox round 113, item cl-hand-kept-misprints, holds these links until Royce rules on it. Deleting an entry releases its link
_HAND_KEPT_MISPRINTS = (
    (
        "00000404-XA.00067898-ZZ_1#id003_20010309_S0002_T00041-budget#",
        "00000403-XA.00067893-ZZ_1#id010_20010308_S0003_T00031-budget#",
        ReportLinkType.CONTINUATION,
    ),
    (
        "00069019-ZZ.00050420-ZZ_1#id019_19610524_S0006_T00201-motion#",
        "00069018-ZZ.00050390-ZZ_1#id014_19610426_S0002_T00051-bill#",
        ReportLinkType.CONTINUATION,
    ),
    (
        "00069201-ZZ.00053719-ZZ_1#id019_19681218_S0002_T00061-budget#",
        "00069200-ZZ.00053698-ZZ_1#id023_19681217_S0002_T00051-budget#",
        ReportLinkType.CONTINUATION,
    ),
    ("bill-798#", "bill-797#", ReportLinkType.CONTINUATION),
    ("written-answer-18190#", "oral-answer-3701#", ReportLinkType.REPLY),
    ("written-answer-9782#", "oral-answer-2669#", ReportLinkType.REPLY),
    ("oral-answer-2937#", "clarification-1982#", ReportLinkType.CORRECTION),
    ("written-answer-na-13162#", "oral-answer-3146#", ReportLinkType.REPLY),
    ("written-answer-na-22020#", "oral-answer-3990#", ReportLinkType.REPLY),
)
# TODO: inbox round 113, item cl-hand-kept-retitled-debates, holds these links until Royce rules on it. Deleting an entry releases its link
_HAND_KEPT_RETITLED_DEBATES = (
    (
        "00000423-XA.00068239-ZZ_1#id004_20020402_S0004_T00051-president-address#",
        "00000422-XA.00068232-ZZ_1#id005_20020401_S0005_T00061-president-address#",
        ReportLinkType.CONTINUATION,
    ),
    (
        "00000425-XA.00068254-ZZ_1#id005_20020404_S0006_T00071-president-address#",
        "00000422-XA.00068232-ZZ_1#id005_20020401_S0005_T00061-president-address#",
        ReportLinkType.CONTINUATION,
    ),
    (
        "00000525-XA.00064433-ZZ_1#id012_19941101_S0002_T00031-motion#",
        "00000524-XA.00064408-ZZ_1#id033_19941031_S0006_T00192-motion#",
        ReportLinkType.CONTINUATION,
    ),
    (
        "00000526-XA.00064441-ZZ_1#id003_19941103_S0002_T00022-motion#",
        "00000524-XA.00064408-ZZ_1#id033_19941031_S0006_T00192-motion#",
        ReportLinkType.CONTINUATION,
    ),
    (
        "00068947-ZZ.00049224-ZZ_1#id004_19581218_S0002_T00171-budget#",
        "00068946-ZZ.00049219-ZZ_1#id019_19581217_S0003_T00062-budget#",
        ReportLinkType.CONTINUATION,
    ),
)
# TODO: inbox round 113, item cl-hand-kept-longer-titles, holds these links until Royce rules on it. Deleting an entry releases its link
_HAND_KEPT_LONGER_TITLES = (
    ("clarification-1785#", "oral-answer-2664#", ReportLinkType.CORRECTION),
    (
        "ministerial-statement-1701#",
        "ministerial-statement-1674#",
        ReportLinkType.CONTINUATION,
    ),
    ("written-answer-13070#", "oral-answer-3149#", ReportLinkType.REPLY),
    ("written-answer-13090#", "oral-answer-3148#", ReportLinkType.REPLY),
    ("written-answer-8448#", "oral-answer-2548#", ReportLinkType.REPLY),
    ("written-answer-9317#", "written-answer-9229#", ReportLinkType.REPLY),
    ("written-answer-9424#", "written-answer-9274#", ReportLinkType.REPLY),
    ("written-answer-9799#", "oral-answer-2664#", ReportLinkType.REPLY),
    ("written-answer-na-9714#", "written-answer-na-9485#", ReportLinkType.REPLY),
    ("written-answer-na-9830#", "oral-answer-2664#", ReportLinkType.REPLY),
)
# TODO: inbox round 113, item cl-hand-kept-reworded-titles, holds these links until Royce rules on it. Deleting an entry releases its link
_HAND_KEPT_REWORDED_TITLES = (
    ("written-answer-na-12250#", "written-answer-na-12177#", ReportLinkType.REPLY),
    ("written-answer-na-20206#", "oral-answer-3877#", ReportLinkType.REPLY),
)
# TODO: inbox round 113, item cl-flagged-continuations, holds these links until Royce rules on it. Deleting an entry releases its link
_FLAGGED_CONTINUATIONS = (
    (
        "00076513-WA.00005058-WA_3#motion#",
        "00076464-WA.00076463-WA_8#motion#",
        ReportLinkType.CONTINUATION,
    ),
    ("bill-629#", "bill-628#", ReportLinkType.CONTINUATION),
    ("bill-704#", "bill-703#", ReportLinkType.CONTINUATION),
    ("bill-816#", "bill-814#", ReportLinkType.CONTINUATION),
    ("motion-102#", "motion-93#", ReportLinkType.CONTINUATION),
    ("motion-2120#", "motion-2117#", ReportLinkType.CONTINUATION),
    ("motion-281#", "motion-93#", ReportLinkType.CONTINUATION),
    ("motion-95#", "motion-93#", ReportLinkType.CONTINUATION),
)
# TODO: inbox round 113, item cl-flagged-replies-corrections, holds these links until Royce rules on it. Deleting an entry releases its link
_FLAGGED_REPLIES_CORRECTIONS = (
    ("motion-2238#", "written-statement-2245#", ReportLinkType.CORRECTION),
    ("written-answer-148#", "ministerial-statement-55#", ReportLinkType.REPLY),
    ("written-answer-na-9077#", "oral-answer-2626#", ReportLinkType.REPLY),
)
_HELD_REPORT_LINK_KEYS = (
    *_LINKS_TO_EMPTY_REPORTS,
    *_HAND_KEPT_MISPRINTS,
    *_HAND_KEPT_RETITLED_DEBATES,
    *_HAND_KEPT_LONGER_TITLES,
    *_HAND_KEPT_REWORDED_TITLES,
    *_FLAGGED_CONTINUATIONS,
    *_FLAGGED_REPLIES_CORRECTIONS,
)


def is_report_link_held(
    source_report_id: str, target_report_id: str, link_type: ReportLinkType
) -> bool:
    return any(
        source_report_id == held_source_report_id
        and target_report_id == held_target_report_id
        and link_type == held_link_type
        for held_source_report_id, held_target_report_id, held_link_type in _HELD_REPORT_LINK_KEYS
    )
