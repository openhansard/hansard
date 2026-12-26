from dataclasses import dataclass


@dataclass(frozen=True)
class SpellingVariant:
    typed_words: str
    added_word: str
    typed_paragraph_count: int
    added_paragraph_count: int
    held_words_pattern: str = ""


# NOTE: one row for each direction: the words a reader types, separated by spaces, and the other spelling the same search reads with them, sorted by the typed words; an added form of two words is read as a phrase. The third value is set where the added spelling is indexed under a stem other words share ("organization" is indexed as "organ"): a paragraph or title then counts for it only if it holds one of those words. A direction is left out where it brings in other words, so most pairs are not symmetrical; never add a row without reading what it finds. A few rows add another ending of the same spelling ("recognizable" for "recognize"), where the index files it under its own stem. The two numbers are the paragraphs of the record that printed a typed word and that printed its twin in the other spelling, each as a whole word, counted once on 26 December 2026
SPELLING_VARIANTS: tuple[SpellingVariant, ...] = (
    SpellingVariant(
        "acclimatization acclimatize acclimatized acclimatizes acclimatizing",
        "acclimatise",
        1,
        41,
    ),
    SpellingVariant("aeroplane aeroplanes", "airplanes", 126, 54),
    SpellingVariant(
        "agonise agonised agonises agonising agonisingly", "agonizing", 62, 14
    ),
    SpellingVariant(
        "agonize agonized agonizes agonizing agonizingly", "agonising", 14, 62
    ),
    SpellingVariant("air-conditioned air-conditioning", "airconditioning", 778, 105),
    SpellingVariant("airconditioned airconditioning", "air-conditioning", 105, 778),
    SpellingVariant("airplane airplanes", "aeroplanes", 54, 126),
    SpellingVariant("aluminium", "aluminum", 98, 19),
    SpellingVariant("aluminum", "aluminium", 19, 98),
    SpellingVariant(
        "amortisation amortisations amortise amortised amortises amortising",
        "amortization",
        59,
        7,
    ),
    SpellingVariant(
        "amortization amortizations amortize amortized amortizes amortizing",
        "amortisation",
        7,
        59,
    ),
    SpellingVariant("analog analogs", "analogue", 5, 83),
    SpellingVariant(
        "analyse analysed analyser analysers analyses analysing", "analyze", 1203, 62
    ),
    SpellingVariant(
        "analyze analyzed analyzer analyzers analyzes analyzing", "analyse", 62, 1203
    ),
    SpellingVariant("annualize annualized annualizes", "annualised", 6, 98),
    SpellingVariant(
        "antagonize antagonized antagonizes antagonizing", "antagonise", 5, 31
    ),
    SpellingVariant(
        "apologize apologized apologizes apologizing", "apologise", 82, 624
    ),
    SpellingVariant(
        "archeological archeologically archeology", "archaeological", 2, 46
    ),
    SpellingVariant("archeologist archeologists", "archaeologists", 0, 6),
    SpellingVariant("armor armored armorer armorers", "armour", 2, 129),
    SpellingVariant("armories armory", "armoury", 3, 39),
    SpellingVariant("artefact artefacts", "artifacts", 98, 27),
    SpellingVariant("artifact artifacts", "artefacts", 27, 98),
    SpellingVariant(
        "authorization authorizations authorize authorized authorizer authorizes authorizing",
        "authorise",
        200,
        2661,
    ),
    SpellingVariant("ax", "axe", 0, 70),
    SpellingVariant("back-bencher back-benchers", "backbenchers", 165, 627),
    SpellingVariant("backbencher backbenchers", "back-benchers", 627, 165),
    SpellingVariant(
        "behavior behavioral behaviorally behaviorism behaviors", "behaviour", 79, 5971
    ),
    SpellingVariant(
        "behaviour behavioural behaviourally behaviourism behaviours",
        "behavior",
        5971,
        79,
    ),
    SpellingVariant("behoove behooved behooves", "behoves", 30, 66),
    SpellingVariant("behove behoved behoves", "behooves", 66, 30),
    SpellingVariant("belabor belabored belaboring belabors", "belabour", 1, 188),
    SpellingVariant("busses bussing", "buses", 0, 3724),
    SpellingVariant("buy-back buy-backs", "buyback", 149, 370),
    SpellingVariant("buyback buybacks", "buy-back", 370, 149),
    SpellingVariant("candor", "candour", 2, 48),
    SpellingVariant(
        "capitalization capitalizations capitalize capitalized capitalizes capitalizing",
        "capitalise",
        49,
        610,
    ),
    SpellingVariant("care-giver care-givers", "caregivers", 358, 4003),
    SpellingVariant("care-giving", "caregiving", 217, 2059),
    SpellingVariant("caregiver caregivers", "care-givers", 4003, 358),
    SpellingVariant("caregiving", "care-giving", 2059, 217),
    SpellingVariant("carpark", "car park", 209, 919),
    SpellingVariant("catalog cataloged cataloging catalogs", "catalogue", 2, 80),
    SpellingVariant("catalyze catalyzed catalyzes catalyzing", "catalyse", 0, 645),
    SpellingVariant(
        "categorization categorizations categorize categorized categorizes categorizing",
        "categorise",
        15,
        429,
    ),
    SpellingVariant("center centered centering centers", "centre", 159, 28046),
    SpellingVariant("centerpiece centerpieces", "centrepiece", 8, 46),
    SpellingVariant("centimeter centimeters", "centimetres", 1, 48),
    SpellingVariant(
        "centralization centralize centralized centralizes centralizing",
        "centralise",
        68,
        1132,
    ),
    SpellingVariant("centre centred centres centring", "center", 28046, 159),
    SpellingVariant("centrepiece centrepieces", "centerpiece", 46, 8),
    SpellingVariant(
        "characterisation characterisations characterise characterised characterises characterising",
        "characterize",
        523,
        31,
    ),
    SpellingVariant(
        "characterization characterizations characterize characterized characterizes characterizing",
        "characterise",
        31,
        523,
    ),
    SpellingVariant("child-care child-caring", "childcare", 89, 3608),
    SpellingVariant("childcare", "child care", 3602, 679),
    SpellingVariant("chilli chillies", "chili", 40, 8),
    SpellingVariant(
        "civilization civilizations civilize civilized civilizes civilizing",
        "civilise",
        121,
        423,
    ),
    SpellingVariant("civilizational", "civilisational", 0, 7),
    SpellingVariant("clamor clamored clamoring clamors", "clamouring", 1, 187),
    SpellingVariant(
        "co-operate co-operated co-operates co-operating co-operation co-operations",
        "cooperation",
        1328,
        5846,
    ),
    SpellingVariant(
        "co-operative co-operatively co-operatives", "cooperative", 782, 813
    ),
    SpellingVariant(
        "co-ordinate co-ordinated co-ordinates co-ordinating co-ordination co-ordinator co-ordinators",
        "coordination",
        590,
        6510,
    ),
    SpellingVariant("coffee-shop coffee-shops", "coffeeshops", 133, 436),
    SpellingVariant("coffeeshop coffeeshops", "coffee-shops", 436, 133),
    SpellingVariant(
        "colonization colonize colonized colonizer colonizers colonizes colonizing",
        "colonised",
        4,
        47,
    ),
    SpellingVariant(
        "color colorable colorant colorants colored coloreds colorful colorfully colorfulness coloring colorings colorize colorized colorizes colorizing colors",
        "colour",
        6,
        1563,
    ),
    SpellingVariant("colorless", "colourless", 0, 8),
    SpellingVariant(
        "colour colourable colourant colourants coloured coloureds colourful colourfully colourfulness colouring colourings colourize colourized colourizes colourizing colours",
        "color",
        1563,
        6,
    ),
    SpellingVariant("commercializability commercializable", "commercialisable", 0, 9),
    SpellingVariant(
        "commercialization commercializations commercialize commercialized commercializes commercializing",
        "commercialise",
        16,
        547,
    ),
    SpellingVariant(
        "compartmentalization compartmentalize compartmentalized compartmentalizes compartmentalizing",
        "compartmentalised",
        4,
        53,
    ),
    SpellingVariant(
        "computerisation computerise computerised computerises computerising",
        "computerize",
        403,
        286,
    ),
    SpellingVariant(
        "computerization computerize computerized computerizes computerizing",
        "computerise",
        286,
        403,
    ),
    SpellingVariant(
        "conceptualization conceptualizations conceptualize conceptualized conceptualizer conceptualizes conceptualizing",
        "conceptualised",
        12,
        141,
    ),
    SpellingVariant(
        "contextualization contextualize contextualized contextualizes contextualizing",
        "contextualised",
        2,
        120,
    ),
    SpellingVariant(
        "cooperate cooperated cooperates cooperating cooperation cooperations",
        "co-operation",
        5846,
        1328,
    ),
    SpellingVariant("cooperative cooperatively cooperatives", "co-operative", 813, 782),
    SpellingVariant(
        "coordinate coordinated coordinates coordinating coordination coordinator coordinators",
        "co-ordination",
        6510,
        590,
    ),
    SpellingVariant("copayment", "co-payment", 5, 574),
    SpellingVariant("councillor councillors", "councilor", 518, 11),
    SpellingVariant("councilor councilors", "councillors", 11, 518),
    SpellingVariant("counsellor counsellors", "counselor", 1546, 6),
    SpellingVariant("counselor counselors", "counsellor", 6, 1546),
    SpellingVariant("cozier", "cosier", 0, 4),
    SpellingVariant("cozies coziness cozy", "cosy", 4, 36),
    SpellingVariant(
        "criminalization criminalize criminalized criminalizes criminalizing",
        "criminalise",
        2,
        593,
    ),
    SpellingVariant(
        "criticize criticized criticizes criticizing", "criticise", 200, 1221
    ),
    SpellingVariant(
        "crystallization crystallizations crystallize crystallized crystallizes crystallizing",
        "crystallise",
        16,
        98,
    ),
    SpellingVariant("customizable", "customisable", 0, 12),
    SpellingVariant(
        "customization customizations customize customized customizes customizing",
        "customise",
        4,
        1356,
    ),
    SpellingVariant("cutoff", "cut-off", 7, 506),
    SpellingVariant("day-care", "daycare", 145, 98),
    SpellingVariant("daycare", "day care", 98, 458),
    SpellingVariant(
        "decentralisation decentralise decentralised decentralises decentralising",
        "decentralize",
        325,
        49,
    ),
    SpellingVariant(
        "decentralization decentralize decentralized decentralizes decentralizing",
        "decentralise",
        49,
        325,
    ),
    SpellingVariant(
        "decriminalization decriminalize decriminalized decriminalizes decriminalizing",
        "decriminalise",
        0,
        152,
    ),
    SpellingVariant("defense defenses", "defence", 71, 11231),
    SpellingVariant("defenseless defenselessness", "defenceless", 3, 45),
    SpellingVariant("demeanor", "demeanour", 0, 61),
    SpellingVariant(
        "demoralisation demoralise demoralised demoralises demoralising",
        "demoralized",
        187,
        22,
    ),
    SpellingVariant(
        "demoralization demoralize demoralized demoralizes demoralizing",
        "demoralised",
        22,
        187,
    ),
    SpellingVariant(
        "despatch despatched despatcher despatchers despatches despatching",
        "dispatch",
        213,
        105,
    ),
    SpellingVariant(
        "destabilisation destabilise destabilised destabilises destabilising",
        "destabilize",
        169,
        31,
    ),
    SpellingVariant(
        "destabilization destabilize destabilized destabilizes destabilizing",
        "destabilise",
        31,
        169,
    ),
    SpellingVariant("dialog dialogs", "dialogue", 0, 2493),
    SpellingVariant("diarrhea", "diarrhoea", 1, 41),
    SpellingVariant(
        "digitization digitizations digitize digitized digitizes digitizing",
        "digitisation",
        2,
        247,
    ),
    SpellingVariant("disc discs", "disk", 73, 85),
    SpellingVariant(
        "dishonor dishonorable dishonorably dishonored dishonoring dishonors",
        "dishonourable",
        0,
        220,
    ),
    SpellingVariant("disk disks", "disc", 85, 73),
    SpellingVariant(
        "disorganization disorganize disorganized disorganizing", "disorganised", 3, 31
    ),
    SpellingVariant(
        "dispatch dispatched dispatcher dispatchers dispatches dispatching",
        "despatch",
        105,
        213,
    ),
    SpellingVariant("drop-out", "dropout", 116, 103),
    SpellingVariant("drop-outs", "dropouts", 108, 110),
    SpellingVariant("dropout", "drop-out", 103, 116),
    SpellingVariant("dropouts", "drop-outs", 110, 108),
    SpellingVariant("e-mail e-mailed e-mailing e-mails", "email", 160, 1024),
    SpellingVariant("eco-system eco-systems", "ecosystem", 456, 3168),
    SpellingVariant("ecommerce", "e-commerce", 5, 986),
    SpellingVariant(
        "economize economized economizes economizing", "economise", 13, 104
    ),
    SpellingVariant("ecosystem", "eco system", 2946, 3),
    SpellingVariant("email emailed emailing emails", "e-mail", 1024, 160),
    SpellingVariant("empathize empathized empathizes empathizing", "empathise", 7, 391),
    SpellingVariant(
        "emphasise emphasised emphasises emphasising", "emphasize", 4493, 541
    ),
    SpellingVariant(
        "emphasize emphasized emphasizes emphasizing", "emphasise", 541, 4493
    ),
    SpellingVariant("enamor enamored enamoring", "enamoured", 0, 27),
    SpellingVariant("endeavor endeavored endeavoring endeavors", "endeavour", 15, 1489),
    SpellingVariant(
        "endeavour endeavoured endeavouring endeavours", "endeavor", 1489, 15
    ),
    SpellingVariant(
        "energise energised energiser energises energising", "energizer", 145, 11
    ),
    SpellingVariant(
        "energize energized energizer energizes energizing", "energise", 11, 145
    ),
    SpellingVariant("enquire enquired enquires enquiring", "inquire", 636, 568),
    SpellingVariant("enquiries enquiry", "inquiry", 593, 2820),
    SpellingVariant("epicenter epicenters", "epicentre", 2, 22),
    SpellingVariant("epitomize epitomized epitomizes epitomizing", "epitomises", 2, 38),
    SpellingVariant(
        "equalization equalize equalized equalizer equalizers equalizes equalizing",
        "equalise",
        26,
        327,
    ),
    SpellingVariant(
        "esthete esthetes esthetic esthetically esthetics", "aesthetic", 0, 393
    ),
    SpellingVariant(
        "familiarization familiarize familiarized familiarizes familiarizing",
        "familiarise",
        11,
        304,
    ),
    SpellingVariant(
        "favor favorable favorably favored favoring favors", "favour", 19, 5050
    ),
    SpellingVariant("favorite favorites favoritism", "favourite", 8, 476),
    SpellingVariant(
        "favour favourable favourably favoured favouring favours", "favor", 5050, 19
    ),
    SpellingVariant("favourite favourites favouritism", "favorite", 476, 8),
    SpellingVariant("fecal", "faecal", 1, 19),
    SpellingVariant("feces", "faeces", 2, 31),
    SpellingVariant(
        "fertilization fertilize fertilized fertilizer fertilizers fertilizes fertilizing",
        "fertilisation",
        52,
        313,
    ),
    SpellingVariant("fervor", "fervour", 0, 112),
    SpellingVariant("fetal", "foetal", 3, 29),
    SpellingVariant("fetus fetuses", "foetus", 6, 92),
    SpellingVariant("fiber fibers", "fibre", 1, 263),
    SpellingVariant(
        "finalization finalize finalized finalizes finalizing", "finalise", 154, 1227
    ),
    SpellingVariant("fine-tune fine-tuned fine-tuning", "finetune", 638, 231),
    SpellingVariant("finetune finetuned finetuning", "fine-tune", 231, 638),
    SpellingVariant(
        "flavor flavored flavorful flavoring flavorings flavors", "flavour", 6, 250
    ),
    SpellingVariant(
        "flavour flavoured flavourful flavouring flavourings flavours", "flavor", 250, 6
    ),
    SpellingVariant("foetus foetuses", "fetus", 92, 6),
    SpellingVariant(
        "formalization formalizations formalize formalized formalizes formalizing",
        "formalise",
        18,
        467,
    ),
    SpellingVariant("front-line", "frontline", 95, 1226),
    SpellingVariant("frontline", "front line", 1226, 70),
    SpellingVariant("fulltime", "full-time", 17, 3720),
    SpellingVariant("fund-raise fund-raising", "fundraising", 384, 314),
    SpellingVariant("fundraise fundraising", "fund-raising", 314, 384),
    SpellingVariant(
        "galvanise galvanised galvanises galvanising", "galvanize", 279, 24
    ),
    SpellingVariant(
        "galvanize galvanized galvanizes galvanizing", "galvanise", 24, 279
    ),
    SpellingVariant("gaol gaoled gaoling gaols", "jail", 141, 1200),
    SpellingVariant("gasses", "gases", 1, 165),
    SpellingVariant("generalizable", "generalisable", 0, 3),
    SpellingVariant(
        "generalization generalizations generalize generalized generalizes generalizing",
        "generalised",
        24,
        176,
    ),
    SpellingVariant(
        "geo-political geo-politically geo-politics", "geopolitical", 65, 885
    ),
    SpellingVariant(
        "geopolitical geopolitically geopolitics", "geo-political", 885, 65
    ),
    SpellingVariant("glamor glamorized", "glamour", 0, 47),
    SpellingVariant(
        "globalization globalize globalized globalizers globalizes globalizing",
        "globalise",
        20,
        1940,
    ),
    SpellingVariant("grueling gruelingly", "gruelling", 1, 43),
    SpellingVariant("gynaecologist gynaecologists", "gynecologists", 44, 5),
    SpellingVariant("gynecologic gynecological gynecology", "gynaecology", 3, 72),
    SpellingVariant("gynecologist gynecologists", "gynaecologists", 5, 44),
    SpellingVariant("hand-outs", "handouts", 62, 558),
    SpellingVariant("handouts", "hand-outs", 558, 62),
    SpellingVariant(
        "harbor harbored harborer harborers harboring harbors", "harbour", 8, 1090
    ),
    SpellingVariant("harborage harborages", "harbourage", 0, 7),
    SpellingVariant(
        "harbour harboured harbourer harbourers harbouring harbours", "harbor", 1090, 8
    ),
    SpellingVariant(
        "harmonisation harmonise harmonised harmonises harmonising",
        "harmonize",
        439,
        24,
    ),
    SpellingVariant(
        "harmonization harmonize harmonized harmonizes harmonizing",
        "harmonise",
        24,
        439,
    ),
    SpellingVariant("healthcare", "health care", 14617, 1801),
    SpellingVariant("high-rise", "highrise", 1144, 73),
    SpellingVariant("highrise", "high-rise", 73, 1144),
    SpellingVariant("home-owner home-owners", "homeowners", 70, 398),
    SpellingVariant("homeowner homeowners", "home-owners", 398, 70),
    SpellingVariant(
        "honor honorable honorably honored honoring honors", "honour", 7, 2896
    ),
    SpellingVariant(
        "honour honourable honourably honoured honouring honours", "honor", 2896, 7
    ),
    SpellingVariant(
        "hospitalization hospitalizations hospitalize hospitalized hospitalizes hospitalizing",
        "hospitalise",
        162,
        1253,
    ),
    SpellingVariant("humor humored humoring humors", "humour", 0, 108),
    SpellingVariant(
        "immobilization immobilize immobilized immobilizer immobilizers immobilizes immobilizing",
        "immobilised",
        4,
        47,
    ),
    SpellingVariant(
        "immunization immunizations immunize immunized immunizes immunizing",
        "immunisation",
        36,
        261,
    ),
    SpellingVariant("in-house", "inhouse", 657, 123),
    SpellingVariant("in-patient in-patients", "inpatient", 110, 551),
    SpellingVariant(
        "incentivization incentivize incentivized incentivizes incentivizing",
        "incentivise",
        2,
        1636,
    ),
    SpellingVariant("indepth", "in-depth", 19, 454),
    SpellingVariant(
        "individualization individualize individualized individualizes individualizing",
        "individualised",
        3,
        158,
    ),
    SpellingVariant(
        "industrialization industrialize industrialized industrializes industrializing",
        "industrialise",
        213,
        1285,
    ),
    SpellingVariant("inflection inflections", "inflexion", 35, 26),
    SpellingVariant("inhouse", "in-house", 123, 657),
    SpellingVariant("inpatient inpatients", "in-patient", 551, 110),
    SpellingVariant("inquire inquired inquires inquiring", "enquire", 568, 636),
    SpellingVariant("inquiries inquiry", "enquiry", 2820, 593),
    SpellingVariant(
        "institutionalisation institutionalisations institutionalise institutionalised institutionalises institutionalising",
        "institutionalize",
        439,
        59,
    ),
    SpellingVariant(
        "institutionalization institutionalizations institutionalize institutionalized institutionalizes institutionalizing",
        "institutionalise",
        59,
        439,
    ),
    SpellingVariant("inter-agency", "interagency", 575, 197),
    SpellingVariant(
        "inter-generation inter-generational", "intergenerational", 263, 219
    ),
    SpellingVariant("interagency", "inter-agency", 197, 575),
    SpellingVariant(
        "intergeneration intergenerational", "inter-generational", 219, 263
    ),
    SpellingVariant(
        "internalization internalize internalized internalizes internalizing",
        "internalise",
        10,
        258,
    ),
    SpellingVariant(
        "internationalisation internationalisations internationalise internationalised internationalisers internationalises internationalising",
        "internationalization",
        961,
        7,
    ),
    SpellingVariant(
        "internationalization internationalizations internationalize internationalized internationalizers internationalizes internationalizing",
        "internationalisation",
        7,
        961,
    ),
    SpellingVariant("island-wide", "islandwide", 592, 289),
    SpellingVariant("islandwide", "island-wide", 289, 592),
    SpellingVariant(
        "itemization itemize itemized itemizes itemizing", "itemised", 8, 107
    ),
    SpellingVariant("jail jailed jailing jails", "gaol", 1200, 141),
    SpellingVariant(
        "jeopardise jeopardised jeopardises jeopardising", "jeopardize", 387, 66
    ),
    SpellingVariant(
        "jeopardize jeopardized jeopardizes jeopardizing", "jeopardise", 66, 387
    ),
    SpellingVariant("jewelry", "jewellery", 1, 138),
    SpellingVariant("job-seeker job-seekers", "jobseekers", 88, 1139),
    SpellingVariant("jobseeker jobseekers", "job-seekers", 1139, 88),
    SpellingVariant("judgement judgemental judgements", "judgment", 1319, 2124),
    SpellingVariant("judgment judgmental judgments", "judgement", 2124, 1319),
    SpellingVariant("kampong", "kampung", 2031, 266),
    SpellingVariant("kampung", "kampong", 266, 2031),
    SpellingVariant("kilogram kilograms", "kilogrammes", 79, 153),
    SpellingVariant("kilogramme kilogrammes", "kilogram", 153, 79),
    SpellingVariant("kilometer kilometers", "kilometre", 14, 1059),
    SpellingVariant("kilometre kilometres", "kilometer", 1059, 14),
    SpellingVariant("know-how", "knowhow", 514, 28),
    SpellingVariant("knowhow", "know-how", 28, 514),
    SpellingVariant(
        "labor labored laborer laborers laboring labors", "labour", 23, 17414
    ),
    SpellingVariant(
        "labour laboured labourer labourers labouring labours", "labor", 17414, 23
    ),
    SpellingVariant("lackluster", "lacklustre", 0, 36),
    SpellingVariant(
        "legalization legalize legalized legalizes legalizing", "legalise", 28, 429
    ),
    SpellingVariant(
        "liberalization liberalizations liberalize liberalized liberalizes liberalizing",
        "liberalise",
        140,
        1489,
    ),
    SpellingVariant("license licenses", "licence", 392, 6467),
    SpellingVariant("life-long", "lifelong", 314, 2164),
    SpellingVariant("life-style life-styles", "lifestyle", 75, 2574),
    SpellingVariant("life-time", "lifetime", 100, 1068),
    SpellingVariant("lifelong", "life-long", 2164, 314),
    SpellingVariant("lifestyle", "life style", 1986, 9),
    SpellingVariant("lifetime", "life-time", 1068, 100),
    SpellingVariant("liter liters", "litre", 1, 267),
    SpellingVariant(
        "localization localize localized localizes localizing", "localised", 11, 474
    ),
    SpellingVariant("long-standing", "longstanding", 464, 215),
    SpellingVariant("longstanding", "long-standing", 215, 464),
    SpellingVariant("longterm", "long-term", 8, 10996),
    SpellingVariant("luster", "lustre", 0, 29),
    SpellingVariant(
        "maneuver maneuvered maneuvering maneuverings maneuvers",
        "maneuverable",
        17,
        394,
    ),
    SpellingVariant(
        "maneuver maneuvered maneuvering maneuverings maneuvers", "manoeuvre", 17, 394
    ),
    SpellingVariant("maneuverability maneuverable", "maneuver", 2, 16),
    SpellingVariant("maneuverability maneuverable", "manoeuvrable", 2, 16),
    SpellingVariant(
        "manoeuvrability manoeuvrable manoeuvre manoeuvred manoeuvres manoeuvring manoeuvrings",
        "maneuver",
        410,
        19,
    ),
    SpellingVariant(
        "manoeuvrability manoeuvrable manoeuvre manoeuvred manoeuvres manoeuvring manoeuvrings",
        "maneuverable",
        410,
        19,
    ),
    SpellingVariant(
        "marginalization marginalize marginalized marginalizes marginalizing",
        "marginalised",
        1,
        280,
    ),
    SpellingVariant(
        "materialization materialize materialized materializes materializing",
        "materialise",
        24,
        351,
    ),
    SpellingVariant(
        "maximization maximize maximized maximizer maximizers maximizes maximizing",
        "maximise",
        140,
        1905,
    ),
    SpellingVariant("meager meagerly", "meagre", 5, 233),
    SpellingVariant("meagre meagrely", "meager", 233, 5),
    SpellingVariant(
        "mechanization mechanize mechanized mechanizes mechanizing",
        "mechanisation",
        204,
        250,
    ),
    SpellingVariant(
        "memorization memorize memorized memorizes memorizing", "memorise", 7, 89
    ),
    SpellingVariant("milliliter milliliters", "millilitres", 1, 24),
    SpellingVariant("millimeter millimeters", "millimetres", 1, 44),
    SpellingVariant(
        "minimization minimize minimized minimizes minimizing", "minimise", 335, 4691
    ),
    SpellingVariant("misbehavior misbehaviors", "misbehaviour", 0, 59),
    SpellingVariant("misdemeanor misdemeanors", "misdemeanours", 7, 72),
    SpellingVariant("misdemeanour misdemeanours", "misdemeanor", 72, 7),
    SpellingVariant(
        "mobilization mobilizations mobilize mobilized mobilizer mobilizers mobilizes mobilizing",
        "mobilise",
        198,
        1057,
    ),
    SpellingVariant(
        "modernization modernize modernized modernizers modernizes modernizing",
        "modernise",
        99,
        555,
    ),
    SpellingVariant("mold molded molding moldings molds", "mould", 8, 383),
    SpellingVariant("moldy", "mouldy", 0, 3),
    SpellingVariant(
        "monetization monetize monetized monetizes monetizing", "monetise", 1, 445
    ),
    SpellingVariant(
        "monopolization monopolize monopolized monopolizes monopolizing",
        "monopolise",
        11,
        122,
    ),
    SpellingVariant("motor-cycle motor-cycles", "motorcycles", 96, 1055),
    SpellingVariant("motorcycle motorcycles", "motor-cycles", 1055, 96),
    SpellingVariant("motorization motorize motorized motorizing", "motorised", 0, 382),
    SpellingVariant("mould moulded moulding mouldings moulds", "mold", 383, 8),
    SpellingVariant("multi-cultural multi-culturalism", "multicultural", 368, 434),
    SpellingVariant("multi-faceted", "multifaceted", 308, 222),
    SpellingVariant("multi-lateral multi-lateralism", "multilateral", 80, 749),
    SpellingVariant("multi-national multi-nationals", "multinational", 406, 727),
    SpellingVariant("multi-racial multi-racialism", "multiracial", 1759, 832),
    SpellingVariant("multicultural multiculturalism", "multi-cultural", 434, 368),
    SpellingVariant("multifaceted", "multi-faceted", 222, 308),
    SpellingVariant("multilateral multilateralism", "multi-lateral", 749, 80),
    SpellingVariant("multinational multinationals", "multi-national", 727, 406),
    SpellingVariant("multiracial multiracialism", "multi-racial", 832, 1759),
    SpellingVariant("multireligious", "multi-religious", 15, 818),
    SpellingVariant("multistorey", "multi-storey", 11, 594),
    SpellingVariant("nation-wide", "nationwide", 294, 676),
    SpellingVariant(
        "nationalization nationalizations nationalize nationalized nationalizes nationalizing",
        "nationalise",
        14,
        217,
    ),
    SpellingVariant("nationwide", "nation-wide", 676, 294),
    SpellingVariant(
        "naturalization naturalize naturalized naturalizes naturalizing",
        "naturalised",
        27,
        191,
    ),
    SpellingVariant("neighbor neighboring neighborly neighbors", "neighbour", 19, 6368),
    SpellingVariant("neighborhood neighborhoods", "neighbourhood", 21, 4409),
    SpellingVariant("neighborliness", "neighbourliness", 0, 215),
    SpellingVariant(
        "neighbour neighbouring neighbourly neighbours", "neighbor", 6368, 19
    ),
    SpellingVariant("neighbourhood neighbourhoods", "neighborhood", 4409, 21),
    SpellingVariant(
        "neutralization neutralize neutralized neutralizes neutralizing",
        "neutralise",
        10,
        148,
    ),
    SpellingVariant("noncompliance", "non-compliance", 5, 947),
    SpellingVariant("nonprofit", "non-profit", 5, 649),
    SpellingVariant(
        "normalization normalize normalized normalizes normalizing", "normalise", 7, 344
    ),
    SpellingVariant("north-east", "northeast", 407, 181),
    SpellingVariant("northeast", "north-east", 181, 407),
    SpellingVariant("odor odors", "odour", 0, 134),
    SpellingVariant("off-shore off-shored off-shoring", "offshore", 104, 886),
    SpellingVariant("offense offenses", "offence", 14, 13391),
    SpellingVariant("offshore offshored offshoring", "off-shore", 886, 104),
    SpellingVariant("on-board on-boarded on-boarding", "onboard", 133, 620),
    SpellingVariant("on-going", "ongoing", 987, 3524),
    SpellingVariant("on-line", "online", 167, 9046),
    SpellingVariant("on-site", "onsite", 310, 300),
    SpellingVariant("onboard onboarded onboarding", "on-board", 620, 133),
    SpellingVariant("ongoing", "on-going", 3524, 987),
    SpellingVariant("online", "on-line", 9046, 167),
    SpellingVariant("onsite", "on-site", 300, 310),
    SpellingVariant(
        "optimization optimizations optimize optimized optimizes optimizing",
        "optimise",
        34,
        1490,
    ),
    SpellingVariant(
        "organisable organisation organisational organisationally organisations organise organised organiser organisers organises organising",
        "organizable",
        24231,
        2566,
    ),
    SpellingVariant(
        "organisable organisation organisational organisationally organisations organise organised organiser organisers organises organising",
        "organize",
        24231,
        2566,
        "organizable|organization|organizational|organizationally|organizations|organize|organized|organizer|organizers|organizes|organizing",
    ),
    SpellingVariant(
        "organizable organizational organizationally", "organisable", 35, 705
    ),
    SpellingVariant(
        "organizable organizational organizationally",
        "organize",
        35,
        705,
        "organizable|organization|organizational|organizationally|organizations|organize|organized|organizer|organizers|organizes|organizing",
    ),
    SpellingVariant(
        "organization organizations organize organized organizer organizers organizes organizing",
        "organise",
        2536,
        23668,
    ),
    SpellingVariant(
        "organization organizations organize organized organizer organizers organizes organizing",
        "organizational",
        2536,
        23668,
    ),
    SpellingVariant("orthopedic orthopedics", "orthopaedic", 4, 116),
    SpellingVariant(
        "ostracization ostracize ostracized ostracizes ostracizing", "ostracised", 4, 53
    ),
    SpellingVariant("out-patient out-patients", "outpatient", 93, 1785),
    SpellingVariant("outpatient outpatients", "out-patient", 1785, 93),
    SpellingVariant("over-ride over-rides over-riding", "overriding", 148, 350),
    SpellingVariant("override overrides overriding", "over-riding", 350, 148),
    SpellingVariant("paediatric paediatrics", "pediatric", 138, 11),
    SpellingVariant("paediatrician paediatricians", "pediatricians", 60, 9),
    SpellingVariant("paralyse paralysed paralyses paralysing", "paralyzed", 161, 7),
    SpellingVariant("paralyze paralyzed paralyzes paralyzing", "paralysed", 7, 161),
    SpellingVariant("parlor parlors", "parlours", 0, 108),
    SpellingVariant(
        "patronize patronized patronizes patronizing patronizingly",
        "patronise",
        39,
        233,
    ),
    SpellingVariant("pay-out", "payout", 37, 1087),
    SpellingVariant("pay-outs", "payouts", 41, 1654),
    SpellingVariant("payout", "pay-out", 1087, 37),
    SpellingVariant("payouts", "pay-outs", 1654, 41),
    SpellingVariant("pediatric pediatrics", "paediatric", 11, 138),
    SpellingVariant("pediatrician pediatricians", "paediatricians", 9, 60),
    SpellingVariant(
        "penalization penalize penalized penalizes penalizing", "penalise", 138, 1282
    ),
    SpellingVariant("percent", "per cent", 751, 3424),
    SpellingVariant(
        "personalization personalize personalized personalizes personalizing",
        "personalise",
        28,
        532,
    ),
    SpellingVariant("phoney", "phony", 292, 6),
    SpellingVariant("phony", "phoney", 6, 292),
    SpellingVariant(
        "polarization polarizations polarize polarized polarizes polarizing",
        "polarisation",
        33,
        312,
    ),
    SpellingVariant("policy-holder policy-holders", "policyholders", 43, 697),
    SpellingVariant("policy-maker policy-makers", "policymakers", 139, 197),
    SpellingVariant("policy-making", "policymaking", 240, 144),
    SpellingVariant("policyholder policyholders", "policy-holders", 697, 43),
    SpellingVariant("policymaker policymakers", "policy-makers", 197, 139),
    SpellingVariant("policymaking", "policy making", 144, 126),
    SpellingVariant(
        "politicization politicize politicized politicizes politicizing",
        "politicised",
        12,
        281,
    ),
    SpellingVariant(
        "popularization popularize popularized popularizes popularizing",
        "popularise",
        11,
        92,
    ),
    SpellingVariant("post-graduate post-graduates", "postgraduate", 266, 363),
    SpellingVariant("postgraduate postgraduates", "post-graduate", 363, 266),
    SpellingVariant("pre-requisite pre-requisites", "prerequisite", 151, 308),
    SpellingVariant("pre-school pre-schools", "preschool", 1543, 2490),
    SpellingVariant("pre-schoolers", "preschoolers", 71, 123),
    SpellingVariant("prerequisite prerequisites", "pre-requisite", 308, 151),
    SpellingVariant("preschool", "pre school", 1785, 0),
    SpellingVariant("preschoolers", "pre-schoolers", 123, 71),
    SpellingVariant(
        "pressurization pressurize pressurized pressurizes pressurizing",
        "pressurised",
        16,
        109,
    ),
    SpellingVariant("pretense pretenses", "pretence", 8, 129),
    SpellingVariant(
        "prioritization prioritize prioritized prioritizes prioritizing",
        "prioritise",
        9,
        1761,
    ),
    SpellingVariant("privatizable", "privatisable", 0, 2),
    SpellingVariant(
        "privatization privatizations privatize privatized privatizes privatizing",
        "privatise",
        206,
        950,
    ),
    SpellingVariant("pro-active pro-actively pro-activity", "proactive", 186, 2893),
    SpellingVariant("proactive proactively proactivity", "pro-active", 2893, 186),
    SpellingVariant(
        "professionalization professionalize professionalized professionalizes professionalizing",
        "professionalise",
        3,
        256,
    ),
    SpellingVariant("program programs", "programme", 227, 43132),
    SpellingVariant(
        "publicize publicized publicizes publicizing", "publicise", 108, 983
    ),
    SpellingVariant(
        "radicalization radicalizations radicalize radicalized radicalizes radicalizing",
        "radicalise",
        1,
        526,
    ),
    SpellingVariant("randomize randomized randomizes randomizing", "randomised", 3, 35),
    SpellingVariant("rationalizable", "rationalisable", 0, 1),
    SpellingVariant(
        "rationalization rationalizations rationalize rationalized rationalizes rationalizing",
        "rationalise",
        46,
        674,
    ),
    SpellingVariant("re-consider re-considered re-considering", "reconsider", 77, 1194),
    SpellingVariant(
        "re-design re-designed re-designing re-designs", "redesign", 190, 1932
    ),
    SpellingVariant(
        "re-develop re-developed re-developing re-development re-developments",
        "redevelopment",
        102,
        2539,
    ),
    SpellingVariant("re-employed re-employment", "reemployment", 2015, 34),
    SpellingVariant(
        "re-integrate re-integrated re-integrating re-integration",
        "reintegration",
        167,
        600,
    ),
    SpellingVariant("re-look re-looked re-looking", "relook", 146, 529),
    SpellingVariant("re-open re-opened re-opening re-opens", "reopening", 225, 669),
    SpellingVariant(
        "re-organisation re-organise re-organised re-organises re-organising",
        "reorganisation",
        139,
        1005,
    ),
    SpellingVariant("re-skill re-skilled re-skilling", "reskill", 213, 1087),
    SpellingVariant("re-train re-trained re-training", "retraining", 192, 1537),
    SpellingVariant(
        "realisable realisation realisations realise realised realises realising",
        "realize",
        6692,
        789,
    ),
    SpellingVariant(
        "realizable realization realizations realize realized realizes realizing",
        "realise",
        789,
        6692,
    ),
    SpellingVariant("realtime", "real-time", 8, 474),
    SpellingVariant(
        "recognisable recognisably recognise recognised recognises recognising",
        "recognizable",
        14973,
        683,
    ),
    SpellingVariant(
        "recognisable recognisably recognise recognised recognises recognising",
        "recognize",
        14973,
        683,
    ),
    SpellingVariant("recognizable recognizably", "recognisable", 6, 58),
    SpellingVariant("recognizable recognizably", "recognize", 6, 58),
    SpellingVariant(
        "recognize recognized recognizes recognizing", "recognise", 677, 14919
    ),
    SpellingVariant(
        "recognize recognized recognizes recognizing", "recognizable", 677, 14919
    ),
    SpellingVariant("reconsider reconsidered reconsidering", "re-consider", 1194, 77),
    SpellingVariant(
        "redesign redesigned redesigning redesigns", "re-design", 1932, 190
    ),
    SpellingVariant(
        "redevelop redeveloped redeveloping redevelopment redevelopments",
        "re-development",
        2539,
        102,
    ),
    SpellingVariant("reemployed reemployment", "re-employment", 34, 2015),
    SpellingVariant("reenact", "re-enact", 7, 165),
    SpellingVariant(
        "regularization regularize regularized regularizes regularizing",
        "regularise",
        11,
        236,
    ),
    SpellingVariant(
        "reintegrate reintegrated reintegrating reintegration",
        "re-integration",
        600,
        167,
    ),
    SpellingVariant("relook relooked relooking", "re-look", 529, 146),
    SpellingVariant("reopen reopened reopening reopens", "re-opening", 669, 225),
    SpellingVariant(
        "reorganisation reorganisations reorganise reorganised reorganises reorganising",
        "re-organisation",
        1006,
        71,
    ),
    SpellingVariant(
        "reorganisation reorganisations reorganise reorganised reorganises reorganising",
        "reorganization",
        1006,
        71,
    ),
    SpellingVariant(
        "reorganization reorganizations reorganize reorganized reorganizes reorganizing",
        "reorganisation",
        71,
        1006,
    ),
    SpellingVariant("reorganizational", "reorganisational", 0, 5),
    SpellingVariant("reskill reskilled reskilling", "re-skill", 1087, 213),
    SpellingVariant("retrain retrained retraining", "re-training", 1537, 192),
    SpellingVariant(
        "revitalisation revitalise revitalised revitalises revitalising",
        "revitalize",
        298,
        16,
    ),
    SpellingVariant(
        "revitalization revitalize revitalized revitalizes revitalizing",
        "revitalise",
        16,
        298,
    ),
    SpellingVariant(
        "revolutionise revolutionised revolutionises revolutionising",
        "revolutionize",
        54,
        6,
    ),
    SpellingVariant(
        "revolutionize revolutionized revolutionizes revolutionizing",
        "revolutionised",
        6,
        54,
    ),
    SpellingVariant("rigor rigors", "rigour", 7, 395),
    SpellingVariant("roll-out", "rollout", 304, 270),
    SpellingVariant("rollout", "roll-out", 270, 304),
    SpellingVariant("rumor rumored rumors", "rumour", 0, 536),
    SpellingVariant(
        "sanitization sanitize sanitized sanitizer sanitizers sanitizes sanitizing",
        "sanitisers",
        11,
        120,
    ),
    SpellingVariant("savior saviors", "saviour", 0, 30),
    SpellingVariant("savor savored savoring savors", "savour", 0, 22),
    SpellingVariant(
        "sceptic sceptical sceptically scepticism sceptics", "skeptic", 317, 64
    ),
    SpellingVariant(
        "scrutinisation scrutinise scrutinised scrutiniser scrutinises scrutinising",
        "scrutinize",
        678,
        75,
    ),
    SpellingVariant(
        "scrutinization scrutinize scrutinized scrutinizer scrutinizes scrutinizing",
        "scrutinise",
        75,
        678,
    ),
    SpellingVariant("second-hand", "secondhand", 609, 89),
    SpellingVariant("secondhand", "second-hand", 89, 609),
    SpellingVariant(
        "sensationalization sensationalize sensationalized sensationalizes sensationalizing",
        "sensationalised",
        3,
        40,
    ),
    SpellingVariant(
        "sensitization sensitizations sensitize sensitized sensitizes sensitizing",
        "sensitise",
        2,
        119,
    ),
    SpellingVariant("set-up", "setup", 474, 124),
    SpellingVariant("setup", "set-up", 124, 474),
    SpellingVariant("shariah", "syariah", 81, 647),
    SpellingVariant(
        "signalization signalize signalized signalizes signalizing",
        "signalised",
        24,
        135,
    ),
    SpellingVariant("sizable sizably", "sizeable", 198, 537),
    SpellingVariant("sizeable sizeably", "sizable", 537, 198),
    SpellingVariant(
        "skeptic skeptical skeptically skepticism skeptics", "sceptic", 64, 317
    ),
    SpellingVariant("slow-down", "slowdown", 52, 766),
    SpellingVariant("slowdown", "slow-down", 766, 52),
    SpellingVariant(
        "socialization socialize socialized socializes socializing",
        "socialise",
        12,
        334,
    ),
    SpellingVariant("socio-economic", "socioeconomic", 740, 144),
    SpellingVariant("socioeconomic", "socio-economic", 144, 740),
    SpellingVariant(
        "solemnization solemnizations solemnize solemnized solemnizer solemnizers solemnizes solemnizing",
        "solemnisation",
        67,
        161,
    ),
    SpellingVariant("somber", "sombre", 2, 59),
    SpellingVariant("south-east", "southeast", 685, 1912),
    SpellingVariant("southeast", "south-east", 1912, 685),
    SpellingVariant(
        "specialization specializations specialize specialized specializes specializing",
        "specialise",
        147,
        2697,
    ),
    SpellingVariant("specter specters", "spectre", 2, 84),
    SpellingVariant("spelled", "spelt", 43, 757),
    SpellingVariant(
        "stabilization stabilize stabilized stabilizer stabilizers stabilizes stabilizing",
        "stabilise",
        70,
        1276,
    ),
    SpellingVariant("stall-holder stall-holders", "stallholders", 50, 1093),
    SpellingVariant("stallholder stallholders", "stall-holders", 1093, 50),
    SpellingVariant(
        "standardization standardize standardized standardizes standardizing",
        "standardise",
        42,
        957,
    ),
    SpellingVariant("start-up", "startup", 538, 430),
    SpellingVariant("start-ups", "startups", 631, 768),
    SpellingVariant("startup", "start-up", 430, 538),
    SpellingVariant("startups", "start-ups", 768, 631),
    SpellingVariant(
        "sterilization sterilizations sterilize sterilized sterilizer sterilizers sterilizes sterilizing",
        "sterilisation",
        255,
        251,
    ),
    SpellingVariant(
        "stigmatization stigmatizations stigmatize stigmatized stigmatizes stigmatizing",
        "stigmatisation",
        8,
        265,
    ),
    SpellingVariant("sub-clause sub-clauses", "subclause", 458, 66),
    SpellingVariant("sub-head sub-heads", "subhead", 631, 4908),
    SpellingVariant("sub-section sub-sections", "subsection", 117, 1537),
    SpellingVariant("subclause subclauses", "sub-clause", 66, 458),
    SpellingVariant("subhead subheads", "sub-head", 4908, 631),
    SpellingVariant("subsection subsections", "sub-section", 1537, 117),
    SpellingVariant(
        "subsidization subsidize subsidized subsidizer subsidizers subsidizes subsidizing",
        "subsidise",
        502,
        5258,
    ),
    SpellingVariant("sulfur sulfurous", "sulphur", 2, 107),
    SpellingVariant(
        "summarise summarised summarises summarising", "summarize", 758, 58
    ),
    SpellingVariant(
        "summarize summarized summarizes summarizing", "summarise", 58, 758
    ),
    SpellingVariant("syariah", "shariah", 647, 81),
    SpellingVariant(
        "symbolize symbolized symbolizes symbolizing", "symbolises", 18, 115
    ),
    SpellingVariant(
        "sympathise sympathised sympathiser sympathisers sympathises sympathising",
        "sympathize",
        411,
        76,
    ),
    SpellingVariant(
        "sympathize sympathized sympathizer sympathizers sympathizes sympathizing",
        "sympathise",
        76,
        411,
    ),
    SpellingVariant(
        "synchronization synchronize synchronized synchronizes synchronizing",
        "synchronised",
        11,
        114,
    ),
    SpellingVariant(
        "synthesise synthesised synthesiser synthesisers synthesises synthesising",
        "synthesize",
        36,
        11,
    ),
    SpellingVariant(
        "synthesize synthesized synthesizer synthesizers synthesizes synthesizing",
        "synthesise",
        11,
        36,
    ),
    SpellingVariant("theater theaters", "theatre", 2, 1003),
    SpellingVariant("time-frame time-frames", "timeframe", 102, 685),
    SpellingVariant("timeframe", "time frame", 640, 198),
    SpellingVariant("trade-off", "tradeoff", 305, 24),
    SpellingVariant("trade-offs", "tradeoffs", 801, 98),
    SpellingVariant("tradeoff", "trade-off", 24, 305),
    SpellingVariant("tradeoffs", "trade-offs", 98, 801),
    SpellingVariant(
        "traumatization traumatize traumatized traumatizes traumatizing",
        "traumatised",
        2,
        101,
    ),
    SpellingVariant("trialed trialing", "trialling", 31, 120),
    SpellingVariant(
        "trivialization trivialize trivialized trivializes trivializing",
        "trivialise",
        2,
        82,
    ),
    SpellingVariant("tumor tumors", "tumour", 2, 37),
    SpellingVariant("unauthorised", "unauthorized", 1304, 54),
    SpellingVariant("unauthorized", "unauthorised", 54, 1304),
    SpellingVariant(
        "under-estimate under-estimated under-estimates under-estimating under-estimation",
        "underestimate",
        166,
        363,
    ),
    SpellingVariant(
        "underestimate underestimated underestimates underestimating underestimation",
        "under-estimate",
        363,
        166,
    ),
    SpellingVariant(
        "underutilization underutilized underutilizing", "underutilised", 1, 68
    ),
    SpellingVariant("unfavorable unfavorably", "unfavourable", 2, 285),
    SpellingVariant("unrecognizable unrecognizably", "unrecognisable", 1, 12),
    SpellingVariant("unrecognized", "unrecognised", 1, 31),
    SpellingVariant("unsavory", "unsavoury", 3, 53),
    SpellingVariant("up-skill up-skilled up-skilling", "upskill", 99, 1782),
    SpellingVariant("upskill upskilled upskilling", "up-skill", 1782, 99),
    SpellingVariant(
        "urbanization urbanize urbanized urbanizes urbanizing", "urbanisation", 29, 342
    ),
    SpellingVariant("utilizable", "utilisable", 0, 0),
    SpellingVariant(
        "utilization utilizations utilize utilized utilizes utilizing",
        "utilise",
        342,
        3747,
    ),
    SpellingVariant("vandalize vandalized vandalizes vandalizing", "vandalised", 2, 44),
    SpellingVariant("vapor vapors", "vapour", 0, 36),
    SpellingVariant(
        "victimization victimizations victimize victimized victimizers victimizes victimizing",
        "victimised",
        22,
        260,
    ),
    SpellingVariant("vigor", "vigour", 3, 165),
    SpellingVariant(
        "visualization visualizations visualize visualized visualizes visualizing",
        "visualise",
        17,
        114,
    ),
    SpellingVariant("week-end week-ends", "weekend", 53, 1258),
    SpellingVariant("weekend weekends", "week-end", 1258, 53),
    SpellingVariant("well-being", "wellbeing", 5584, 121),
    SpellingVariant("wellbeing", "well-being", 121, 5584),
    SpellingVariant("whistle-blow whistle-blowing", "whistleblowing", 130, 55),
    SpellingVariant("whistle-blower whistle-blowers", "whistleblowers", 106, 73),
    SpellingVariant("whistleblow whistleblowing", "whistle-blowing", 55, 130),
    SpellingVariant("whistleblower whistleblowers", "whistle-blowers", 73, 106),
    SpellingVariant("whole-hearted whole-heartedly", "wholeheartedly", 85, 654),
    SpellingVariant("wholehearted wholeheartedly", "whole-heartedly", 654, 85),
    SpellingVariant("willful willfully", "wilful", 46, 385),
    SpellingVariant("work-life", "worklife", 943, 38),
    SpellingVariant("worklife", "work-life", 38, 943),
    SpellingVariant("world-wide", "worldwide", 281, 1089),
    SpellingVariant("worldclass", "world-class", 5, 1281),
    SpellingVariant("worldwide", "world wide", 1089, 61),
)
