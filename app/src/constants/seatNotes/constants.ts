import { DatePrecision, SeatEventKind } from '@/constants/people/enums'
import type { SeatNote } from '@/types/people/interfaces'

const ELD_BY_ELECTIONS_URL = 'https://www.eld.gov.sg/elections_past_by.html'

const AHMAD_BIN_IBRAHIM_PERSON_ID = 508

const AHMAD_HALEEM_PERSON_ID = 98

const ANG_NAM_PIAU_PERSON_ID = 3

const BAHARUDIN_BIN_MOHAMED_ARIFF_PERSON_ID = 548

const BALAJI_SADASIVAN_PERSON_ID = 279

const BERNARD_CHEN_TIEN_LAP_PERSON_ID = 100

const BUANG_BIN_OMAR_JUNID_PERSON_ID = 7

const CHAN_CHOY_SIONG_PERSON_ID = 9

const CHENG_LI_HUI_PERSON_ID = 380

const CHEW_CHIN_HAN_PERSON_ID = 11

const CHEW_SWEE_KEE_PERSON_ID = 504

const CHIANG_HAI_DING_PERSON_ID = 66

const CHIA_THYE_POH_PERSON_ID = 12

const CHIO_CHENG_THUN_PERSON_ID = 13

const CHOO_WEE_KHIANG_PERSON_ID = 167

const CHOR_YEOK_ENG_PERSON_ID = 14

const C_V_DEVAN_NAIR_PERSON_ID = 99

const DANIEL_GOH_PEI_SIONG_PERSON_ID = 388

const DAVID_MARSHALL_PERSON_ID = 499

const DAVID_ONG_KIM_HUAT_PERSON_ID = 356

const EUGENE_YAP_GIAU_CHENG_PERSON_ID = 117

const FONG_KIM_HENG_PERSON_ID = 17

const GOH_CHOK_TONG_PERSON_ID = 101

const HALIMAH_YACOB_PERSON_ID = 257

const HON_SUI_SEN_PERSON_ID = 71

const HOWE_YOON_CHONG_PERSON_ID = 102

const HO_KAH_LEONG_PERSON_ID = 23

const IVAN_BAPTIST_PERSON_ID = 89

const J_B_JEYARETNAM_PERSON_ID = 123

const KOH_LIP_LIN_PERSON_ID = 103

const KOO_YOUNG_PERSON_ID = 26

const KOW_KEE_SENG_PERSON_ID = 27

const LEE_KHOON_CHOY_PERSON_ID = 28

const LEE_KUAN_YEW_PERSON_ID = 29

const LEE_LI_LIAN_PERSON_ID = 350

const LEE_TECK_HIM_PERSON_ID = 30

const LEE_TEE_TONG_PERSON_ID = 31

const LEON_PERERA_PERSON_ID = 403

const LIM_CHEE_ONN_PERSON_ID = 105

const LIM_CHENG_LOCK_PERSON_ID = 32

const LIM_GUAN_HOO_PERSON_ID = 33

const LIM_HUAN_BOON_PERSON_ID = 565

const LIM_SOO_PENG_PERSON_ID = 35

const LOH_MIAW_GONG_PERSON_ID = 37

const MATTHIAS_YAO_CHIH_PERSON_ID = 207

const MICHAEL_PALMER_PERSON_ID = 310

const MUHAMMAD_FAISHAL_IBRAHIM_PERSON_ID = 309

const MURALI_PILLAI_PERSON_ID = 398

const NG_YEOW_CHONG_PERSON_ID = 41

const N_GOVINDASAMY_PERSON_ID = 70

const ONG_CHIT_CHUNG_PERSON_ID = 178

const ONG_ENG_GUAN_PERSON_ID = 511

const ONG_LIAN_TENG_PERSON_ID = 42

const ONG_SOO_CHUAN_PERSON_ID = 77

const ONG_TENG_CHEONG_PERSON_ID = 95

const OTHMAN_BIN_HARON_EUSOFE_PERSON_ID = 129

const PHEY_YEW_KOK_PERSON_ID = 96

const PNG_ENG_HUAT_PERSON_ID = 359

const POH_BER_LIAK_PERSON_ID = 45

const P_GOVINDASWAMY_PERSON_ID = 21

const P_SELVADURAI_PERSON_ID = 50

const RAEESAH_KHAN_PERSON_ID = 443

const RAJ_JOSHUA_THOMAS_PERSON_ID = 453

const ROHAN_BIN_KAMIS_PERSON_ID = 109

const SOH_GHEE_SOON_PERSON_ID = 550

const SYED_HARUN_ALHABSYI_PERSON_ID = 414

const S_ISWARAN_PERSON_ID = 221

const S_RAMASWAMY_PERSON_ID = 49

const S_T_BANI_PERSON_ID = 4

const TANG_SEE_CHIM_PERSON_ID = 54

const TAN_CHENG_TONG_PERSON_ID = 53

const TAN_CHUAN_JIN_PERSON_ID = 366

const TAN_H_H_AUGUSTINE_PERSON_ID = 83

const TAY_BOON_TOO_PERSON_ID = 55

const TAY_ENG_SOON_PERSON_ID = 132

const TEH_CHEANG_WAN_PERSON_ID = 115

const TEONG_ENG_SIONG_PERSON_ID = 57

const TEO_CHEE_HEAN_PERSON_ID = 202

const TEO_HUP_TECK_PERSON_ID = 56

const THARMAN_SHANMUGARATNAM_PERSON_ID = 282

const TONY_TAN_KENG_YAM_PERSON_ID = 113

const WEE_TOON_BOON_PERSON_ID = 59

const YAW_SHIN_LEONG_PERSON_ID = 373

const YEOH_GHIM_SENG_PERSON_ID = 62

const YEO_CHOO_KOK_PERSON_ID = 85

const YEO_TOON_CHIA_PERSON_ID = 86

const YONG_NYUK_LIN_PERSON_ID = 63

export const PERSON_ID_TO_SEAT_NOTES: Partial<Record<number, SeatNote[]>> = {
  [AHMAD_BIN_IBRAHIM_PERSON_ID]: [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1959,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1962-08-21',
          status: 'seat vacant',
          event: 'Died, as the Speaker told the House on 5 September 1962.',
          source: {
            reportSlug:
              '00069085-ZZ.00051285-ZZ_1#id003_19620905_S0006_T00071-speaker',
          },
        },
      ],
    },
  ],
  [AHMAD_HALEEM_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1979-01-19',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 March 1979.',
          source: {
            reportSlug:
              '00069377-ZZ.00057288-ZZ_1#id005_19790305_S0008_T00431-speaker',
          },
        },
      ],
    },
  ],
  [ANG_NAM_PIAU_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1967-03-07',
          status: 'elected',
          event: 'A by-election was held for Thomson.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [BAHARUDIN_BIN_MOHAMED_ARIFF_PERSON_ID]: [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1959,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1961-04-20',
          status: 'seat vacant',
          event: 'Died, as the Speaker told the House on 26 April 1961.',
          source: {
            reportSlug:
              '00069018-ZZ.00050377-ZZ_1#id002_19610426_S0007_T00211-speaker',
          },
        },
      ],
    },
  ],
  [BALAJI_SADASIVAN_PERSON_ID]: [
    {
      parliamentNumber: 11,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2010-09-27',
          status: 'seat vacant',
          event: 'Died, as the Speaker told the House on 18 October 2010.',
          source: { reportSlug: '00075686-WA.00074484-ZZ_1' },
        },
      ],
    },
  ],
  [BERNARD_CHEN_TIEN_LAP_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1977-05-14',
          status: 'elected',
          event: 'A by-election was held for Radin Mas.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [BUANG_BIN_OMAR_JUNID_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1970-03-31',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 7 May 1970.',
          source: {
            reportSlug:
              '00069225-ZZ.00054284-ZZ_1#id005_19700507_S0009_T00251-speaker',
          },
        },
      ],
    },
  ],
  [CHAN_CHOY_SIONG_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1970-03-31',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 7 May 1970.',
          source: {
            reportSlug:
              '00069225-ZZ.00054284-ZZ_1#id005_19700507_S0009_T00251-speaker',
          },
        },
      ],
    },
  ],
  [CHENG_LI_HUI_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2023-07-17',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 2 August 2023.',
          source: { reportSlug: 'speaker-2233' },
        },
      ],
    },
  ],
  [CHEW_CHIN_HAN_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1967-02-24',
          status: 'elected',
          event:
            'This was nomination day for the Tampines by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [CHEW_SWEE_KEE_PERSON_ID]: [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1955,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1959-03-03',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 4 March 1959.',
          source: {
            reportSlug:
              '00068954-ZZ.00049376-ZZ_1#id002_19590304_S0008_T00141-speaker',
          },
        },
      ],
    },
  ],
  [CHIANG_HAI_DING_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1970-04-18',
          status: 'elected',
          event: 'A by-election was held for Ulu Pandan.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [CHIA_THYE_POH_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-10-18',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 26 October 1966.',
          source: {
            reportSlug:
              '00069149-ZZ.00052536-ZZ_1#id004_19661026_S0008_T00391-speaker',
          },
        },
      ],
    },
  ],
  [CHIO_CHENG_THUN_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-02-23',
          isDateUpperBound: true,
          status: 'seat vacant',
          event:
            'The Speaker told the House on 23 February 1966 that the seat had become vacant.',
          source: {
            reportSlug:
              '00069144-ZZ.00055836-ZZ_1#id006_19660223_S0010_T00301-speaker',
          },
        },
      ],
    },
  ],
  [CHOO_WEE_KHIANG_PERSON_ID]: [
    {
      parliamentNumber: 9,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1999-06-02',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 6 July 1999.',
          source: {
            reportSlug:
              '00000360-XA.00066908-ZZ_1#id004_19990706_S0009_T00401-speaker',
          },
        },
      ],
    },
  ],
  [CHOR_YEOK_ENG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1966-11-02',
          status: 'elected',
          event:
            'This was nomination day for the Bukit Timah by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [C_V_DEVAN_NAIR_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1979-02-10',
          status: 'elected',
          event: 'A by-election was held for Anson.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 5,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1981-10-13',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Deputy Speaker told the House on 23 October 1981.',
          source: {
            reportSlug:
              '00069427-ZZ.00058219-ZZ_1#id005_19811023_S0004_T00081-deputy-speaker',
          },
        },
      ],
    },
  ],
  [DANIEL_GOH_PEI_SIONG_PERSON_ID]: [
    {
      parliamentNumber: 13,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '2016-02-04',
          status: 'elected',
          event:
            'Declared elected, as the Speaker told the House on 29 February 2016.',
          source: { reportSlug: 'admin-oaths-670' },
        },
      ],
    },
  ],
  [DAVID_MARSHALL_PERSON_ID]: [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1955,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1957-04-30',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 22 May 1957.',
          source: {
            reportSlug:
              '00068910-ZZ.00048214-ZZ_1#id004_19570522_S0008_T00371-speaker',
          },
        },
      ],
    },
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1959,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1961-07-15',
          status: 'elected',
          event: 'A by-election was held for Anson.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [DAVID_ONG_KIM_HUAT_PERSON_ID]: [
    {
      parliamentNumber: 13,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2016-03-12',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 14 March 2016.',
          source: { reportSlug: 'speaker-681' },
        },
      ],
    },
  ],
  [EUGENE_YAP_GIAU_CHENG_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1979-02-10',
          status: 'elected',
          event: 'A by-election was held for Mountbatten.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [FONG_KIM_HENG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-10-18',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 26 October 1966.',
          source: {
            reportSlug:
              '00069149-ZZ.00052536-ZZ_1#id004_19661026_S0008_T00391-speaker',
          },
        },
      ],
    },
  ],
  [GOH_CHOK_TONG_PERSON_ID]: [
    {
      parliamentNumber: 8,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1992-12-01',
          status: 'seat vacant',
          event: 'Resigned the seat.',
          source: {
            url: 'https://www.nlb.gov.sg/main/article-detail?cmsuuid=e2bbac23-0619-4167-9fab-1e98c3fc3700',
          },
        },
        {
          kind: SeatEventKind.ENTERED,
          date: '1992-12-19',
          status: 're-elected',
          event: 'A by-election was held for Marine Parade.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [HALIMAH_YACOB_PERSON_ID]: [
    {
      parliamentNumber: 13,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2017-08-07',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Clerk told the House on 11 September 2017.',
          source: { reportSlug: 'Miscellaneous-992' },
        },
      ],
    },
  ],
  [HON_SUI_SEN_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1970-04-08',
          status: 'elected',
          event:
            'This was nomination day for the Havelock by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 5,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1983-10-14',
          status: 'seat vacant',
          event:
            'Died, as the Deputy Speaker told the House on 20 December 1983.',
          source: {
            reportSlug:
              '00069456-ZZ.00058894-ZZ_1#id004_19831220_S0010_T00451-speaker',
          },
        },
      ],
    },
  ],
  [HOWE_YOON_CHONG_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1979-02-10',
          status: 'elected',
          event: 'A by-election was held for Potong Pasir.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [HO_KAH_LEONG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1966-11-02',
          status: 'elected',
          event:
            'This was nomination day for the Jurong by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [IVAN_BAPTIST_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1979-01-19',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 March 1979.',
          source: {
            reportSlug:
              '00069377-ZZ.00057288-ZZ_1#id005_19790305_S0008_T00431-speaker',
          },
        },
      ],
    },
  ],
  [J_B_JEYARETNAM_PERSON_ID]: [
    {
      parliamentNumber: 5,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1981-10-31',
          status: 'elected',
          event: 'A by-election was held for Anson.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 6,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1986-11-10',
          status: 'seat vacant',
          event:
            'Disqualified from Parliament, as the Speaker told the House on 9 December 1986.',
          source: {
            reportSlug:
              '00069525-ZZ.00060244-ZZ_1#id004_19861209_S0007_T00241-speaker',
          },
        },
      ],
    },
    {
      parliamentNumber: 9,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2001-07-23',
          status: 'seat vacant',
          event:
            'The seat became vacant because of bankruptcy, as the Speaker told the House on 25 July 2001.',
          source: {
            reportSlug:
              '00000415-XA.00068082-ZZ_1#id003_20010725_S0004_T00131-misc',
          },
        },
      ],
    },
  ],
  [KOH_LIP_LIN_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1979-01-31',
          status: 'elected',
          event:
            'This was nomination day for the Nee Soon by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [KOO_YOUNG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-10-28',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 December 1966.',
          source: {
            reportSlug:
              '00069150-ZZ.00052578-ZZ_1#id005_19661205_S0009_T00451-speaker',
          },
        },
      ],
    },
  ],
  [KOW_KEE_SENG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-02-23',
          isDateUpperBound: true,
          status: 'seat vacant',
          event:
            'The Speaker told the House on 23 February 1966 that the seat had become vacant.',
          source: {
            reportSlug:
              '00069144-ZZ.00055836-ZZ_1#id006_19660223_S0010_T00301-speaker',
          },
        },
      ],
    },
  ],
  [LEE_KHOON_CHOY_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1965-07-10',
          status: 'elected',
          event:
            'A by-election was held for Hong Lim in the Assembly elected in 1963. That Assembly became the First Parliament in December 1965.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [LEE_KUAN_YEW_PERSON_ID]: [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1955,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1957-04-30',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 22 May 1957.',
          source: {
            reportSlug:
              '00068910-ZZ.00048214-ZZ_1#id004_19570522_S0008_T00371-speaker',
          },
        },
        {
          kind: SeatEventKind.ENTERED,
          date: '1957-06-29',
          status: 're-elected',
          event: 'A by-election was held for Tanjong Pagar.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 12,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2015-03-23',
          status: 'seat vacant',
          event: 'Died, as the Speaker told the House on 26 March 2015.',
          source: { reportSlug: 'tribute-481' },
        },
      ],
    },
  ],
  [LEE_LI_LIAN_PERSON_ID]: [
    {
      parliamentNumber: 12,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '2013-01-26',
          status: 'elected',
          event: 'A by-election was held for Punggol East.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 13,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2016-01-29',
          status: 'seat vacant',
          event:
            'Parliament declared that the seat had become vacant because the oath of allegiance had not been taken.',
          source: { reportSlug: 'motion-667' },
        },
      ],
    },
  ],
  [LEE_TECK_HIM_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1970-03-31',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 7 May 1970.',
          source: {
            reportSlug:
              '00069225-ZZ.00054284-ZZ_1#id005_19700507_S0009_T00251-speaker',
          },
        },
      ],
    },
  ],
  [LEE_TEE_TONG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-10-18',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 26 October 1966.',
          source: {
            reportSlug:
              '00069149-ZZ.00052536-ZZ_1#id004_19661026_S0008_T00391-speaker',
          },
        },
      ],
    },
  ],
  [LEON_PERERA_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2023-07-19',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 2 August 2023.',
          source: { reportSlug: 'speaker-2233' },
        },
      ],
    },
  ],
  [LIM_CHEE_ONN_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1977-07-23',
          status: 'elected',
          event: 'A by-election was held for Bukit Merah.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 8,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1992-12-01',
          status: 'seat vacant',
          event: 'Resigned the seat.',
          source: {
            url: 'https://www.nlb.gov.sg/main/article-detail?cmsuuid=e2bbac23-0619-4167-9fab-1e98c3fc3700',
          },
        },
      ],
    },
  ],
  [LIM_CHENG_LOCK_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1970-03-31',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 7 May 1970.',
          source: {
            reportSlug:
              '00069225-ZZ.00054284-ZZ_1#id005_19700507_S0009_T00251-speaker',
          },
        },
      ],
    },
  ],
  [LIM_GUAN_HOO_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1966-01-18',
          status: 'elected',
          event: 'A by-election was held for Bukit Merah.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1977-07-01',
          status: 'seat vacant',
          event:
            'The Speaker told the House on 29 June 1977 that the seat would become vacant after June.',
          source: {
            reportSlug:
              '00069353-ZZ.00056751-ZZ_1#id023_19770629_S0006_T00241-speaker',
          },
        },
      ],
    },
  ],
  [LIM_HUAN_BOON_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1965-12-31',
          status: 'seat vacant',
          event: 'Resigned the seat, as the Speaker told the House that day.',
          source: {
            reportSlug:
              '00069143-ZZ.00052310-ZZ_1#id015_19651231_S0006_T00152-speaker',
          },
        },
      ],
    },
  ],
  [LIM_SOO_PENG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1967-02-24',
          status: 'elected',
          event:
            'This was nomination day for the Havelock by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1970-03-31',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 7 May 1970.',
          source: {
            reportSlug:
              '00069225-ZZ.00054284-ZZ_1#id005_19700507_S0009_T00251-speaker',
          },
        },
      ],
    },
  ],
  [LOH_MIAW_GONG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-11-01',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 December 1966.',
          source: {
            reportSlug:
              '00069150-ZZ.00052578-ZZ_1#id005_19661205_S0009_T00451-speaker',
          },
        },
      ],
    },
  ],
  [MATTHIAS_YAO_CHIH_PERSON_ID]: [
    {
      parliamentNumber: 8,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1992-12-01',
          status: 'seat vacant',
          event: 'Resigned the seat.',
          source: {
            url: 'https://www.nlb.gov.sg/main/article-detail?cmsuuid=e2bbac23-0619-4167-9fab-1e98c3fc3700',
          },
        },
        {
          kind: SeatEventKind.ENTERED,
          date: '1992-12-19',
          status: 're-elected',
          event: 'A by-election was held for Marine Parade.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [MICHAEL_PALMER_PERSON_ID]: [
    {
      parliamentNumber: 12,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2012-12-12',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Clerk told the House on 14 January 2013.',
          source: { reportSlug: 'motion-81' },
        },
      ],
    },
  ],
  [MUHAMMAD_FAISHAL_IBRAHIM_PERSON_ID]: [
    {
      parliamentNumber: 15,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2026-07-20',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 4 August 2026.',
          source: { reportSlug: 'speaker-3003' },
        },
      ],
    },
  ],
  [MURALI_PILLAI_PERSON_ID]: [
    {
      parliamentNumber: 13,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '2016-05-07',
          status: 'elected',
          event: 'A by-election was held for Bukit Batok.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [NG_YEOW_CHONG_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1979-01-19',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 March 1979.',
          source: {
            reportSlug:
              '00069377-ZZ.00057288-ZZ_1#id005_19790305_S0008_T00431-speaker',
          },
        },
      ],
    },
  ],
  [N_GOVINDASAMY_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1977-02-14',
          status: 'seat vacant',
          event: 'Died, as the Speaker told the House that day.',
          source: {
            reportSlug:
              '00069335-ZZ.00056453-ZZ_1#id003_19770214_S0006_T00061-speaker',
          },
        },
      ],
    },
  ],
  [ONG_CHIT_CHUNG_PERSON_ID]: [
    {
      parliamentNumber: 11,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2008-07-14',
          status: 'seat vacant',
          event:
            'Died, as recorded in a footnote to the obituary in the Hansard of 21 July 2008.',
          source: { reportSlug: '00004763-WA.00003109-WA_1' },
        },
      ],
    },
  ],
  [ONG_ENG_GUAN_PERSON_ID]: [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1959,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1960-12-29',
          status: 'seat vacant',
          event: 'Resigned the seat, as the Speaker told the House that day.',
          source: {
            reportSlug:
              '00069010-ZZ.00050263-ZZ_1#id002_19601229_S0004_T00161-speaker',
          },
        },
        {
          kind: SeatEventKind.ENTERED,
          date: '1961-04-29',
          status: 're-elected',
          event: 'A by-election was held for Hong Lim.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1963,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1965-06-16',
          status: 'seat vacant',
          event: 'Resigned the seat, as the Speaker told the House that day.',
          source: {
            reportSlug:
              '00069128-ZZ.00052026-ZZ_1#id005_19650616_S0009_T00261-speaker',
          },
        },
      ],
    },
  ],
  [ONG_LIAN_TENG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-10-28',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 December 1966.',
          source: {
            reportSlug:
              '00069150-ZZ.00052578-ZZ_1#id005_19661205_S0009_T00451-speaker',
          },
        },
      ],
    },
  ],
  [ONG_SOO_CHUAN_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1979-01-12',
          status: 'seat vacant',
          event: 'Resigned the seat, as the Speaker told the House that day.',
          source: {
            reportSlug:
              '00069375-ZZ.00057270-ZZ_1#id003_19790112_S0005_T00051-speaker',
          },
        },
      ],
    },
  ],
  [ONG_TENG_CHEONG_PERSON_ID]: [
    {
      parliamentNumber: 8,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1993-08-31',
          datePrecision: DatePrecision.MONTH,
          status: 'seat vacant',
          event: 'Resigned from the party.',
          source: {
            url: 'https://www.istana.gov.sg/the-president/former-presidents/mr-ong-teng-cheong/',
          },
        },
      ],
    },
  ],
  [OTHMAN_BIN_HARON_EUSOFE_PERSON_ID]: [
    {
      parliamentNumber: 8,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1992-12-01',
          status: 'seat vacant',
          event: 'Resigned the seat.',
          source: {
            url: 'https://www.nlb.gov.sg/main/article-detail?cmsuuid=e2bbac23-0619-4167-9fab-1e98c3fc3700',
          },
        },
        {
          kind: SeatEventKind.ENTERED,
          date: '1992-12-19',
          status: 're-elected',
          event: 'A by-election was held for Marine Parade.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [PHEY_YEW_KOK_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1980-03-31',
          status: 'seat vacant',
          event:
            "Lost the seat after missing the Speaker's deadline to attend.",
          source: {
            url: 'https://eresources.nlb.gov.sg/newspapers/digitised/issue/straitstimes19800403-1',
          },
        },
      ],
    },
  ],
  [PNG_ENG_HUAT_PERSON_ID]: [
    {
      parliamentNumber: 12,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '2012-05-26',
          status: 'elected',
          event: 'A by-election was held for Hougang.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [POH_BER_LIAK_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-10-28',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 December 1966.',
          source: {
            reportSlug:
              '00069150-ZZ.00052578-ZZ_1#id005_19661205_S0009_T00451-speaker',
          },
        },
      ],
    },
  ],
  [P_GOVINDASWAMY_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1978-06-04',
          status: 'seat vacant',
          event: 'Died, as the Speaker told the House on 14 June 1978.',
          source: {
            reportSlug:
              '00069369-ZZ.00057152-ZZ_1#id005_19780614_S0008_T00371-speaker',
          },
        },
      ],
    },
  ],
  [P_SELVADURAI_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1967-02-24',
          status: 'elected',
          event:
            'This was nomination day for the Bukit Panjang by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [RAEESAH_KHAN_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2021-11-30',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 10 January 2022.',
          source: { reportSlug: 'speaker-1780' },
        },
      ],
    },
  ],
  [RAJ_JOSHUA_THOMAS_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2025-02-14',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 18 February 2025.',
          source: { reportSlug: 'speaker-2558' },
        },
      ],
    },
  ],
  [ROHAN_BIN_KAMIS_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1979-02-10',
          status: 'elected',
          event: 'A by-election was held for Telok Blangah.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [SOH_GHEE_SOON_PERSON_ID]: [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1955,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1957-06-29',
          status: 'elected',
          event: 'A by-election was held for Cairnhill.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [SYED_HARUN_ALHABSYI_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2025-02-14',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 18 February 2025.',
          source: { reportSlug: 'speaker-2558' },
        },
      ],
    },
  ],
  [S_ISWARAN_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2024-01-16',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 February 2024.',
          source: { reportSlug: 'speaker-2302' },
        },
      ],
    },
  ],
  [S_RAMASWAMY_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1966-03-01',
          status: 'elected',
          event:
            'This was nomination day for the Crawford by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [S_T_BANI_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-02-23',
          isDateUpperBound: true,
          status: 'seat vacant',
          event:
            'The Speaker told the House on 23 February 1966 that the seat had become vacant.',
          source: {
            reportSlug:
              '00069144-ZZ.00055836-ZZ_1#id006_19660223_S0010_T00301-speaker',
          },
        },
      ],
    },
  ],
  [TANG_SEE_CHIM_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1966-03-01',
          status: 'elected',
          event:
            'This was nomination day for the Choa Chu Kang by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [TAN_CHENG_TONG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1966-10-28',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 December 1966.',
          source: {
            reportSlug:
              '00069150-ZZ.00052578-ZZ_1#id005_19661205_S0009_T00451-speaker',
          },
        },
      ],
    },
  ],
  [TAN_CHUAN_JIN_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2023-07-17',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Clerk told the House on 2 August 2023.',
          source: { reportSlug: 'Miscellaneous-2228' },
        },
      ],
    },
  ],
  [TAN_H_H_AUGUSTINE_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1970-04-08',
          status: 'elected',
          event:
            'This was nomination day for the Whampoa by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [TAY_BOON_TOO_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1966-03-01',
          status: 'elected',
          event:
            'This was nomination day for the Paya Lebar by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [TAY_ENG_SOON_PERSON_ID]: [
    {
      parliamentNumber: 8,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1993-08-05',
          status: 'seat vacant',
          event: 'Died, as the Speaker told the House on 30 August 1993.',
          source: {
            reportSlug:
              '00000493-XA.00063665-ZZ_1#id005_19930830_S0008_T00271-speaker',
          },
        },
      ],
    },
  ],
  [TEH_CHEANG_WAN_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1979-01-31',
          status: 'elected',
          event:
            'This was nomination day for the Geylang West by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
    {
      parliamentNumber: 6,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1986-12-14',
          status: 'seat vacant',
          event:
            'Died, as the Prime Minister told the House on 26 January 1987.',
          source: {
            reportSlug:
              '00069526-ZZ.00060295-ZZ_1#id024_19870126_S0004_T00091-ministerial-statement',
          },
        },
      ],
    },
  ],
  [TEONG_ENG_SIONG_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1979-01-17',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 5 March 1979.',
          source: {
            reportSlug:
              '00069377-ZZ.00057288-ZZ_1#id005_19790305_S0008_T00431-speaker',
          },
        },
      ],
    },
  ],
  [TEO_CHEE_HEAN_PERSON_ID]: [
    {
      parliamentNumber: 8,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1992-12-19',
          status: 'elected',
          event: 'A by-election was held for Marine Parade.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [TEO_HUP_TECK_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1967-02-24',
          status: 'elected',
          event:
            'This was nomination day for the Jalan Kayu by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [THARMAN_SHANMUGARATNAM_PERSON_ID]: [
    {
      parliamentNumber: 14,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2023-07-07',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 2 August 2023.',
          source: { reportSlug: 'speaker-2233' },
        },
      ],
    },
  ],
  [TONY_TAN_KENG_YAM_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1979-02-10',
          status: 'elected',
          event: 'A by-election was held for Sembawang.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [WEE_TOON_BOON_PERSON_ID]: [
    {
      parliamentNumber: 3,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1976-09-14',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 24 November 1976.',
          source: {
            reportSlug:
              '00069332-ZZ.00056397-ZZ_1#id004_19761124_S0008_T00301-speaker',
          },
        },
      ],
    },
  ],
  [YAW_SHIN_LEONG_PERSON_ID]: [
    {
      parliamentNumber: 12,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2012-02-14',
          status: 'seat vacant',
          event:
            'Expelled from the party for which the member stood at the election. The Speaker told the House on 28 February 2012 that the seat had become vacant.',
          source: { reportSlug: '00076980-WA.00076989-WA_10#speaker' },
        },
      ],
    },
  ],
  [YEOH_GHIM_SENG_PERSON_ID]: [
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1966-11-02',
          status: 'elected',
          event:
            'This was nomination day for the Joo Chiat by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [YEO_CHOO_KOK_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1970-04-08',
          status: 'elected',
          event:
            'This was nomination day for the Delta by-election, with only one candidate.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [YEO_TOON_CHIA_PERSON_ID]: [
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.ENTERED,
          date: '1970-04-18',
          status: 'elected',
          event: 'A by-election was held for Kampong Kapor.',
          source: { url: ELD_BY_ELECTIONS_URL },
        },
      ],
    },
  ],
  [YONG_NYUK_LIN_PERSON_ID]: [
    {
      parliamentNumber: 4,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '1979-01-12',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 15 January 1979.',
          source: {
            reportSlug:
              '00069376-ZZ.00057276-ZZ_1#id002_19790115_S0005_T00061-speaker',
          },
        },
      ],
    },
  ],
}
