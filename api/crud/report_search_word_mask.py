from sqlalchemy import (
    ARRAY,
    BigInteger,
    Integer,
    Text,
    any_,
    cast,
    func,
    literal,
    or_,
    values,
)
from sqlalchemy.sql.expression import column
from sqlmodel import Session, col, select

from database.report_search_word_mask import ReportSearchWordMask
from utils.phrase_masks import PhraseWordMask
from utils.text_search import TEXT_SEARCH_CONFIGURATION

_MASK_ENTRY_ALIAS = "mask_entry"
_PHRASE_WORD_ALIAS = "phrase_word"


class CRUDReportSearchWordMask:
    def __init__(self, session: Session):
        self.session = session

    # NOTE: a report is listed when a word's row holds it and the row's bits lack one the phrase needs, so the phrase cannot be in that report; a word with no row, or a report its row leaves out, lists nothing, and the reports are kept
    def get_all_report_ids_by_report_ids_and_phrase_word_masks_not_matching(
        self, report_ids: list[int], phrase_word_masks: list[PhraseWordMask]
    ) -> list[int]:
        phrase_word = values(
            column("word", Text),
            column("left_low", BigInteger),
            column("left_high", BigInteger),
            column("right_low", BigInteger),
            column("right_high", BigInteger),
            name=_PHRASE_WORD_ALIAS,
        ).data(
            [
                (
                    phrase_word_mask.word,
                    phrase_word_mask.left_low,
                    phrase_word_mask.left_high,
                    phrase_word_mask.right_low,
                    phrase_word_mask.right_high,
                )
                for phrase_word_mask in phrase_word_masks
            ]
        )
        mask_entry = (
            func.unnest(
                col(ReportSearchWordMask.report_ids),
                col(ReportSearchWordMask.left_low),
                col(ReportSearchWordMask.left_high),
                col(ReportSearchWordMask.right_low),
                col(ReportSearchWordMask.right_high),
            )
            .table_valued(
                "report_id", "left_low", "left_high", "right_low", "right_high"
            )
            .render_derived(name=_MASK_ENTRY_ALIAS)
        )
        word_lexeme = func.tsvector_to_array(
            func.to_tsvector(TEXT_SEARCH_CONFIGURATION, phrase_word.c.word),
            type_=ARRAY(Text),
        )[1]
        statement = (
            select(mask_entry.c.report_id)
            .select_from(phrase_word)
            .join(ReportSearchWordMask, col(ReportSearchWordMask.lexeme) == word_lexeme)
            .join(mask_entry, literal(True))
            .where(mask_entry.c.report_id == any_(cast(report_ids, ARRAY(Integer))))
            .where(
                or_(
                    mask_entry.c.left_low.bitwise_and(phrase_word.c.left_low)
                    != phrase_word.c.left_low,
                    mask_entry.c.left_high.bitwise_and(phrase_word.c.left_high)
                    != phrase_word.c.left_high,
                    mask_entry.c.right_low.bitwise_and(phrase_word.c.right_low)
                    != phrase_word.c.right_low,
                    mask_entry.c.right_high.bitwise_and(phrase_word.c.right_high)
                    != phrase_word.c.right_high,
                )
            )
            .distinct()
        )
        return list(self.session.exec(statement).all())
